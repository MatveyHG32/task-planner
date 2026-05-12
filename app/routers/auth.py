from fastapi import APIRouter, Depends, Form, HTTPException, Request, Response, status
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth import ACCESS_COOKIE_NAME, create_access_token, get_current_user_optional
from app.crud import users as users_crud
from app.db import get_db
from app.models.user import User
from app.schemas.user import UserCreate
from app.templating import templates

router = APIRouter(tags=["auth"])


def _redirect_if_authenticated(user: User | None) -> RedirectResponse | None:
    if user is not None:
        return RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    return None


@router.get("/register", response_class=HTMLResponse)
def register_form(
    request: Request, user: User | None = Depends(get_current_user_optional)
):
    redirect = _redirect_if_authenticated(user)
    if redirect:
        return redirect
    return templates.TemplateResponse(
        request, "auth/register.html", {"error": None, "form": {}}
    )


@router.post("/register", response_class=HTMLResponse)
def register_submit(
    request: Request,
    email: str = Form(...),
    username: str = Form(...),
    full_name: str = Form(""),
    password: str = Form(...),
    password_confirm: str = Form(...),
    db: Session = Depends(get_db),
):
    form = {"email": email, "username": username, "full_name": full_name}
    if password != password_confirm:
        return templates.TemplateResponse(
            request,
            "auth/register.html",
            {"error": "Пароли не совпадают", "form": form},
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    try:
        data = UserCreate(
            email=email, username=username, full_name=full_name, password=password
        )
    except ValueError as exc:
        return templates.TemplateResponse(
            request,
            "auth/register.html",
            {"error": f"Проверьте корректность данных: {exc}", "form": form},
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    try:
        new_user = users_crud.create_user(db, data)
    except IntegrityError:
        db.rollback()
        return templates.TemplateResponse(
            request,
            "auth/register.html",
            {
                "error": "Пользователь с таким логином или e-mail уже существует",
                "form": form,
            },
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    token = create_access_token(subject=new_user.id)
    response = RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    response.set_cookie(
        ACCESS_COOKIE_NAME,
        token,
        httponly=True,
        samesite="lax",
        max_age=60 * 60 * 24 * 7,
    )
    return response


@router.get("/login", response_class=HTMLResponse)
def login_form(
    request: Request, user: User | None = Depends(get_current_user_optional)
):
    redirect = _redirect_if_authenticated(user)
    if redirect:
        return redirect
    return templates.TemplateResponse(
        request, "auth/login.html", {"error": None, "form": {}}
    )


@router.post("/login", response_class=HTMLResponse)
def login_submit(
    request: Request,
    username_or_email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    user = users_crud.authenticate(db, username_or_email.strip(), password)
    if user is None:
        return templates.TemplateResponse(
            request,
            "auth/login.html",
            {
                "error": "Неверный логин/e-mail или пароль",
                "form": {"username_or_email": username_or_email},
            },
            status_code=status.HTTP_401_UNAUTHORIZED,
        )
    token = create_access_token(subject=user.id)
    response = RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    response.set_cookie(
        ACCESS_COOKIE_NAME,
        token,
        httponly=True,
        samesite="lax",
        max_age=60 * 60 * 24 * 7,
    )
    return response


@router.post("/logout")
def logout_submit() -> Response:
    response = RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)
    response.delete_cookie(ACCESS_COOKIE_NAME)
    return response


@router.get("/logout")
def logout_get() -> Response:
    raise HTTPException(status_code=405, detail="Используйте POST /logout")
