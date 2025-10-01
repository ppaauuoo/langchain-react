from pydantic import BaseModel
from typing import Optional
from pathlib import Path
from tqdm import tqdm
import shutil
import os

from langchain_community.document_loaders import (
    UnstructuredMarkdownLoader,
    PyPDFLoader,
    Docx2txtLoader,
    TextLoader,
)

from langchain.chat_models import init_chat_model
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma


# Pydantic models for request/response
class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    session_id: str


class DocumentProcessResponse(BaseModel):
    message: str
    document_count: int


class MeaChat:
    def __init__(self):
        tasks = [
            self.init_llm,
            self.load_docs,
            self.split_docs,
            self.init_embeddings,
            self.init_vectorstore,
        ]
        for task in tqdm(tasks, desc="Initializing MeaChat"):
            try:
                task()
            except Exception as e:
                print(f"Error in {task.__name__}: {e}")
                raise

    def init_llm(self):
        print("Initializing LLM...")
        try:
            self.llm = init_chat_model("google_genai:gemini-2.5-flash")
            print("LLM initialized successfully")
        except Exception as e:
            print(f"Error initializing LLM: {e}")

    def load_docs(self):
        data_dir = Path("./data")
        self.docs = []

        if not data_dir.exists():
            print(f"Warning: Data directory {data_dir} does not exist")
            return

        for file_path in data_dir.glob("*"):
            if file_path.is_file():
                try:
                    if file_path.suffix == ".pdf":
                        loader = PyPDFLoader(str(file_path))
                    elif file_path.suffix == ".docx":
                        loader = Docx2txtLoader(str(file_path))
                    elif file_path.suffix == ".txt":
                        loader = TextLoader(str(file_path))
                    elif file_path.suffix == ".md":
                        loader = UnstructuredMarkdownLoader(str(file_path))
                    else:
                        print(f"Skipping unsupported file type: {file_path.suffix}")
                        continue

                    docs = loader.load()
                    self.docs.extend(docs)
                    print(f"Loaded {len(docs)} documents from {file_path}")
                except Exception as e:
                    print(f"Error loading {file_path}: {e}")
                    continue

        if not self.docs:
            print("Warning: No documents were loaded")

    def split_docs(self):
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000, chunk_overlap=200
        )
        self.all_splits = text_splitter.split_documents(self.docs)

    def init_embeddings(self):
        print("Initializing embeddings...")
        try:
            self.embeddings = HuggingFaceEmbeddings(model_name="BAAI/bge-m3")
            print("Embeddings initialized successfully")
        except Exception as e:
            print(f"Error initializing embeddings: {e}")

    def init_vectorstore(self):
        print("Initializing vector store...")
        try:
            # Clean up existing chroma_db if it exists and might be corrupted
            if os.path.exists("./chroma_db"):
                print("Cleaning up existing chroma_db directory...")
                shutil.rmtree("./chroma_db")

            self.vector_store = Chroma(
                collection_name="meahist",
                embedding_function=self.embeddings,
                persist_directory="./chroma_db",
            )

            print("Adding documents to vector store...")
            _ = self.vector_store.add_documents(documents=self.all_splits)
            print("Vector store initialized successfully")
        except Exception as e:
            print(f"Error initializing vector store: {e}")
            raise
