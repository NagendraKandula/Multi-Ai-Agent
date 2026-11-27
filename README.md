# 🧠 Gibber Link: Your AI Co-Founders, Ready to Work

**Built for the Agentic AI Hackathon 2026**

![Status](https://img.shields.io/badge/Status-Live-success) ![Frontend](https://img.shields.io/badge/Frontend-React-61DAFB) ![Backend](https://img.shields.io/badge/Backend-FastAPI-009688) ![AI Framework](https://img.shields.io/badge/AI-LangChain-1C3C3C) ![Orchestration](https://img.shields.io/badge/Orchestration-LangGraph-8B5CF6) ![Language](https://img.shields.io/badge/Language-Python-3776AB)

## 🚀 The Problem

In the early stages of a startup, a solo founder is expected to make critical executive-level decisions across technology, marketing, finance, operations, and legal matters. However, founders often lack access to a diverse executive team that can challenge assumptions and provide strategic direction.

Founders need more than generic advice. They need structured decision-making, diverse perspectives, and actionable execution plans.

## 💡 The Solution

**Gibber Link** is an AI-powered virtual boardroom that gives solo founders access to a team of specialized AI executive roles.

The platform simulates a collaborative boardroom where specialized roles such as CTO, CFO, CMO, COO, CPO, CSO, and Legal analyze startup challenges, debate strategic decisions, and help founders transform ideas into actionable plans.

The system combines LLM-powered reasoning with graph-based workflow orchestration to manage multi-step discussions and task execution.

## ✨ Key Features

### 1. 🎭 Dynamic Boardroom Debates

Specialized executive roles analyze startup constraints such as budget, timeline, business model, and risk appetite. Each role contributes its own perspective and challenges assumptions made by other executives.

### 2. 🧠 Supervisor-Based Orchestration

A Supervisor coordinates the boardroom discussion. It evaluates the conversation context and determines which executive should contribute next.

LangGraph manages the workflow state, node execution, and conditional routing between the Supervisor and executive roles.

### 3. 📊 Structured Decision Summaries

The system transforms boardroom discussions into structured executive reports containing:

- Startup viability assessment
- Key strengths and opportunities
- Potential risks and concerns
- Strategic recommendations
- Actionable execution plans

### 4. ⚡ AI-Powered Task Execution

Founders can assign specific tasks to specialized executive roles and receive structured deliverables such as:

- Technical architecture recommendations
- Go-to-market strategies
- Financial planning and runway analysis
- Product strategy and operational plans

## 🏗️ System Architecture & Tech Stack

The application follows a separated frontend and backend architecture.

### Backend — Python & FastAPI

- **Language:** Python
- **API Framework:** FastAPI for asynchronous REST API development.
- **LLM Integration:** LangChain for LLM interactions, prompt management, and model integration.
- **Workflow Orchestration:** LangGraph for stateful graph workflows, Supervisor routing, and multi-step execution.
- **AI Model:** Google Gemini for LLM-powered reasoning and content generation.
- **API Validation:** Pydantic for request and response validation.
- **Server:** Uvicorn for running the FastAPI application.

### Frontend — React & TypeScript

- **Framework:** React.js
- **Language:** TypeScript
- **Styling:** Modular CSS (`.module.css`)
- **Document Export:** `html2canvas` and `jspdf` for exporting executive reports and AI-generated deliverables into PDF documents.

## 🔄 High-Level Workflow

1. Founder submits startup information through the frontend.
2. FastAPI receives and validates the request.
3. LangChain communicates with Google Gemini for LLM-powered reasoning.
4. LangGraph manages the boardroom workflow using shared state, nodes, and conditional routing.
5. The Supervisor selects the next executive role.
6. Executive roles contribute their analysis to the discussion.
7. The system generates structured summaries and task deliverables.
8. FastAPI returns the results to the React frontend.

## 🛠️ Local Setup & Installation

### Prerequisites

- Python 3.10+
- Node.js
- npm
- Google Gemini API key

### 1. Clone the repository

```bash
git clone https://github.com/NagendraKandula/Multi-Ai-Agent.git
cd Multi-Ai-Agent
```

### 2. Setup the Backend

```bash
cd fastapi-backend/backend
```

Create and activate a virtual environment:

```bash
python -m venv venv
```

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file in the backend directory:

```env
GOOGLE_API_KEY=your_google_api_key
GEMINI_MODEL=gemini-2.5-flash
```

Start the FastAPI server:

```bash
uvicorn app.main:app --reload
```

Backend runs at:

`http://localhost:8000`

API documentation:

`http://localhost:8000/docs`

### 3. Setup the Frontend

Open another terminal:

```bash
cd frontend
npm install
```

Configure the frontend API URL using the environment variable expected by your React application.

Start the frontend:

```bash
npm start
```

## 🔐 Environment Configuration

For security, API keys and other sensitive credentials must remain in local `.env` files and must never be committed to GitHub.

A `.env.example` file can be provided with placeholder values to document the required environment variables.

## 🤝 The Team

This project was developed collaboratively for the Agentic AI Hackathon 2026.

- **Nagendra Kandula & Hemanth Kumar** — Backend Architecture and AI Workflow Development
- **Meghana** — Frontend Engineering and UI/UX

---

**Gibber Link — Bringing an AI-powered executive team to every founder.**