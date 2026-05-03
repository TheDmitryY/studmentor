from app.infrastructure.repositories.s3_storage import S3Repository
from app.infrastructure.brokers.rabbitmq_broker import RabbitMQBroker
from app.domain.entities.response import APIResponse
from uuid import UUID

class UploadDocumentService:
    def __init__(self, storage_repository: S3Repository, broker: RabbitMQBroker):
        self.storage_repository = storage_repository
        self.broker = broker

    async def execute(
        self,
        file_content: bytes,
        file_name: str,
        user_id: str
    ):
        bucket = "student-materials"
        s3_path = await self.storage_repository.upload_file(file_content,file_name,bucket)
        task = {
            "user_id": user_id,
            "file_name": file_name,
            "s3_path": s3_path,
            "bucket": bucket,
            "action": "ingest_pdf"
        }

        await self.broker.publish_message(queue_name="pdf_processing", message=task)
        return {"status": "accepted", "s3_path": s3_path}
