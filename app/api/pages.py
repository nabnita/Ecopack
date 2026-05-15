"""
EcoPack — Page Routes (Jinja2 template rendering)
"""
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from app.core.config import get_settings

settings = get_settings()
router = APIRouter()
templates = Jinja2Templates(directory=str(settings.templates_dir))


@router.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@router.get("/recommend", response_class=HTMLResponse)
async def recommend(request: Request):
    return templates.TemplateResponse("recommend.html", {"request": request})


@router.get("/optimize", response_class=HTMLResponse)
async def optimize(request: Request):
    return templates.TemplateResponse("optimize.html", {"request": request})


@router.get("/alternatives", response_class=HTMLResponse)
async def alternatives(request: Request):
    return templates.TemplateResponse("alternatives.html", {"request": request})


@router.get("/dimensions", response_class=HTMLResponse)
async def dimensions(request: Request):
    return templates.TemplateResponse("dimensions.html", {"request": request})


@router.get("/chatbot", response_class=HTMLResponse)
async def chatbot(request: Request):
    return templates.TemplateResponse("chatbot.html", {"request": request})
