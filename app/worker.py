import asyncio
import json
import aio_pika
import io
import logging
import sys
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from PyPDF2 import PdfReader
from llama_index.core import Document
from app.core.configs.settings import settings as project_settings

from app.infrastructure.repositories.s3_storage import S3Repository
from app.infrastructure.rag_engine import RAGEngine

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    stream=sys.stdout
)
logger = logging.getLogger("worker")

@retry(
    stop=stop_after_attempt(10),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=retry_if_exception_type((Exception,)),
    before_sleep=lambda retry_state: logger.warning(
        f"Retrying RabbitMQ connection... (Attempt {retry_state.attempt_number})"
    )
)
async def get_rabbitmq_connection(url):
    return await aio_pika.connect_robust(url)

async def process_task(message: aio_pika.IncomingMessage, storage_repo, rag_engine):
# ... rest of the function remains the same ...
    async with message.process():
        body = message.body.decode()
        logger.info(f"📥 Received message: {body}")
        data = json.loads(body)
        
        try:
            file_name = data.get('file_name')
            bucket = data.get('bucket', 'student-materials')
            
            logger.info(f"⏳ Downloading {file_name} from bucket {bucket}...")
            file_bytes = await storage_repo.download_file(file_name, bucket)
            
            logger.info(f"📄 Extracting text from {file_name}...")
            pdf_reader = PdfReader(io.BytesIO(file_bytes))
            text = "".join([page.extract_text() for page in pdf_reader.pages])
            
            if not text.strip():
                logger.warning(f"⚠️ No text extracted from {file_name}")
            
            doc = Document(
                text=text, 
                metadata={
                    "file_name": file_name,
                    "user_id": data.get('user_id'),
                    "s3_path": data.get('s3_path')
                }
            )
            
            logger.info(f"🔍 Indexing {file_name} into ChromaDB...")
            rag_engine.index.insert(doc)
            logger.info(f"✅ Successfully processed and indexed {file_name}")
            
        except Exception as e:
            logger.error(f"❌ Error processing {data.get('file_name')}: {e}", exc_info=True)

async def main():
    logger.info("🚀 Starting worker...")
    
    storage_repo = S3Repository(
        endpoint_url=project_settings.S3_ENDPOINT_URL,
        access_key=project_settings.S3_ACCESS_KEY,
        secret_key=project_settings.S3_SECRET_KEY
    )
    
    logger.info("🏗️ Initializing RAGEngine...")
    rag_engine = RAGEngine()
    
    logger.info(f"🔌 Connecting to RabbitMQ at {project_settings.RABBITMQ_URL}...")
    connection = await get_rabbitmq_connection(project_settings.RABBITMQ_URL)
    
    channel = await connection.channel()
    await channel.set_qos(prefetch_count=1)
    
    queue = await channel.declare_queue("pdf_processing", durable=True)
    
    logger.info("👷 Worker is ready and waiting for messages!")
    
    async def on_message(message: aio_pika.IncomingMessage):
        await process_task(message, storage_repo, rag_engine)

    await queue.consume(on_message)
    
    try:
        # Keep the worker running
        await asyncio.Future()
    finally:
        await connection.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("👋 Worker stopped by user.")