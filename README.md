# StudMentor 🎓

StudMentor is an AI-powered educational assistant designed to help students learn from their course materials using Retrieval-Augmented Generation (RAG). Upload your PDFs and chat with an AI mentor that understands your specific content.

## 🏗️ Architecture

- **Frontend**: Vue.js 3 + TypeScript + Vite
- **Backend**: FastAPI (Python 3.13)
- **RAG Engine**: LlamaIndex + Ollama
- **Vector Database**: ChromaDB
- **Storage**: MinIO (S3-compatible)
- **Message Broker**: RabbitMQ (for asynchronous PDF processing)

## 🛠️ Prerequisites

- [Docker & Docker Compose](https://docs.docker.com/get-docker/)
- [Ollama](https://ollama.com/) (installed on your host machine)
- Python 3.13+ (optional, for local development)
- Node.js & npm (optional, for local development)

## 🦙 Ollama Setup (Local Environment)

This project is configured to connect to Ollama running on your **local machine (host)**, not inside the Docker network. This allows you to leverage your GPU more easily and share models across different projects.

1.  **Install Ollama**: Follow instructions at [ollama.com](https://ollama.com/).
2.  **Pull required models**:
    ```bash
    ollama pull gemma3:1b
    ollama pull nomic-embed-text
    ```
3.  **Configure Environment Variables**:
    By default, the application uses `http://host.docker.internal:11434` to reach Ollama from inside Docker.
    If you are running the backend locally (outside Docker), it uses `http://localhost:11434`.

    *Note: On Linux, `host.docker.internal` is mapped via `extra_hosts` in `docker-compose.yaml`.*

## 🚀 Quick Start (Docker)

The easiest way to run the entire stack:

1.  Clone the repository:
    ```bash
    git clone <repository-url>
    cd studmentor
    ```

2.  Run with Docker Compose:
    ```bash
    docker-compose up --build
    ```

3.  Access the applications:
    - **Frontend**: [http://localhost:5173](http://localhost:5173)
    - **API Documentation**: [http://localhost:8000/docs](http://localhost:8000/docs)
    - **MinIO Console**: [http://localhost:9001](http://localhost:9001) (User: `admin`, Pass: `password123`)
    - **RabbitMQ Management**: [http://localhost:15672](http://localhost:15672) (User: `admin`, Pass: `admin`)

## 💻 Local Development Setup

### Backend

1.  Navigate to the root directory.
2.  Install dependencies (using `pip` or `uv`):
    ```bash
    # Using uv (recommended)
    uv sync

    # Or using pip
    python -m venv .venv
    source .venv/bin/activate  # On Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    ```
3.  Create a `.env` file based on the settings in `app/core/configs/settings.py`.
4.  Run the API:
    ```bash
    uvicorn app.main:app --reload
    ```
5.  Run the Worker (in a separate terminal):
    ```bash
    python app/worker.py
    ```

### Frontend

1.  Navigate to the `frontend` directory:
    ```bash
    cd frontend
    ```
2.  Install dependencies:
    ```bash
    npm install
    ```
3.  Run the development server:
    ```bash
    npm run dev
    ```

## ⚙️ Configuration

Key environment variables (configurable in `.env` or `docker-compose.yaml`):

| Variable | Description | Default |
|----------|-------------|---------|
| `OLLAMA_BASE_URL` | URL for the Ollama API | `http://localhost:11434` |
| `CHROMA_HOST` | Hostname for ChromaDB | `localhost` |
| `S3_ENDPOINT_URL` | URL for MinIO/S3 | `http://localhost:9000` |
| `RABBITMQ_URL` | Connection string for RabbitMQ | `amqp://admin:admin@localhost:5673/` |

## 📝 Features

- **Document Management**: Upload PDF documents which are then automatically processed and indexed.
- **Asynchronous Processing**: Background workers handle text extraction and vector indexing.
- **AI Chat**: Context-aware chat using the uploaded documents.
- **Secure Auth**: JWT-based authentication system.
