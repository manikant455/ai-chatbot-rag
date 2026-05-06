import logging
from typing import Dict
from app.core.config import settings

logger = logging.getLogger(__name__)

class RAGService:
    def __init__(self):
        from langchain_openai import OpenAIEmbeddings, ChatOpenAI
        from langchain_community.vectorstores import Chroma
        from langchain_text_splitters import RecursiveCharacterTextSplitter
        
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
    
    def process_document(self, file_path: str):
        try:
            from langchain_community.document_loaders import PyPDFLoader, TextLoader
            
            if file_path.endswith('.pdf'):
                loader = PyPDFLoader(file_path)
            else:
                loader = TextLoader(file_path)
            
            documents = loader.load()
            chunks = self.text_splitter.split_documents(documents)
            self.vector_store.add_documents(chunks)
            logger.info(f"Processed {len(chunks)} chunks")
            return True
        except Exception as e:
            logger.error(f"Failed: {e}")
            raise
    
    def query(self, question: str) -> Dict:
        try:
            docs = self.vector_store.similarity_search(question, k=3)
            context = "\n\n".join([doc.page_content for doc in docs])
            
            from langchain_core.prompts import ChatPromptTemplate
            from langchain_core.output_parsers import StrOutputParser
            
            prompt = ChatPromptTemplate.from_template(
                "Answer based on context below:\n\nContext: {context}\n\nQuestion: {question}\n\nAnswer:"
            )
            
            messages = prompt.format_messages(context=context, question=question)
            response = self.llm.invoke(messages)
            
            return {"answer": response.content, "sources": []}
        except Exception as e:
            logger.error(f"Query failed: {e}")
            return {"answer": f"Error: {str(e)}", "sources": []}
