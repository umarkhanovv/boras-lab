"""Version 1 API router."""
from fastapi import APIRouter

router = APIRouter()

from . import auth, profiles, projects, chat, notifications  # noqa: E402
router.include_router(auth.router, prefix="/auth")
router.include_router(profiles.router, prefix="/profiles")
router.include_router(projects.router, prefix="/projects")
router.include_router(chat.router, prefix="/chat")
router.include_router(notifications.router, prefix="/notifications")