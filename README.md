# AI Orchestrator - A Lightweight Multi-Agent Framework

This is a lightweight, local-first `AI Orchestrator` prototype that demonstrates a clean architecture for **model routing (Router)**, **conversational memory (Memory)**, **expert task delegation (Agents)**, **knowledge retrieval (RAG)**, and **quality control (Reviewer)**.

## Core Architecture
*   **Router**: A keyword-based dispatcher that intelligently routes user queries to the most relevant expert agent (e.g., Coding, Academic, Humanization, General).
*   **Expert Agents**: Specialized roles that use different system prompts to guide LLMs to perform distinct tasks.
*   **Memory Module**: A JSON-based persistent storage for conversation history and user preferences, enabling context retention and personalized routing.
*   **RAG Layer**: Simple keyword-based knowledge retrieval from local files (e.g., Notebook.md) to enhance responses with domain knowledge.
*   **Reviewer**: Structured quality control that can trigger response regeneration with specific feedback.
*   **Logging**: Comprehensive run logging for debugging and observability.

## Workflow

                User
                  │
                  ▼
          Intent Analyzer
                  │
        ┌─────────┴─────────┐
        ▼                   ▼
 Need Tool?             Need Memory?
        │                   │
      Yes                  Yes
        ▼                   ▼
 Tool Executor         RAG Retriever
        │                   │
        └─────────┬─────────┘
                  ▼
              Planner
                  ▼
                 LLM
                  ▼
             Goal Checker
                  ▼
            finish → stop

## Requirements
*   Python 3.10+
*   OpenRouter API key (primary model provider)
*   [Ollama](https://ollama.com/) running locally with a model installed (e.g., `qwen2.5:0.5b`) as fallback

## Configuration
Create a `.env` file in the project root and add your OpenRouter API key:
`OPENROUTER_API_KEY=your_api_key_here`

Optional: Configure Ollama base URL (default is `http://localhost:11434`):
`OLLAMA_BASE_URL=http://localhost:11434`

## Quick Start
1.  Clone this repository.
2.  Install dependencies: `pip install requests python-dotenv`.
3.  Create a `.env` file with your OpenRouter API key.
4.  (Optional) Start local Ollama service: `ollama serve`.
5.  Run the orchestrator: `python main.py`.
6.  (Optional) Add a [Notebook.md]
file in the project root for RAG knowledge retrieval.

## Project Highlights & Reflections
This project demonstrates a clean separation of concerns between orchestration (main.py), specialized agents (agents/), model calling (llm_client.py), memory management (memory/), and knowledge retrieval (agents/rag.py). It showcases intelligent routing, context retrieval, RAG integration, and a lightweight review loop for multi-agent collaboration.

**Design Principles**: The architecture emphasizes system isolation (each agent operates independently), environmental consistency (API credentials managed through .env), and incremental improvement (small, testable changes). The project includes comprehensive logging for debugging and user preference learning for personalized experience.

**ReAct Loop**: The orchestrator follows a clear Reasoning-Action-Observation-Reflection cycle with explicit logging at each step.

## Current Status (Phase 3 - RAG & Quality Control)
The orchestrator successfully:
- Routes queries to specialized agents (Coding, Academic, Humanize, General)
- Retrieves relevant knowledge from local files via RAG
- Maintains conversation context and user preferences
- Performs quality checks with structured reviewer feedback
- Logs all operations for debugging and analysis
- Uses OpenRouter as primary model with Ollama fallback

## Future Roadmap
*   Implement semantic search for RAG (embeddings-based retrieval)
*   Add automated testing and evaluation metrics
*   Enhance preference learning with more nuanced tracking
*   Consider LangGraph integration for complex multi-agent workflows
*   Support for additional model providers