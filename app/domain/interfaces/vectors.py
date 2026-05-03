from llama_index.vector_stores.chroma import ChromaVectorStore
from llama_index.core import StorageContext
from app.domain.interfaces.documents import DocumentRepositoryInterface
import chromadb

class ChromaRepository(DocumentRepositoryInterface):
    def __init__(self, host: str, port: int):
        if host:
            self.client = chromadb.HttpClient(host=host, port=port)
        else:
            self.client = chromadb.PersistentClient(path="./chroma_db")
            
        self.collection = self.client.get_or_create_collection("student_mentor_collection")
        self.vector_store = ChromaVectorStore(chroma_collection=self.collection)
        self.storage_context = StorageContext.from_defaults(vector_store=self.vector_store)

    async def search(self, query: str, limit: int = 5):
        pass 


