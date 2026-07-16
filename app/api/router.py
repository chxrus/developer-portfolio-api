from fastapi import APIRouter

from app.api.routes.contact import router as contact_router
from app.api.routes.health import router as health_router
from app.api.routes.metrics import router as metrics_router

api_router = APIRouter(prefix="/api")
api_router.include_router(contact_router)
api_router.include_router(health_router)
api_router.include_router(metrics_router)
