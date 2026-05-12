from pathlib import Path

from fastapi import FastAPI, Request, status
from fastapi.exceptions import HTTPException
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from app.config import get_settings
from app.db import Base, engine
from app.routers import auth as auth_router
from app.routers import pages as pages_router
from app.routers import tasks as tasks_router
from app.templating import templates

settings = get_settings()


def create_app() -> FastAPI:
    Base.metadata.create_all(bind=engine)
    application = FastAPI(title=settings.app_name)

    static_dir = Path(__file__).parent / "static"
    application.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

    application.include_router(pages_router.router)
    application.include_router(auth_router.router)
    application.include_router(tasks_router.router)

    @application.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        if exc.status_code == status.HTTP_401_UNAUTHORIZED:
            if request.url.path.startswith("/static"):
                raise exc
            return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
        if exc.status_code == status.HTTP_404_NOT_FOUND:
            return templates.TemplateResponse(
                request,
                "errors/404.html",
                {"detail": exc.detail, "current_user": None},
                status_code=exc.status_code,
            )
        return templates.TemplateResponse(
            request,
            "errors/generic.html",
            {"status_code": exc.status_code, "detail": exc.detail, "current_user": None},
            status_code=exc.status_code,
        )

    return application


app = create_app()
