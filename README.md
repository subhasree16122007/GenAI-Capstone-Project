# GenAI Study Assistant

**Codomax Internship Module 06 — GenAI Capstone Project**

A beginner-friendly, modular Generative AI web application built with **Python**, **Streamlit**, **Google Gemini API (`google-genai`)**, **pypdf**, and **ChromaDB**. It combines an AI Chatbot, PDF Document Q&A (RAG), Prompt Engineering Studio, AI Study Tools, and Session Agent Memory in a clean **navy blue and royal blue** interface.

---

## Features

1. **Overview Dashboard** — Live/Offline connection indicator, session metrics, and quick access to all modules.
2. **AI Chatbot** — Multi-turn chat interface using the Google Gemini Interactions API (`gemini-4-hydrogen`), conversation history, session memory context, and one-click chat clearing.
3. **PDF Document Q&A (RAG)** — Upload text-based PDFs, extract text with `pypdf`, split into overlapping chunks, generate embeddings with `gemini-embedding-001`, store/search in ChromaDB, cite page numbers, and clearly report when an answer is not in the document.
4. **Prompt Engineering Studio** — Build and preview role-based prompts, structured explanations, concise summarizations, step-by-step problem solving, and few-shot flashcards.
5. **AI Study Tools** — Dedicated tabs for Text Summarizer, Study Notes Generator, Quiz Generator, Topic Explainer, plus local safe utilities (arithmetic calculator & GenAI glossary).
6. **Agent Memory** — Short-term conversation buffer (`max_context_messages`) and long-term session profile (student name, study goal, learning style, weak topics) with options to clear chat history or reset all memory.

> **Transparent Fallback Policy:** If no `GEMINI_API_KEY` is configured or the API is unreachable, the app clearly displays an **Offline Demo Fallback** banner and never pretends mock output is a real Gemini response.

---

## Technologies Used

- **Frontend / Web UI:** Streamlit (`.streamlit/config.toml` + custom navy/royal blue CSS)
- **LLM API:** Google Gemini API via official `google-genai` SDK (`gemini-4-hydrogen` default; selectable `gemini-3.5-flash-lite`, `gemini-4-neon`)
- **Embeddings:** `gemini-embedding-001`
- **Vector Database:** ChromaDB (persistent local storage in `chroma_db/`, with automatic in-memory TF-IDF fallback when offline)
- **PDF Processing:** `pypdf`
- **Configuration & Security:** `python-dotenv` + environment variables (`.env.example` provided; `.env` excluded by `.gitignore`)

---

## Folder Structure

```text
GenAI-Capstone-Project/
├── .streamlit/
│   └── config.toml                 # Navy & royal blue theme
├── docs/
│   ├── architecture.md             # Mermaid system & RAG diagrams
│   ├── demo_video_checklist.md     # Recording checklist
│   ├── linkedin_post_draft.md      # Draft LinkedIn post with placeholders
│   └── screenshots_guide.md        # Screenshot checklist & tips
├── practical/                      # Module 06 Practical scripts (preserved)
├── project/
│   ├── app.py                      # Main Streamlit application
│   ├── config.py                   # Env config & model settings
│   ├── styles.py                   # Custom navy & royal blue CSS
│   └── utils/
│       ├── __init__.py
│       ├── llm_service.py          # Gemini Interactions API + labelled fallback
│       ├── memory_manager.py       # Short-term buffer + long-term profile
│       ├── prompt_templates.py     # Role-based & structured prompts
│       ├── rag_service.py          # PDF extraction, chunking, embeddings, ChromaDB
│       └── study_tools.py          # Summarizer, notes, quiz, explainer, helpers
├── theory/                         # Module 06 Theory notes (preserved)
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

---

## Local Setup Instructions

### 1. Prerequisites
- Python **3.10+** installed and added to `PATH`
- A Google Gemini API key from [Google AI Studio](https://aistudio.google.com/)

### 2. Create a Virtual Environment & Install Dependencies
```powershell
cd "GenAI-Capstone-Project"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Configure Environment Variables
```powershell
Copy-Item .env.example .env
```
Open `.env` and replace `your_gemini_api_key_here` with your real `GEMINI_API_KEY`.  
**Security note:** Never commit `.env` to GitHub. It is already listed in `.gitignore`.

### 4. Run the Application
```powershell
streamlit run project/app.py
```
The app will open in your browser at `http://localhost:8501`.

*(Optional)* To run the standalone Module 06 practical scripts:
```powershell
python practical/01_LLM_Integration.py
python practical/02_Prompt_Engineering.py
python practical/03_RAG_Demo.py
python practical/04_Tool_Calling.py
python practical/05_Agent_Memory.py
```

---

## GitHub Deployment Guide

1. Create a new repository on GitHub (e.g., `GenAI-Study-Assistant`).
2. Confirm `.env` and `chroma_db/` are **not** staged:
   ```powershell
   git init
   git status
   ```
3. Commit and push:
   ```powershell
   git add .
   git commit -m "Initial commit: GenAI Study Assistant capstone project"
   git branch -M main
   git remote add origin https://github.com/<YOUR_USERNAME>/<YOUR_REPO_NAME>.git
   git push -u origin main
   ```

## Streamlit Community Cloud Deployment

1. Go to [share.streamlit.io](https://share.streamlit.io/) and sign in with GitHub.
2. Click **Create app** and select your repository and `main` branch.
3. Set **Main file path** to:
   ```text
   project/app.py
   ```
4. Click **Advanced settings** → **Secrets** and add:
   ```toml
   GEMINI_API_KEY = "your_real_gemini_api_key"
   GEMINI_MODEL = "gemini-4-hydrogen"
   GEMINI_EMBEDDING_MODEL = "gemini-embedding-001"
   ```
5. Click **Deploy** and wait for dependencies in `requirements.txt` to install.

---

## Additional Documentation

- [Architecture Diagram (Mermaid)](docs/architecture.md)
- [Screenshots Guide](docs/screenshots_guide.md)
- [Demo Video Recording Checklist](docs/demo_video_checklist.md)
- [LinkedIn Post Draft](docs/linkedin_post_draft.md)
