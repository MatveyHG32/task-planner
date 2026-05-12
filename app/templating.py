from pathlib import Path

from fastapi.templating import Jinja2Templates

from app.models.task import TaskPriority, TaskStatus

TEMPLATES_DIR = Path(__file__).parent / "templates"
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


_PRIORITY_LABELS = {
    TaskPriority.low: "Низкий",
    TaskPriority.medium: "Средний",
    TaskPriority.high: "Высокий",
    TaskPriority.urgent: "Срочно",
}

_STATUS_LABELS = {
    TaskStatus.todo: "К выполнению",
    TaskStatus.in_progress: "В работе",
    TaskStatus.done: "Готово",
}


def priority_label(value: TaskPriority | str) -> str:
    if isinstance(value, str):
        try:
            value = TaskPriority(value)
        except ValueError:
            return value
    return _PRIORITY_LABELS.get(value, value.value)


def status_label(value: TaskStatus | str) -> str:
    if isinstance(value, str):
        try:
            value = TaskStatus(value)
        except ValueError:
            return value
    return _STATUS_LABELS.get(value, value.value)


templates.env.filters["priority_label"] = priority_label
templates.env.filters["status_label"] = status_label
templates.env.globals["priority_label"] = priority_label
templates.env.globals["status_label"] = status_label
