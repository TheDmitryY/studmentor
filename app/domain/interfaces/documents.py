from abc import ABC, abstractmethod

class DocumentRepositoryInterface(ABC):
        @abstractmethod
        async def add_documents(self, documents: list):
            pass

        @abstractmethod
        async def search(self, query: str, limit: int = 5):
            pass