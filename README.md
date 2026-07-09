# 🚀 AI Startup Validation Agent

A LangGraph-based Multi-Agent AI system that analyzes startup ideas using market research, competitor analysis, and LLM reasoning to generate a professional startup validation report.

---

## ✨ Features

- 🔍 Market Research Agent (Tavily Search)
- 🏢 Competitor Analysis Agent
- ✅ Startup Validation Agent
- 🎯 Target Audience Agent
- 📄 Final Startup Report Generator
- 💾 PostgreSQL Checkpointing
- 🤖 Groq Llama 3.3 70B Integration

---

## 🛠 Tech Stack

- Python
- LangGraph
- LangChain
- Groq API
- Tavily Search API
- PostgreSQL
- Psycopg
- Python Dotenv

---

## 🏗 Workflow

```text
User Startup Idea
        │
        ▼
Market Research Agent
        │
        ▼
Competitor Analysis Agent
        │
        ▼
Startup Validation Agent
        │
        ▼
Target Audience Agent
        │
        ▼
Final Report Agent
        │
        ▼
Professional Startup Validation Report
```

---

## 📂 Project Structure

```text
.
├── main.py
├── requirements.txt
├── .gitignore
├── README.md
├── tools
│   └── tavily_tool.py
```

---

## ⚙️ Installation

```bash
git clone https://github.com/YOUR_USERNAME/AI-STARTUP-VALIDATOR.git

cd AI-STARTUP-VALIDATOR

pip install -r requirements.txt
```

---

## 🔑 Environment Variables

Create a `.env` file.

```env
GROQ_API_KEY=YOUR_GROQ_API_KEY

TAVILY_API_KEY=YOUR_TAVILY_API_KEY

DATABASE_URL=YOUR_POSTGRES_DATABASE_URL
```

---

## ▶️ Run

```bash
python main.py
```

---

## 📌 Example

**Input**

```
AI Marketing Agency
```

**Output**

- Executive Summary
- Market Overview
- Competitor Analysis
- Problem Validation
- Target Audience
- Final Recommendation
- Startup Score

---

## 👨‍💻 Author

**Ayush Khatri**

Built with LangGraph, Tavily, Groq, and PostgreSQL.
