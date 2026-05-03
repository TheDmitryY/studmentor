import chromadb
import logging
import time
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from llama_index.core import StorageContext, VectorStoreIndex, Settings
from llama_index.vector_stores.chroma import ChromaVectorStore
from llama_index.llms.ollama import Ollama
from llama_index.embeddings.ollama import OllamaEmbedding
from app.core.configs.settings import settings

logger = logging.getLogger(__name__)

class RAGEngine:
    def __init__(self):
        logger.info(f"Initializing RAGEngine with Ollama at {settings.OLLAMA_BASE_URL}")
        
        # Configure LlamaIndex settings
        Settings.llm = Ollama(
            model="gemma3:1b",
            base_url=settings.OLLAMA_BASE_URL,
            request_timeout=600.0,
        )
        Settings.embed_model = OllamaEmbedding(
            model_name="nomic-embed-text",
            base_url=settings.OLLAMA_BASE_URL,
            request_timeout=600.0,
        )
        Settings.chunk_size = 512

        # Verify Ollama connection
        try:
            self._check_ollama_connection()
        except Exception:
            logger.error("⚠️ RAGEngine started without Ollama connection. RAG features will fail until Ollama is online.")

        # Initialize ChromaDB with retry logic
        self.db = self._init_chroma_client()
            
        self.chroma_collection = self.db.get_or_create_collection("student_mentor_collection")
        self.vector_store = ChromaVectorStore(chroma_collection=self.chroma_collection)
        self.storage_context = StorageContext.from_defaults(vector_store=self.vector_store)

        # Initialize the index from the vector store
        self.index = VectorStoreIndex.from_vector_store(
            self.vector_store, storage_context=self.storage_context
        )

    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        before_sleep=lambda retry_state: logger.warning(
            f"Retrying Ollama connection... (Attempt {retry_state.attempt_number})"
        )
    )
    def _check_ollama_connection(self):
        try:
            # We use a synchronous request here for the startup check
            response = httpx.get(f"{settings.OLLAMA_BASE_URL}/api/tags", timeout=5.0)
            if response.status_code == 200:
                logger.info("✅ Successfully connected to Ollama")
            else:
                raise Exception(f"Ollama returned status {response.status_code}")
        except Exception as e:
            logger.error(f"❌ Failed to connect to Ollama at {settings.OLLAMA_BASE_URL}: {e}")
            raise

    @retry(
        stop=stop_after_attempt(10),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((ValueError, Exception)),
        before_sleep=lambda retry_state: logger.warning(
            f"Retrying ChromaDB connection... (Attempt {retry_state.attempt_number})"
        )
    )
    def _init_chroma_client(self):
        if settings.CHROMA_HOST:
            logger.info(f"Connecting to ChromaDB at {settings.CHROMA_HOST}:{settings.CHROMA_PORT}")
            return chromadb.HttpClient(
                host=settings.CHROMA_HOST,
                port=settings.CHROMA_PORT
            )
        else:
            logger.info("Using local PersistentClient for ChromaDB at ./chroma_db")
            return chromadb.PersistentClient(path="./chroma_db")

    def get_chat_engine(self):
        system_prompt = (
            "Ти — креативний АІ-ментор для студентів. Твоя мета — допомагати вивчати матеріал. "
            "Використовуй наданий контекст (PDF), щоб відповідати на питання. "
            "Пояснюй складнощі через прості метафори та аналогії. "
            "Відповідай українською мовою."
        )
        return self.index.as_chat_engine(
            chat_mode="context", 
            system_prompt=system_prompt
        )
