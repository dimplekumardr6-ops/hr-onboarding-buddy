# HR Onboarding Buddy 🤖

An AI-powered HR assistant that helps employees get answers to HR-related questions, understand company policies, and check their leave balances.

The project combines Retrieval-Augmented Generation (RAG), LangGraph, and Model Context Protocol (MCP) to provide context-aware HR assistance.

## 🚀 Features

- HR handbook question answering using RAG.
- Employee leave balance retrieval using MCP.
- Intelligent question classification and routing using LangGraph.
- Semantic search using ChromaDB.
- Context-based answer generation using Groq LLM.
- Basic employee access checks.
- Streamlit-based interactive chatbot.

## 🛠️ Technology Stack

| Component           | Technology                |
| ------------------- | ------------------------- |
| Frontend            | Streamlit                 |
| Backend             | FastAPI                   |
| Agent Orchestration | LangGraph                 |
| LLM                 | Groq - openai/gpt-oss-20b |
| RAG Framework       | LangChain                 |
| Vector Database     | ChromaDB                  |
| Embeddings          | Hugging Face              |
| Tool Integration    | MCP                       |
| Language            | Python                    |

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[Employee] --> B[Streamlit Frontend]
    B --> C[FastAPI Backend]
    C --> D[LangGraph Agent]
    D --> E{Question Router}

    E -->|HR Question| F[RAG Pipeline]
    E -->|Leave Question| G[MCP Server]
    E -->|Other Question| H[General Response]

    F --> I[ChromaDB]
    I --> J[Retrieved Context]
    J --> K[Groq LLM]

    G --> L[Leave Balance Tool]
    L --> M[Employee Leave Data]

    K --> N[Final Answer]
    M --> N
    H --> N
    N --> B
```

## 🔄 LangGraph Workflow

```mermaid
flowchart TD
    A([START]) --> B[Receive Question]
    B --> C[Classify Question]
    C --> D{Route Question}

    D -->|HR Question| E[RAG Node]
    E --> F[Retrieve Documents]
    F --> G[Generate Answer using Groq]

    D -->|Leave Question| H[Leave Balance Node]
    H --> I[Call MCP Tool]
    I --> J[Check Employee Access]
    J --> K[Prepare Leave Response]

    D -->|Other Question| L[General Response Node]

    G --> M([END])
    K --> M
    L --> M
```

## 📚 RAG Pipeline

```mermaid
flowchart TD
    A[HR Handbook Documents]
    B[Document Loading]
    C[Text Chunking]
    D[Generate Embeddings]
    E[(ChromaDB)]

    F[Employee Question]
    G[Question Embedding]
    H[Similarity Search]
    I[Retrieve Relevant Context]
    J[Groq LLM]
    K[Final Answer]

    A --> B --> C --> D --> E
    F --> G --> H
    E --> H
    H --> I --> J
    F --> J
    J --> K
```

## 📁 Project Structure

```text
hr-onboarding-buddy/
│
├── app/
│   │
│   ├── agent/
│   │   ├── graph.py
│   │   ├── nodes.py
│   │   └── state.py
│   │
│   ├── mcp_server/
│   │   ├── server.py
│   │   └── client.py
│   │
│   ├── rag/
│   │   ├── embeddings.py
│   │   ├── generator.py
│   │   ├── retriever.py
│   │   └── ingest.py
│   │
│   └── main.py
│
├── frontend/
│   └── app.py
│
├── data/
│   └── documents/
│
├── requirements.txt
├── .env
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/dimplekumardr6-ops/hr-onboarding-buddy.git
cd hr-onboarding-buddy
```

### 2. Create virtual environment

```bash
python -m venv venv
```

### 3. Activate virtual environment (Windows)

```bash
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL_NAME=openai/gpt-oss-20b,
```

### 6. Ingest HR documents

```bash
python -m app.rag.ingest
```

### 7. Start FastAPI backend

```bash
uvicorn app.main:app --reload
```

### 8. Start Streamlit frontend

Open another terminal and run:

```bash
streamlit run frontend/app.py
```

## 💬 Example Questions

### HR Handbook Questions

- What are the working hours?
- What is the company's leave policy?
- What are the company holidays?
- How do I set up my laptop?
- What should a new employee do during onboarding?

### Leave Balance Questions

- How many casual leaves do I have?
- How many sick leaves do I have?
- Show my complete leave balance.

## 🔐 Security and Limitations

- Leave information currently uses mock employee data.
- Employee identity is demo-level and is not production authentication.
- Basic access checks are implemented for employee leave information.
- Production usage requires secure authentication and stronger authorization.

## 🔮 Future Enhancements

- Integrate a real HR database.
- Implement secure employee authentication.
- Add role-based access control.
- Improve security and audit logging.
- Deploy the application to a cloud platform.

## 👥 Contributors

This project was collaboratively developed by:

1. **Dimple Kumar** – [GitHub](https://github.com/dimplekumardr6-ops)
2. **BB Naik** – [GitHub](https://github.com/bbnaik2003)
3. **Ambika MP** – [GitHub](https://github.com/ambikamp-14)
4. **Jingade Raju** – [GitHub](https://github.com/jingaderaju7)
5. **Lakshmi PH** – [GitHub](https://github.com/Lakshmiph12)
6. **Simran Nadaf** – [GitHub](https://github.com/SimranNadaf2608)
7. **Uday Holikatti** – [GitHub](https://github.com/udayholikatti)
8. **Siva Gopal Sampath Jayavarapu** – [GitHub](https://github.com/jsgsampath)
   We collaborated on the design, development, and implementation of HR Onboarding Buddy.
