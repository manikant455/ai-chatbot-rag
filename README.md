# 🤖 AI Chatbot with RAG (Retrieval-Augmented Generation)

> Upload documents and chat with them using AI. Built with FastAPI, LangChain, and ChromaDB.

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109-009688.svg)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED.svg)](https://www.docker.com/)
[![OpenAI](https://img.shields.io/badge/LangChain-RAG-412991.svg)](https://langchain.com/)

---

## ✨ Features

- 📄 Upload PDF and TXT documents
- 🔍 Automatic text chunking and embedding
- 🧠 RAG-based question answering
- 💾 Vector storage with ChromaDB
- 🚀 FastAPI REST API
- 🐳 Docker support
- ⚡ Works without API key (fallback mode)

---

## 🛠️ Tech Stack

| Technology | Purpose |
|------------|---------|
| Python 3.11 | Core language |
| FastAPI | Web framework |
| LangChain | RAG pipeline |
| OpenAI | Embeddings & Chat |
| ChromaDB | Vector database |
| PyPDF | PDF processing |
| Docker | Containerization |

---

## 📁 Project Structure
ai-chatbot-rag/
├── app/
│ ├── main.py
│ ├── api/
│ │ └── routes.py
│ ├── services/
│ │ └── rag_service.py
│ └── core/
│ └── config.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md

text

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- OpenAI API Key

### Local Installation

```bash
git clone https://github.com/manikant455/ai-chatbot-rag.git
cd ai-chatbot-rag

python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt

cp .env.example .env
# Add your OPENAI_API_KEY

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
Open http://localhost:8000/docs

Docker
bash
docker-compose up --build
📚 API Endpoints
Method	Endpoint	Description
POST	/api/v1/upload	Upload document
POST	/api/v1/chat	Ask questions
GET	/api/v1/health	Health check
Usage
1. Upload Document:

bash
curl -X POST http://localhost:8000/api/v1/upload \
  -F "file=@document.pdf"
2. Ask Questions:

bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"question": "What is this document about?"}'
3. Using Swagger UI:

Open http://localhost:8000/docs

Upload file via /api/v1/upload

Chat via /api/v1/chat

⚙️ Configuration
env
OPENAI_API_KEY=sk-your-key-here
👤 Author
Manikant

GitHub: @manikant455