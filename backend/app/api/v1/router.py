from fastapi import APIRouter
from app.api.v1 import auth, incidents, ingestion, AI, analytics

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(incidents.router)
api_router.include_router(ingestion.router)
api_router.include_router(AI.router)
api_router.include_router(analytics.router)