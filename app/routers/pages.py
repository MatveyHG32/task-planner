from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.auth import get_current_user, get_current_user_optional
from app.crud import tasks as tasks_crud
from app.db import get_db
from app.models.task import TaskPriority, TaskStatus
from app.models.user import User
from app.templating import templates

router = APIRouter(tags=["pages"])


@router.get("/", response_class=HTMLResponse)
def index(
    request: Request, user: User | None = Depends(get_current_user_optional)
):
    if user is not None:
        return RedirectResponse(url="/dashboard")
    return templates.TemplateResponse(request, "welcome.html", {"user": None})


@router.get("/dashboard", response_class=HTMLResponse)
def dashboard(
    request: Request,
    status_: str | None = Query(None, alias="status"),
    priority: str | None = Query(None),
    assignee: str | None = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tasks = tasks_crud.list_tasks(db, current_user.id)
    filtered = tasks
    if status_:
        filtered = [t for t in filtered if t.status.value == status_]
    if priority:
        filtered = [t for t in filtered if t.priority.value == priority]
    if assignee == "me":
        filtered = [t for t in filtered if t.assignee_id == current_user.id]
    elif assignee == "created":
        filtered = [t for t in filtered if t.creator_id == current_user.id]
    counts = tasks_crud.task_counts(db, current_user.id)
    return templates.TemplateResponse(
        request,
        "dashboard.html",
        {
            "tasks": filtered,
            "counts": counts,
            "priorities": list(TaskPriority),
            "statuses": list(TaskStatus),
            "filter_status": status_,
            "filter_priority": priority,
            "filter_assignee": assignee,
            "current_user": current_user,
        },
    )


@router.get("/profile", response_class=HTMLResponse)
def profile(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    counts = tasks_crud.task_counts(db, current_user.id)
    return templates.TemplateResponse(
        request,
        "profile.html",
        {"counts": counts, "current_user": current_user},
    )
