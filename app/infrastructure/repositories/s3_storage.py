import aioboto3
import logging
from botocore.exceptions import ClientError
from tenacity import retry, stop_after_attempt, wait_exponential
from app.domain.interfaces.storage import StorageRepositoryInterface

logger = logging.getLogger(__name__)

class S3Repository(StorageRepositoryInterface):
    def __init__(
        self,
        endpoint_url: str,
        access_key: str,
        secret_key: str
    ):
        self.session = aioboto3.Session()
        self.config = {
            "endpoint_url": endpoint_url,
            "aws_access_key_id": access_key,
            "aws_secret_access_key": secret_key,
            "region_name": "us-east-1"  # Minio usually uses this as default
        }

    @retry(
        stop=stop_after_attempt(10),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        before_sleep=lambda retry_state: logger.warning(
            f"Retrying S3 connection... (Attempt {retry_state.attempt_number})"
        )
    )
    async def check_connection(self):
        async with self.session.client("s3", **self.config) as s3:
            await s3.list_buckets()
            logger.info("✅ S3 connection successful")

    async def ensure_bucket_exists(self, bucket_name: str):
        async with self.session.client("s3", **self.config) as s3:
            try:
                await s3.head_bucket(Bucket=bucket_name)
            except ClientError as e:
                error_code = e.response.get("Error", {}).get("Code")
                if error_code == "404" or error_code == "NoSuchBucket":
                    logger.info(f"📁 Bucket {bucket_name} not found, creating it...")
                    await s3.create_bucket(Bucket=bucket_name)
                else:
                    logger.error(f"❌ Error checking bucket {bucket_name}: {e}")
                    raise

    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=1, min=1, max=5)
    )
    async def upload_file(
        self,
        file_content: bytes,
        file_name: str,
        bucket_name: str
        ) -> str:
        await self.ensure_bucket_exists(bucket_name)
        async with self.session.client("s3", **self.config) as s3:
            await s3.put_object(
                Bucket=bucket_name,
                Key=file_name,
                Body=file_content
            )
            return f"s3://{bucket_name}/{file_name}"

    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=1, min=1, max=5)
    )
    async def download_file(self, file_name: str, bucket_name: str) -> bytes:
        async with self.session.client("s3", **self.config) as s3:
            response = await s3.get_object(Bucket=bucket_name, Key=file_name)
            async with response['Body'] as stream:
                return await stream.read()