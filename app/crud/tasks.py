from datetime import UTC, datetime

from sqlalchemy import or_, select
from sqlalchemy.orm import Session, selectinload

from app.models.task import Task, TaskStatus
from app.models.user import User
from app.schemas.task import TaskCreate, TaskUpdate


def _visibility_filter(user_id: int):
    return or_(Task.creator_id == user_id, Task.assignee_id == user_id)


def list_tasks(db: Session, current_user_id: int) -> list[Task]:
    stmt = (
        select(Task)
        .where(_visibility_filter(current_user_id))
        .options(selectinload(Task.creator), selectinload(Task.assignee))
        .order_by(Task.status.asc(), Task.priority.desc(), Task.created_at.desc())
    )
    return list(db.execute(stmt).scalars().all())


def get_task(db: Session, task_id: int, current_user_id: int) -> Task | None:
    stmt = (
        select(Task)
        .where(Task.id == task_id, _visibility_filter(current_user_id))
        .options(selectinload(Task.creator), selectinload(Task.assignee))
    )
    return db.execute(stmt).scalar_one_or_none()


def create_task(db: Session, data: TaskCreate, creator: User) -> Task:
    task = Task(
        title=data.title,
        description=data.description,
        priority=data.priority,
        status=data.status,
        assignee_id=data.assignee_id if data.assignee_id else creator.id,
        creator_id=creator.id,
    )
    if task.status == TaskStatus.done:
        task.completed_at = datetime.now(tz=UTC)
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def update_task(
    db: Session, task: Task, data: TaskUpdate
) -> Task:
    changes = data.model_dump(exclude_unset=True)
    new_status = changes.get("status", task.status)
    for field, value in changes.items():
        setattr(task, field, value)
    if new_status == TaskStatus.done and task.completed_at is None:
        task.completed_at = datetime.now(tz=UTC)
    if new_status != TaskStatus.done:
        task.completed_at = None
    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task: Task) -> None:
    db.delete(task)
    db.commit()


def task_counts(db: Session, user_id: int) -> dict[str, int]:
    tasks = list_tasks(db, user_id)
    return {
        "total": len(tasks),
        "todo": sum(1 for t in tasks if t.status == TaskStatus.todo),
        "in_progress": sum(1 for t in tasks if t.status == TaskStatus.in_progress),
        "done": sum(1 for t in tasks if t.status == TaskStatus.done),
    }
