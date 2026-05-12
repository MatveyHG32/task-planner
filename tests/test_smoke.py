def test_welcome_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Планировщик задач" in response.text


def test_register_login_create_task_flow(client):
    # Register a user
    response = client.post(
        "/register",
        data={
            "email": "matvey@example.com",
            "username": "matvey",
            "full_name": "Магасумов Матвей",
            "password": "secret123",
            "password_confirm": "secret123",
        },
        follow_redirects=False,
    )
    assert response.status_code == 303
    assert response.headers["location"] == "/dashboard"
    assert "access_token" in response.cookies

    # Dashboard should now load
    dashboard = client.get("/dashboard")
    assert dashboard.status_code == 200
    assert "Мои задачи" in dashboard.text

    # Create a task
    create = client.post(
        "/tasks",
        data={
            "title": "Сверстать главную",
            "description": "Сделать hero и шапку",
            "priority": "high",
            "status": "todo",
            "assignee_id": "",
        },
        follow_redirects=False,
    )
    assert create.status_code == 303
    assert create.headers["location"] == "/dashboard"

    after = client.get("/dashboard")
    assert "Сверстать главную" in after.text


def test_login_with_wrong_password_fails(client):
    client.post(
        "/register",
        data={
            "email": "u@example.com",
            "username": "u1",
            "full_name": "User One",
            "password": "secret123",
            "password_confirm": "secret123",
        },
        follow_redirects=False,
    )
    # New TestClient session: forget previous cookies via logout
    client.post("/logout", follow_redirects=False)

    bad = client.post(
        "/login",
        data={"username_or_email": "u1", "password": "wrong"},
        follow_redirects=False,
    )
    assert bad.status_code == 401
    assert "Неверный" in bad.text


def test_assigning_task_to_another_user(client):
    # First user
    client.post(
        "/register",
        data={
            "email": "a@example.com",
            "username": "alice",
            "full_name": "Alice",
            "password": "secret123",
            "password_confirm": "secret123",
        },
    )
    client.post("/logout")

    # Second user
    client.post(
        "/register",
        data={
            "email": "b@example.com",
            "username": "bob",
            "full_name": "Bob",
            "password": "secret123",
            "password_confirm": "secret123",
        },
    )
    # Bob (current) assigns a task to alice
    # Alice should have id=1, bob id=2 (or vice versa) — find via dashboard form
    # Easier: pass assignee_id="1" assuming first user is alice.
    create = client.post(
        "/tasks",
        data={
            "title": "Подготовить макет",
            "description": "",
            "priority": "medium",
            "status": "todo",
            "assignee_id": "1",
        },
        follow_redirects=False,
    )
    assert create.status_code == 303

    # Bob still sees the task (as creator)
    bob_dashboard = client.get("/dashboard")
    assert "Подготовить макет" in bob_dashboard.text

    # Switch to alice
    client.post("/logout")
    client.post(
        "/login",
        data={"username_or_email": "alice", "password": "secret123"},
    )
    alice_dashboard = client.get("/dashboard")
    # Alice sees the task as assignee
    assert "Подготовить макет" in alice_dashboard.text
