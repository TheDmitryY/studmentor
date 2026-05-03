import os
import uvicorn
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import router as v1_router
from app.core.configs.settings import settings
from app.domain.entities.response import APIResponse
from app.core.middlewars.request import RequestIdMiddleware, SyncStatusCodeMiddleware
from app.infrastructure.repositories.s3_storage import S3Repository

# Setup logging for API
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("api")

app = FastAPI(
    title=settings.app_name,
    description="StudMentor API",
    version="0.1.0"
)

# Register CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

# Register other middlewares
app.add_middleware(SyncStatusCodeMiddleware)
app.add_middleware(RequestIdMiddleware)

@app.on_event("startup")
async def startup_event():
    logger.info("Initializing services...")
    # Ensure S3 is ready and bucket is created
    storage_repo = S3Repository(
        endpoint_url=settings.S3_ENDPOINT_URL,
        access_key=settings.S3_ACCESS_KEY,
        secret_key=settings.S3_SECRET_KEY
    )
    try:
        await storage_repo.check_connection()
        await storage_repo.ensure_bucket_exists(settings.S3_BUCKET_NAME)
        logger.info(f"✅ S3 ready. Bucket '{settings.S3_BUCKET_NAME}' verified.")
    except Exception as e:
        logger.error(f"❌ Failed to initialize S3: {e}")

# Register routers
app.include_router(v1_router, prefix="/api/v1")

@app.get("/health")
async def health_check():
    return APIResponse.success_response(data="API alive", status_code=200)

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("app.main:app", host="0.0.0.0", port=port, reload=True)
