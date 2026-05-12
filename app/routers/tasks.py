from fastapi import APIRouter, Depends, Form, HTTPException, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.crud import tasks as tasks_crud
from app.crud import users as users_crud
from app.db import get_db
from app.models.task import TaskPriority, TaskStatus
from app.models.user import User
from app.schemas.task import TaskCreate, TaskUpdate
from app.templating import templates

router = APIRouter(prefix="/tasks", tags=["tasks"])


def _build_form_context(db: Session, current_user: User, task=None, error: str | None = None):
    return {
        "task": task,
        "users": users_crud.list_users(db),
        "priorities": list(TaskPriority),
        "statuses": list(TaskStatus),
        "error": error,
        "current_user": current_user,
    }


@router.get("/new", response_class=HTMLResponse)
def new_task_form(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return templates.TemplateResponse(
        request, "tasks/form.html", _build_form_context(db, current_user)
    )


@router.post("", response_class=HTMLResponse)
def create_task_submit(
    request: Request,
    title: str = Form(...),
    description: str = Form(""),
    priority: TaskPriority = Form(TaskPriority.medium),
    status_: TaskStatus = Form(TaskStatus.todo, alias="status"),
    assignee_id: str = Form(""),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    parsed_assignee: int | None
    if assignee_id == "" or assignee_id == "0":
        parsed_assignee = None
    else:
        try:
            parsed_assignee = int(assignee_id)
        except ValueError:
            parsed_assignee = None
    try:
        data = TaskCreate(
            title=title,
            description=description,
            priority=priority,
            status=status_,
            assignee_id=parsed_assignee,
        )
    except ValueError as exc:
        return templates.TemplateResponse(
            request,
            "tasks/form.html",
            _build_form_context(db, current_user, error=str(exc)),
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    tasks_crud.create_task(db, data, current_user)
    return RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/{task_id}", response_class=HTMLResponse)
def task_detail(
    task_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = tasks_crud.get_task(db, task_id, current_user.id)
    if task is None:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return templates.TemplateResponse(
        request,
        "tasks/detail.html",
        {
            "task": task,
            "priorities": list(TaskPriority),
            "statuses": list(TaskStatus),
            "current_user": current_user,
        },
    )


@router.get("/{task_id}/edit", response_class=HTMLResponse)
def edit_task_form(
    task_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = tasks_crud.get_task(db, task_id, current_user.id)
    if task is None:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return templates.TemplateResponse(
        request, "tasks/form.html", _build_form_context(db, current_user, task=task)
    )


@router.post("/{task_id}/edit", response_class=HTMLResponse)
def edit_task_submit(
    task_id: int,
    request: Request,
    title: str = Form(...),
    description: str = Form(""),
    priority: TaskPriority = Form(...),
    status_: TaskStatus = Form(..., alias="status"),
    assignee_id: str = Form(""),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = tasks_crud.get_task(db, task_id, current_user.id)
    if task is None:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    parsed_assignee: int | None
    if assignee_id == "" or assignee_id == "0":
        parsed_assignee = None
    else:
        try:
            parsed_assignee = int(assignee_id)
        except ValueError:
            parsed_assignee = None
    try:
        update = TaskUpdate(
            title=title,
            description=description,
            priority=priority,
            status=status_,
            assignee_id=parsed_assignee,
        )
    except ValueError as exc:
        return templates.TemplateResponse(
            request,
            "tasks/form.html",
            _build_form_context(db, current_user, task=task, error=str(exc)),
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    tasks_crud.update_task(db, task, update)
    return RedirectResponse(
        url=f"/tasks/{task.id}", status_code=status.HTTP_303_SEE_OTHER
    )


@router.post("/{task_id}/status", response_class=HTMLResponse)
def change_status(
    task_id: int,
    status_: TaskStatus = Form(..., alias="status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = tasks_crud.get_task(db, task_id, current_user.id)
    if task is None:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    tasks_crud.update_task(db, task, TaskUpdate(status=status_))
    return RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)


@router.post("/{task_id}/delete")
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = tasks_crud.get_task(db, task_id, current_user.id)
    if task is None:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    if task.creator_id != current_user.id:
        raise HTTPException(
            status_code=403, detail="Удалить задачу может только её автор"
        )
    tasks_crud.delete_task(db, task)
    return RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)
