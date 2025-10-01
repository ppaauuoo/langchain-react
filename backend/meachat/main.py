import os
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import uuid
from langchain.agents import create_agent

from langgraph.checkpoint.memory import InMemorySaver

from langchain_community.document_loaders import (
    UnstructuredMarkdownLoader,
    PyPDFLoader,
    Docx2txtLoader,
    TextLoader,
)

from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_core.tools.convert import tool


from contextlib import asynccontextmanager

from meachat.models import MeaChat, ChatResponse, ChatRequest, DocumentProcessResponse


# Global instance for chat functionality
chat_instance = None
chat_sessions = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    global chat_instance
    chat_instance = MeaChat()
    yield


app = FastAPI(title="MEA History Chat API", version="1.0.0", lifespan=lifespan)

# CORS middleware for frontend connection
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_chat_instance():
    global chat_instance
    if chat_instance is None:
        chat_instance = MeaChat()
    return chat_instance


# Construct a tool for retrieving context
@tool(response_format="content_and_artifact")
def retrieve_context(query: str):
    """Retrieve information to help answer a query."""
    instance = get_chat_instance()
    retrieved_docs = instance.vector_store.similarity_search(query, k=2)
    serialized = "\n\n".join(
        (f"Source: {doc.metadata}\nContent: {doc.page_content}")
        for doc in retrieved_docs
    )
    return serialized, retrieved_docs


def get_agent(session_id: str = None):
    if session_id and session_id in chat_sessions:
        return chat_sessions[session_id]

    instance = get_chat_instance()
    tools = [retrieve_context]
    prompt = (
        "You have access to a tool that retrieves context from MEA history documents. "
        "Use the tool to help answer user queries about MEA(การไฟฟ้านครหลวง) history and related topics."
        "You are Thai male assistant, only answer in Thai"
        "Keep your answer under 5 lines"
    )
    agent = create_agent(
        instance.llm, tools, prompt=prompt, checkpointer=InMemorySaver()
    )

    if session_id:
        chat_sessions[session_id] = agent

    return agent


# API Endpoints
@app.get("/")
async def root():
    return {"message": "MEA History Chat API is running"}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    max_retries = 2
    last_error = None

    for attempt in range(max_retries + 1):
        try:
            # Generate or use existing session ID
            session_id = request.session_id or str(uuid.uuid4())

            # Get or create agent for this session
            agent = get_agent(session_id)

            # Process the chat message
            final_response = agent.invoke(
                {"messages": [{"role": "user", "content": request.message}]},
                {"configurable": {"thread_id": session_id}},
            )

            # Get the final response
            response_text = ""
            if "messages" in final_response and final_response["messages"]:
                last_message = final_response["messages"][-1]
                if hasattr(last_message, "content"):
                    response_text = last_message.content

            return ChatResponse(
                response=response_text or "ขออภัย ฉันไม่สามารถตอบคำถามได้ในขณะนี้",
                session_id=session_id,
            )
        except Exception as e:
            last_error = e
            if attempt < max_retries:
                continue
            raise HTTPException(
                status_code=500, detail=f"Error processing chat request: {str(e)}"
            )


@app.post("/process-document", response_model=DocumentProcessResponse)
async def process_document(file: UploadFile = File(...)):
    try:
        instance = get_chat_instance()

        # Save uploaded file temporarily
        temp_file_path = f"./temp_{file.filename}"
        with open(temp_file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)

        # Load document based on file type
        if file.filename.endswith(".pdf"):
            loader = PyPDFLoader(temp_file_path)
        elif file.filename.endswith(".docx"):
            loader = Docx2txtLoader(temp_file_path)
        elif file.filename.endswith(".txt"):
            loader = TextLoader(temp_file_path)
        elif file.filename.endswith(".md"):
            loader = UnstructuredMarkdownLoader(temp_file_path)
        else:
            raise HTTPException(status_code=400, detail="Unsupported file type")

        # Load and split documents
        docs = loader.load()
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000, chunk_overlap=200
        )
        all_splits = text_splitter.split_documents(docs)

        # Add to vector store
        instance.vector_store.add_documents(documents=all_splits)

        # Clean up temporary file
        os.remove(temp_file_path)

        # Clear all cached chat sessions to force agent recreation with updated vector store
        chat_sessions.clear()

        return DocumentProcessResponse(
            message=f"Document '{file.filename}' processed successfully",
            document_count=len(all_splits),
        )
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error processing document: {str(e)}"
        )


@app.get("/health")
async def health_check():
    return {"status": "healthy", "sessions": len(chat_sessions)}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
