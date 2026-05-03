import asyncio
import httpx
from llama_index.core import Settings, VectorStoreIndex, SimpleDirectoryReader
from llama_index.llms.ollama import Ollama
from llama_index.embeddings.ollama import OllamaEmbedding


async def main():
    # Налаштовуємо асинхронний клієнт без таймаутів
    timeout = httpx.Timeout(None)  # Взагалі вимикаємо таймаут
    async_client = httpx.AsyncClient(timeout=timeout)

    # Налаштування Settings
    Settings.llm = Ollama(
        model="gemma3:1b", base_url="http://127.0.0.1:11434", custom_client=async_client
    )
    Settings.embed_model = OllamaEmbedding(
        model_name="nomic-embed-text",
        base_url="http://127.0.0.1:11434",
        custom_client=async_client,
    )

    # Спробуємо спочатку просто викликати модель без PDF
    print("🤖 Тест зв'язку з Gemma 3...")
    try:
        response = await Settings.llm.acomplete("Привіт! Ти мене чуєш?")
        print(f"Відповідь моделі: {response}")
    except Exception as e:
        print(f"❌ Помилка зв'язку: {e}")
        return

    # Якщо тест пройшов, спробуй завантажити маленький PDF (1-2 сторінки)
    # print("📄 Починаємо індексацію...")
    # documents = SimpleDirectoryReader(input_files=["test.pdf"]).load_data()
    # index = await VectorStoreIndex.from_documents(documents, show_progress=True)
    # ...


if __name__ == "__main__":
    asyncio.run(main())
