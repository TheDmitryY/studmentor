from fastapi import APIRouter
from app.api.v1.auth_router import router as auth_router
from app.api.v1.document_router import router as document_router
from app.api.v1.chat_router import router as chat_router

router = APIRouter()
router.include_router(auth_router)
router.include_router(document_router)
router.include_router(chat_router)