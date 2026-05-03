import logging
import sys
from llama_index.core import Document
from app.infrastructure.rag_engine import RAGEngine

# Configure logging to see what's happening
logging.basicConfig(stream=sys.stdout, level=logging.INFO)

def test_rag():
    print("🚀 Initializing RAGEngine...")
    try:
        rag = RAGEngine()
        print("✅ RAGEngine initialized.")
        
        print("📝 Creating dummy document...")
        doc = Document(text="This is a test document for ChromaDB integration.", metadata={"test": "true"})
        
        print("🔍 Attempting to insert document into index...")
        rag.index.insert(doc)
        print("✅ Document inserted successfully.")
        
        print("🔎 Attempting a simple query...")
        query_engine = rag.index.as_query_engine()
        response = query_engine.query("What is this document about?")
        print(f"🤖 Response: {response}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_rag()
