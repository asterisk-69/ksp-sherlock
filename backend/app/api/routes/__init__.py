from fastapi import APIRouter
from app.api.routes.dashboard import router as dashboard_router
from app.api.routes.firs import router as firs_router
from app.api.routes.districts import router as districts_router
from app.api.routes.crime_types import router as crime_types_router
from app.api.routes.officers import router as officers_router
from app.api.routes.network import router as network_router
from app.api.routes.trends import router as trends_router
from app.api.routes.suspects import router as suspects_router
from app.ai.routers import router as ai_router

api_router = APIRouter()
api_router.include_router(dashboard_router)
api_router.include_router(firs_router)
api_router.include_router(districts_router)
api_router.include_router(crime_types_router)
api_router.include_router(officers_router)
api_router.include_router(network_router)
api_router.include_router(trends_router)
api_router.include_router(suspects_router)
api_router.include_router(ai_router)




