from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from app.domain.services.files import UploadDocumentService
from app.infrastructure.repositories.s3_storage import S3Repository
from app.infrastructure.brokers.rabbitmq_broker import RabbitMQBroker
from app.domain.entities.response import APIResponse
from app.core.configs.settings import settings

router = APIRouter(prefix="/documents", tags=["documents"])

def get_upload_document_service() -> UploadDocumentService:
    storage_repo = S3Repository(
        endpoint_url=settings.S3_ENDPOINT_URL,
        access_key=settings.S3_ACCESS_KEY,
        secret_key=settings.S3_SECRET_KEY
    )
    broker = RabbitMQBroker(amqp_url=settings.RABBITMQ_URL)
    return UploadDocumentService(storage_repository=storage_repo, broker=broker)

@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    service: UploadDocumentService = Depends(get_upload_document_service)
):
    try:
        file_content = await file.read()
        user_id = "default-user"
        
        result = await service.execute(
            file_content=file_content,
            file_name=file.filename,
            user_id=user_id
        )
        return APIResponse.success_response(data=result, status_code=202)
    except Exception as e:
        return APIResponse.error_response(errors=str(e), status_code=500)
