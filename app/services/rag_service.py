import os
from typing import List, Dict
import logging

from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import Chroma
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain.chains import RetrievalQA

from app.core.config import settings

logger = logging.getLogger(__name__)

class RAGService:
    def __init__(self):
        self.embeddings = OpenAIEmbeddings(api_key=settings.OPENAI_API_KEY)
        self.llm = ChatOpenAI(model="gpt-3.5-turbo", api_key=settings.OPENAI_API_KEY)
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP
        )
        self.vector_store = Chroma(
            embedding_function=self.embeddings,
            persist_directory="./chroma_db"
        )
        self.documents_loaded = False
    
    def process_document(self, file_path: str):
        """Load and index a document"""
        try:
            if file_path.endswith('.pdf'):
                loader = PyPDFLoader(file_path)
            else:
                loader = TextLoader(file_path)
            
            documents = loader.load()
            chunks = self.text_splitter.split_documents(documents)
            
            self.vector_store.add_documents(chunks)
            self.documents_loaded = True
            
            logger.info(f"Processed {len(chunks)} chunks from {file_path}")
            return True
        
        except Exception as e:
            logger.error(f"Failed to process document: {e}")
            raise
    
    def query(self, question: str) -> Dict:
        """Query documents with a question"""
        try:
            qa_chain = RetrievalQA.from_chain_type(
                llm=self.llm,
                chain_type="stuff",
                retriever=self.vector_store.as_retriever()
            )
            
            result = qa_chain.invoke({"query": question})
            
            return {
                "answer": result["result"],
                "sources": []
            }
        
        except Exception as e:
            logger.error(f"Query failed: {e}")
            return {"answer": f"Error processing question: {str(e)}", "sources": []}
