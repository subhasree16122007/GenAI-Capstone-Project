# GenAI Study Assistant — Architecture Documentation

This document visualizes the end-to-end architecture and PDF RAG pipeline of the **GenAI Study Assistant** (`Codomax Internship Module 06`).

## 1. High-Level System Architecture

```mermaid
flowchart TD
    User["Student / User"] --> UI["Streamlit Web UI (project/app.py)"]
    UI --> Sidebar["Sidebar Navigation & API Settings"]
    UI --> Overview["Overview Dashboard"]
    UI --> Chat["AI Chatbot"]
    UI --> RAGPage["PDF Document Q&A (RAG)"]
    UI --> PromptPage["Prompt Engineering Studio"]
    UI --> ToolsPage["AI Study Tools"]
    UI --> MemoryPage["Agent Memory Manager"]

    Chat --> Memory["memory_manager.py (Short-Term Buffer + Long-Term Profile)"]
    MemoryPage --> Memory
    PromptPage --> Templates["prompt_templates.py"]
    ToolsPage --> StudyTools["study_tools.py"]

    Chat --> LLM["llm_service.py (GeminiService)"]
    PromptPage --> LLM
    ToolsPage --> LLM
    RAGPage --> RAG["rag_service.py"]
    RAG --> LLM

    LLM --> Config["config.py (.env / python-dotenv)"]
    LLM --> GeminiAPI["Google Gemini API (gemini-4-hydrogen)"]
    LLM -. "When API key missing/unavailable" .-> Fallback["Clearly Labelled Offline Demo Fallback"]
```

## 2. PDF Document Q&A (RAG) Pipeline

```mermaid
flowchart LR
    PDF["Uploaded PDF"] --> Extract["Extract Page Text (pypdf)"]
    Extract --> Chunk["Overlapping Chunking (800 chars, 150 overlap)"]
    Chunk --> Embed["Generate Embeddings (gemini-embedding-001)"]
    Embed --> Store["ChromaDB Vector Store (chroma_db/)"]

    Query["Student Question"] --> QEmbed["Query Embedding"]
    QEmbed --> Search["Top-K Cosine Similarity Search"]
    Store --> Search
    Search --> Grounded{"Relevant Chunks Found?"}
    Grounded -- Yes --> PromptAug["Build Grounded Prompt with Page Citations"]
    PromptAug --> Gen["Gemini API Answer"]
    Grounded -- No --> Refuse["Return: 'Not found in uploaded document'"]
```

## 3. Component Mapping to Module 06 Practicals

| Application Module | Corresponding Practical | Concept Reused |
|---|---|---|
| `project/utils/llm_service.py` | `practical/01_LLM_Integration.py` | Clean client wrapper & standardized response object |
| `project/utils/prompt_templates.py` | `practical/02_Prompt_Engineering.py` | Role-based, few-shot, CoT & structured prompt builders |
| `project/utils/rag_service.py` | `practical/03_RAG_Demo.py` | Chunking, TF-IDF cosine fallback & grounded citations |
| `project/utils/study_tools.py` | `practical/04_Tool_Calling.py` | Safe AST calculator & local glossary helpers |
| `project/utils/memory_manager.py` | `practical/05_Agent_Memory.py` | Sliding-window short-term buffer + long-term facts |
