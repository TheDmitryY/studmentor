from abc import ABC, abstractmethod

class StorageRepositoryInterface(ABC):
    @abstractmethod
    async def upload_file(self, file_content: bytes, file_name: str, bucket_name: str) -> str:
        pass

    @abstractmethod
    async def download_file(self,file_name: str, bucket_name: str) -> bytes:
        pass