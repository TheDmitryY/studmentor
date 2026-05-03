import logging
import sys
import asyncio
import httpx
import chromadb
from llama_index.core import (
    VectorStoreIndex,
    SimpleDirectoryReader,
    StorageContext,
    Settings,
)
from llama_index.llms.ollama import Ollama
from llama_index.embeddings.ollama import OllamaEmbedding
from llama_index.vector_stores.chroma import ChromaVectorStore

# 1. Логування
logging.basicConfig(stream=sys.stdout, level=logging.INFO)


async def main():
    # Використовуємо один клієнт для всього додатка
    # timeout=None для довгої обробки на CPU
    custom_client = httpx.AsyncClient(
        timeout=None,
        limits=httpx.Limits(max_connections=10, max_keepalive_connections=5),
    )

    Settings.llm = Ollama(
        model="gemma3:1b",
        base_url="http://127.0.0.1:11434",
        custom_client=custom_client,
        request_timeout=600.0,
    )
    Settings.embed_model = OllamaEmbedding(
        model_name="nomic-embed-text",
        base_url="http://127.0.0.1:11434",
        custom_client=custom_client,
        request_timeout=600.0,
    )
    Settings.chunk_size = 512
    Settings.embed_batch_size = 1

    # 3. Ініціалізація ChromaDB
    db = chromadb.PersistentClient(path="./chroma_db")
    chroma_collection = db.get_or_create_collection("student_mentor_collection")
    vector_store = ChromaVectorStore(chroma_collection=chroma_collection)
    storage_context = StorageContext.from_defaults(vector_store=vector_store)

    # 4. Завантаження та індексація (асинхронно)
    print("⏳ Завантаження та індексація PDF (це може тривати кілька хвилин)...")
    # Читаємо файли (це синхронна операція в LlamaIndex, але вона швидка)
    reader = SimpleDirectoryReader(input_files=["test.pdf"])
    documents = reader.load_data()

    # Створюємо індекс. Тут AsyncClient почне працювати з Ollama
    index = VectorStoreIndex.from_documents(
        documents, storage_context=storage_context, show_progress=True
    )

    # 5. Створюємо Chat Engine
    system_prompt = (
        "Ти — креативний АІ-ментор для студентів. Твоя мета — допомагати вивчати матеріал. "
        "Використовуй наданий контекст (PDF), щоб відповідати на питання. "
        "Пояснюй складнощі через прості метафори та аналогії. "
        "Відповідай українською мовою."
    )

    chat_engine = index.as_chat_engine(
        chat_mode="context", system_prompt=system_prompt, response_model="compact"
    )

    print("✅ Ментор готовий до спілкування!")

    # 6. Цикл чату (теж асинхронний)
    while True:
        # input() — синхронний, але в простому скрипті це ок.
        # Для реального API тут буде асинхронний ендпоїнт.
        user_query = input("👨‍🎓 Студент: ")
        if user_query.lower() in ["exit", "вихід"]:
            break

        # Використовуємо achat для асинхронної відповіді
        response = await chat_engine.achat(user_query)
        print(f"🤖 Ментор: {response}")

    await custom_client.aclose()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nБувай! Успіхів у навчанні.")
