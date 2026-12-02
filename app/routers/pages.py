from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates

router = APIRouter()

BASE_DIR = Path(__file__).resolve().parent.parent

templates = Jinja2Templates(
    directory=BASE_DIR / "templates"
)


@router.get("/base")
async def base(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="base.html"
    )


@router.get("/login")
async def login(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="auth/login.html"
    )


@router.get("/register")
async def register(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="auth/register.html"
    )


@router.get("/dashboard")
async def dashboard(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html"
    )


@router.get("/categories")
async def categories(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="categories.html"
    )


@router.get("/transaction")
async def transaction(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="transaction.html"
    )


@router.get("/reports")
async def reports(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="reports.html"
    )


@router.get("/news")
async def news(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="news.html"
    )