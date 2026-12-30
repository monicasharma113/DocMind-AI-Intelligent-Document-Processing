
# AI Personal Knowledge Base – Chat with Your Documents

Final-year major project: upload PDFs, DOCX, and TXT files, then ask questions using Retrieval-Augmented Generation (RAG).

## Features


# DocMind-AI-Intelligent-Document-Processing
Upload PDFs, DOCX, and TXT files, then ask questions using Retrieval-Augmented Generation (RAG).
## Features

- Document upload (PDF / DOCX / TXT) with chunking and embeddings
- ChromaDB vector store per user
- RAG chat with source citations
- Email/password authentication (bcrypt)
- Chat history, search, PDF export, summarization
- Query sentiment analysis
- Optional voice input (OpenAI Whisper)
- Free vs Paid limits with Stripe Checkout


## Tech stack

Python, Streamlit, LangChain, ChromaDB, OpenAI, SQLite, Stripe

## Setup

1. Create a virtual environment and install dependencies:

=======
## Tech stack
Python, Streamlit, LangChain, ChromaDB, OpenAI, SQLite, Stripe
## Setup
1. Create a virtual environment and install dependencies:
>>>>>>> origin/main
```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```


2. Copy `.env.example` to `.env` and add your keys (`OPENAI_API_KEY`, optional Stripe keys).

3. Run the app:

```powershell
.\venv\Scripts\python.exe -m streamlit run app.py --server.port 8501
```

Open http://127.0.0.1:8501
2. Copy `.env.example` to `.env` and add your keys (`OPENAI_API_KEY`, optional Stripe keys).
3. Run the app:
```powershell
.\venv\Scripts\python.exe -m streamlit run app.py --server.port 8501
```
Open http://127.0.0.1:8501

**Never commit `.env`.** It contains API secrets.
