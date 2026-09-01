# AI Orchestrator - A Lightweight Multi-Agent Framework

This is a lightweight, local-first `AI Orchestrator` prototype that demonstrates a clean architecture for **model routing (Router)**, **conversational memory (Memory)**, **expert task delegation (Agents)**, **knowledge retrieval (RAG)**, and **quality control (Reviewer)**.

## Core Architecture
*   **Intent Analyzer**: Analyzes user intent to optimize agent selection and conditional RAG triggering
*   **Router**: A keyword-based dispatcher that intelligently routes user queries to the most relevant expert agent (e.g., Coding, Academic, Humanization, General), with intent-based suggestions
*   **Expert Agents**: Specialized roles that use different system prompts to guide LLMs to perform distinct tasks.
*   **Memory Module**: A JSON-based persistent memory layer for user-specific conversation history, agent preferences, style preferences, and relevant history retrieval.
*   **RAG Layer**: Conditional knowledge retrieval based on intent analysis, retrieving from local files (e.g., Notebook.md) to enhance responses with domain knowledge.
*   **Reviewer**: Structured quality control that can trigger response regeneration with specific feedback.
*   **Configuration Management**: Centralized JSON-based configuration with environment variable support.
*   **Testing Framework**: Comprehensive pytest-based unit and integration tests.
*   **Logging**: Comprehensive run logging for debugging and observability.

## Workflow

The orchestrator processes each user request through a single-turn pipeline:

```mermaid
flowchart TD
    A[User Input] --> B[Intent Analyzer]

    B --> C{Needs RAG?}
    C -->|Yes| D[Retrieve Knowledge from Notebook.md]
    C -->|No| E[Skip Knowledge Retrieval]

    D --> F[Router]
    E --> F[Router]

    F --> G[Apply Preference Override]
    G --> H[Retrieve Relevant Memory]
    H --> I[Build Context]

    I --> J[Call Selected Agent]
    J --> K[Generate Draft Response]

    K --> L{Needs Review?}
    L -->|Yes| M[Reviewer Checks Response]
    M --> N{Retry Needed?}
    N -->|Yes| O[Regenerate with Reviewer Feedback]
    N -->|No| P[Keep Draft Response]
    O --> Q[Final Response]
    P --> Q[Final Response]

    L -->|No| Q[Final Response]

    Q --> R[Print Response to User]
    R --> S[Save Final Response to Memory]

    M --> T[Optional User Feedback]
    T --> U[Update Preference Memory]
```

The key design idea is that memory is used twice:
- Before generation: relevant past conversations are retrieved and added to the prompt.
- After generation: the final response is saved, including any reviewer-improved version.

## Requirements
*   Python 3.10+
*   OpenRouter API key (primary model provider)
*   [Ollama](https://ollama.com/) running locally with a model installed (e.g., `qwen2.5:0.5b`) as fallback

## Configuration
Create a `.env` file in the project root and add your OpenRouter API key:
`OPENROUTER_API_KEY=your_api_key_here`

Optional: Configure Ollama base URL (default is `http://localhost:11434`):
`OLLAMA_BASE_URL=http://localhost:11434`

Configuration can also be managed through [config/default_config.json](config/default_config.json) for settings like RAG parameters, reviewer thresholds, and agent preferences.

## Quick Start
1.  Clone this repository.
2.  Install dependencies: `pip install -r requirements.txt`.
3.  Create a `.env` file with your OpenRouter API key.
4.  (Optional) Start local Ollama service: `ollama serve`.
5.  Run the orchestrator: `python main.py`.
6.  (Optional) Add a [Notebook.md] file in the project root for RAG knowledge retrieval.

## Project Highlights & Reflections
This project demonstrates a clean separation of concerns between orchestration (`orchestrator/`), specialized agents (`agents/`), model calling (`llm_client.py`), memory management (`memory/`), knowledge retrieval (`retrieval/`), intent analysis (`intent/`), and response review (`review/`). It showcases intelligent routing, context retrieval, RAG integration, and a lightweight review loop for multi-agent collaboration.

**Design Principles**: The architecture emphasizes system isolation (each agent operates independently), environmental consistency (API credentials managed through .env), and incremental improvement (small, testable changes). The project includes comprehensive logging for debugging and user preference learning for personalized experience.

**ReAct Loop**: The orchestrator follows a clear Reasoning-Action-Observation-Reflection cycle with explicit logging at each step.

## Memory Layer

The memory layer is intentionally simple and local-first. It stores conversation history and user preferences in JSON files, making the behavior easy to inspect while learning how memory affects orchestration.

Current memory capabilities:
- User-specific memory files through `user_id`
- Conversation history storage
- Agent preference tracking based on user feedback
- Style preference tracking
- Relevant history retrieval with weighted keyword scoring
- A small recency bonus so newer matching conversations can rank slightly higher
- Simple logging for memory save and retrieval actions

Memory is used in two important places:
- Before generation: relevant past conversations are retrieved and added to the prompt.
- After generation: the final response is saved, including any reviewer-improved version.

## Current Status (Phase 1.7 - Memory Improvement Completed)

The project has completed Phase 1.7, focused on making the memory layer more reliable, inspectable, and useful for orchestration.

Completed:
- Intent analysis for optimized agent selection
- Conditional RAG based on request complexity and knowledge needs
- Modular orchestration with separated router, retrieval, review, memory, and config modules
- JSON-based persistent conversation memory
- User-specific memory files through `user_id`
- Agent preference tracking
- Style preference tracking with backward-compatible preference loading
- Relevant history retrieval with weighted keyword scoring
- Small recency bonus for newer matching conversations
- Reviewer loop with retry support
- Final reviewed responses are saved to memory
- Pytest-based unit and integration tests

The project is ready for the next phase.

## Future Roadmap (Phase 2)
*   **User Interface**: Implement Streamlit-based web interface for better user experience
*   **Semantic Search**: Implement embeddings-based retrieval for improved RAG accuracy
*   **Enhanced Testing**: Add more comprehensive integration tests and coverage metrics
*   **Advanced Memory**: Explore long-term memory summarization, semantic memory retrieval, and richer preference learning
*   **Multi-step Planning**: Consider LangGraph integration for complex multi-agent workflows
*   **Additional Models**: Support for additional model providers and fine-tuning options