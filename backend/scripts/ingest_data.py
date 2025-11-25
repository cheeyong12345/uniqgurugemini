"""
Data Ingestion Script for WhatsApp Customer Service Bot
Loads documents, structured data, and web content into vector database using LangChain
"""
import os
import sys
import hashlib
from pathlib import Path
from typing import List
from datetime import datetime

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import (
    PyPDFLoader,
    TextLoader,
    Docx2txtLoader,
    CSVLoader,
    JSONLoader,
    WebBaseLoader
)
from langchain_community.vectorstores import Chroma, FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_openai import OpenAIEmbeddings
from langchain_core.documents import Document
from loguru import logger

from config import settings
from src.database import SessionLocal, KnowledgeUpdate


class DataIngestion:
    """Handle data ingestion from various sources into vector database"""

    def __init__(self):
        """Initialize data ingestion pipeline"""
        self.embeddings = self._initialize_embeddings()
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
            length_function=len,
        )
        self.vector_store = None
        self.db = SessionLocal()
        logger.info("Data Ingestion initialized")

    def _initialize_embeddings(self):
        """Initialize embedding model"""
        if settings.embedding_provider == "openai":
            return OpenAIEmbeddings(api_key=settings.openai_api_key)
        else:  # huggingface
            return HuggingFaceEmbeddings(
                model_name=settings.embedding_model
            )

    def _calculate_file_hash(self, file_path: str) -> str:
        """Calculate MD5 hash of file"""
        md5_hash = hashlib.md5()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                md5_hash.update(chunk)
        return md5_hash.hexdigest()

    def load_documents(self, file_path: str) -> List[Document]:
        """Load documents based on file type"""
        file_path = Path(file_path)

        if not file_path.exists():
            logger.error(f"File not found: {file_path}")
            return []

        try:
            # Determine loader based on file extension
            if file_path.suffix == '.pdf':
                loader = PyPDFLoader(str(file_path))
            elif file_path.suffix == '.txt':
                loader = TextLoader(str(file_path))
            elif file_path.suffix in ['.doc', '.docx']:
                loader = Docx2txtLoader(str(file_path))
            elif file_path.suffix == '.csv':
                loader = CSVLoader(str(file_path))
            elif file_path.suffix == '.json':
                loader = JSONLoader(
                    str(file_path),
                    jq_schema='.',
                    text_content=False
                )
            else:
                logger.warning(f"Unsupported file type: {file_path.suffix}")
                return []

            documents = loader.load()
            logger.info(f"Loaded {len(documents)} documents from {file_path.name}")
            return documents

        except Exception as e:
            logger.error(f"Error loading {file_path}: {e}")
            return []

    def load_from_url(self, url: str) -> List[Document]:
        """Load content from URL"""
        try:
            loader = WebBaseLoader(url)
            documents = loader.load()
            logger.info(f"Loaded {len(documents)} documents from {url}")
            return documents
        except Exception as e:
            logger.error(f"Error loading URL {url}: {e}")
            return []

    def process_directory(self, directory_path: str, recursive: bool = True) -> List[Document]:
        """Process all supported files in a directory"""
        directory = Path(directory_path)
        all_documents = []

        if not directory.exists():
            logger.error(f"Directory not found: {directory}")
            return []

        pattern = "**/*" if recursive else "*"
        supported_extensions = ['.pdf', '.txt', '.docx', '.doc', '.csv', '.json']

        for file_path in directory.glob(pattern):
            if file_path.is_file() and file_path.suffix in supported_extensions:
                docs = self.load_documents(str(file_path))
                all_documents.extend(docs)

        logger.info(f"Processed {len(all_documents)} documents from {directory}")
        return all_documents

    def chunk_documents(self, documents: List[Document]) -> List[Document]:
        """Split documents into chunks"""
        chunks = self.text_splitter.split_documents(documents)
        logger.info(f"Split into {len(chunks)} chunks")
        return chunks

    def create_vector_store(self, documents: List[Document], force_recreate: bool = False):
        """Create or update vector store"""
        if not documents:
            logger.warning("No documents to process")
            return

        chunks = self.chunk_documents(documents)

        try:
            if settings.vector_store_type == "chromadb":
                vector_store_path = settings.get_vector_store_path()

                if force_recreate and vector_store_path.exists():
                    import shutil
                    shutil.rmtree(vector_store_path)
                    logger.info("Removed existing ChromaDB vector store")

                self.vector_store = Chroma.from_documents(
                    documents=chunks,
                    embedding=self.embeddings,
                    persist_directory=str(vector_store_path),
                    collection_name="knowledge_base"
                )
                self.vector_store.persist()
                logger.info(f"Created ChromaDB vector store with {len(chunks)} chunks")

            elif settings.vector_store_type == "faiss":
                vector_store_path = settings.get_vector_store_path() / "faiss_index"

                if vector_store_path.exists() and not force_recreate:
                    # Load existing and add new documents
                    self.vector_store = FAISS.load_local(
                        str(vector_store_path),
                        self.embeddings,
                        allow_dangerous_deserialization=True
                    )
                    self.vector_store.add_documents(chunks)
                    logger.info(f"Added {len(chunks)} chunks to existing FAISS index")
                else:
                    # Create new vector store
                    if vector_store_path.exists():
                        import shutil
                        shutil.rmtree(vector_store_path)

                    self.vector_store = FAISS.from_documents(chunks, self.embeddings)
                    logger.info(f"Created new FAISS index with {len(chunks)} chunks")

                # Save FAISS index
                vector_store_path.parent.mkdir(parents=True, exist_ok=True)
                self.vector_store.save_local(str(vector_store_path))

            logger.info("Vector store created successfully")

        except Exception as e:
            logger.error(f"Error creating vector store: {e}")
            raise

    def log_ingestion(self, source_path: str, update_type: str, num_chunks: int, status: str = "completed"):
        """Log data ingestion to database"""
        try:
            file_hash = None
            if Path(source_path).exists():
                file_hash = self._calculate_file_hash(source_path)

            update = KnowledgeUpdate(
                update_type=update_type,
                source_path=source_path,
                file_hash=file_hash,
                num_chunks=num_chunks,
                status=status,
                completed_at=datetime.now() if status == "completed" else None
            )
            self.db.add(update)
            self.db.commit()
            logger.info(f"Logged ingestion: {source_path}")
        except Exception as e:
            logger.error(f"Error logging ingestion: {e}")
            self.db.rollback()

    def ingest_from_documents_folder(self):
        """Ingest all documents from data/documents folder"""
        docs_path = Path(__file__).parent.parent / "data" / "documents"
        if docs_path.exists():
            documents = self.process_directory(str(docs_path))
            if documents:
                self.create_vector_store(documents, force_recreate=True)
                self.log_ingestion(str(docs_path), "document", len(documents))
        else:
            logger.warning(f"Documents folder not found: {docs_path}")

    def ingest_from_structured_folder(self):
        """Ingest structured data from data/structured folder"""
        structured_path = Path(__file__).parent.parent / "data" / "structured"
        if structured_path.exists():
            documents = self.process_directory(str(structured_path))
            if documents:
                self.create_vector_store(documents)
                self.log_ingestion(str(structured_path), "structured", len(documents))
        else:
            logger.warning(f"Structured folder not found: {structured_path}")


def main():
    """Main ingestion function"""
    logger.info("Starting data ingestion...")

    ingestion = DataIngestion()

    # Ingest from documents folder
    logger.info("Processing documents folder...")
    ingestion.ingest_from_documents_folder()

    # Ingest from structured data folder
    logger.info("Processing structured data folder...")
    ingestion.ingest_from_structured_folder()

    logger.info("Data ingestion completed!")


if __name__ == "__main__":
    main()
