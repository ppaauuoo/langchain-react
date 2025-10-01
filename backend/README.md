# MEA History Chat API

This is a FastAPI-based backend for the MEA History Chat application, powered by LangChain with Gemini and SentenceTransformer embeddings.

## Features

- **LangChain Integration**: Uses LangChain for document processing and QA chains
- **Gemini AI**: Powered by Google's Gemini 2.5 Flash Lite model
- **SentenceTransformer Embeddings**: Uses BGE-M3 model for high-quality embeddings
- **FastAPI Backend**: Modern, fast web framework for building APIs
- **ChromaDB Vector Store**: Efficient vector storage and retrieval
- **Document Processing**: Support for uploading and processing documents

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Set up environment variables:
   - Copy `.env.example` to `.env`
   - Add your Google API key: `GOOGLE_API_KEY=your_api_key_here`

3. Run the backend:
   ```bash
   python main.py
   ```

The API will be available at `http://localhost:8000`

## API Endpoints

- `GET /` - Health check
- `POST /chat` - Chat with the AI assistant
- `POST /process-document` - Upload and process documents
- `GET /health` - Detailed health check

## Usage

1. Start the backend server
2. The frontend should be running on `http://localhost:5173`
3. Use the chat interface to ask questions about MEA history
4. Upload documents to expand the knowledge base