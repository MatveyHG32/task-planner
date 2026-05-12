"""Seed the SQLite DB with a couple of users and tasks for demo / screenshots."""

from app.auth.security import hash_password
from app.db import Base, SessionLocal, engine
from app.models import Task, TaskPriority, TaskStatus, User


def main() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(User).count() > 0:
            print("DB already has users — skipping seed")
            return

        matvey = User(
            email="matvey@example.com",
            username="matvey",
            full_name="Магасумов Матвей",
            password_hash=hash_password("password123"),
        )
        anna = User(
            email="anna@example.com",
            username="anna",
            full_name="Анна Коробкова",
            password_hash=hash_password("password123"),
        )
        ivan = User(
            email="ivan@example.com",
            username="ivan",
            full_name="Иван Петров",
            password_hash=hash_password("password123"),
        )
        db.add_all([matvey, anna, ivan])
        db.flush()

        tasks = [
            Task(
                title="Защитить отчёт по практике 1",
                description="Подготовить презентацию, распечатать титульный лист.",
                priority=TaskPriority.urgent,
                status=TaskStatus.in_progress,
                creator_id=matvey.id,
                assignee_id=matvey.id,
            ),
            Task(
                title="Согласовать дизайн с руководителем",
                description="Показать макеты основных экранов, собрать правки.",
                priority=TaskPriority.high,
                status=TaskStatus.todo,
                creator_id=matvey.id,
                assignee_id=anna.id,
            ),
            Task(
                title="Сверстать главную страницу",
                description="Hero-блок, кнопки регистрации и входа.",
                priority=TaskPriority.medium,
                status=TaskStatus.done,
                creator_id=matvey.id,
                assignee_id=matvey.id,
            ),
            Task(
                title="Написать smoke-тесты для авторизации",
                description="Покрыть регистрацию, вход и выход.",
                priority=TaskPriority.medium,
                status=TaskStatus.todo,
                creator_id=anna.id,
                assignee_id=matvey.id,
            ),
            Task(
                title="Подготовить README с инструкцией запуска",
                description="Описать установку зависимостей и команду uvicorn.",
                priority=TaskPriority.low,
                status=TaskStatus.todo,
                creator_id=matvey.id,
                assignee_id=ivan.id,
            ),
            Task(
                title="Подключить SQLite и создать миграции",
                description="SQLAlchemy 2, модели User и Task.",
                priority=TaskPriority.high,
                status=TaskStatus.done,
                creator_id=matvey.id,
                assignee_id=matvey.id,
            ),
        ]
        db.add_all(tasks)
        db.commit()
        print(f"Seeded {len(tasks)} tasks for {db.query(User).count()} users")
    finally:
        db.close()


if __name__ == "__main__":
    main()
