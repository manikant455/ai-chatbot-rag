from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from typing import List
import os
import shutil
import uuid
from datetime import datetime

from app.core.config import settings
from app.services.rag_service import RAGService

router = APIRouter()
rag_service = None

def get_rag_service():
    global rag_service
    if rag_service is None:
        if not settings.OPENAI_API_KEY:
            return None
        try:
            rag_service = RAGService()
        except Exception:
            return None
    return rag_service

@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """Upload a PDF or TXT document"""
    try:
        if not file.filename.endswith(('.pdf', '.txt')):
            raise HTTPException(status_code=400, detail="Only PDF and TXT files allowed")
        
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        
        file_id = str(uuid.uuid4())
        file_path = os.path.join(settings.UPLOAD_DIR, f"{file_id}_{file.filename}")
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        service = get_rag_service()
        if service:
            service.process_document(file_path)
        
        return {
            "id": file_id,
            "filename": file.filename,
            "status": "processed",
            "uploaded_at": datetime.utcnow().isoformat(),
            "rag_enabled": service is not None
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/chat")
async def chat(request: dict):
    """Ask questions about uploaded documents"""
    try:
        question = request.get("question", "")
        if not question:
            raise HTTPException(status_code=400, detail="Question is required")
        
        service = get_rag_service()
        
        if service:
            answer = service.query(question)
            return {
                "question": question,
                "answer": answer["answer"],
                "sources": answer.get("sources", []),
                "mode": "rag"
            }
        else:
            return {
                "question": question,
                "answer": "⚠️ OpenAI API key not configured. Set OPENAI_API_KEY in .env to enable RAG.",
                "sources": [],
                "mode": "fallback"
            }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def health():
    service = get_rag_service()
    return {
        "status": "healthy",
        "rag_available": service is not None,
        "timestamp": datetime.utcnow().isoformat()
    }
