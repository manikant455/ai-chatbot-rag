from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import Dict
import os
import shutil
import uuid
from datetime import datetime

from app.core.config import settings

router = APIRouter()
rag_service = None

def get_rag_service():
    global rag_service
    if rag_service is None and settings.OPENAI_API_KEY:
        try:
            from app.services.rag_service import RAGService
            rag_service = RAGService()
        except Exception as e:
            print(f"RAG service not available: {e}")
            return None
    return rag_service

@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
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
async def chat(request: Dict):
    try:
        question = request.get("question", "")
        if not question:
            raise HTTPException(status_code=400, detail="Question required")
        
        service = get_rag_service()
        
        if service:
            answer = service.query(question)
            return {
                "question": question,
                "answer": answer["answer"],
                "mode": "rag"
            }
        else:
            return {
                "question": question,
                "answer": "Set OPENAI_API_KEY in .env to enable RAG chat.",
                "mode": "fallback"
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def health():
    service = get_rag_service()
    return {
        "status": "healthy",
        "rag_available": service is not None
    }
