# Project Handoff: AI Orchestrator

## 1. What we are building

This project is a lightweight multi-agent orchestration system that combines:
- a router for task classification
- multiple specialized agents for different task types
- a simple memory layer for conversation context
- a lightweight reviewer loop for quality control
- a basic preference-learning layer to adapt to the user over time
- a simple RAG layer for knowledge retrieval
- a logging module for run inspection

The main goal is to build a personal, local-first AI assistant prototype that can show clear agent behavior, memory use, simple self-review, and knowledge retrieval.

## 2. Main objective

The current main objective is to keep improving the orchestrator in small, meaningful steps while keeping the project simple enough to understand and maintain.

### Current sub-goals (COMPLETED)
The project has completed the first functional prototype stage.

Implemented:
- Multi-agent routing
- Persistent memory
- Preference learning
- RAG retrieval
- Reviewer loop
- Logging

The next focus is not adding more isolated features,
but improving architecture extensibility.

### Future goals
- Improve RAG with better retrieval (semantic search instead of keyword matching)
- Make the preference system more intelligent by tracking more nuanced preferences
- Add evaluation metrics and automated testing
- Improve the project for GitHub presentation and English-friendly documentation
- Consider LangGraph integration for more complex workflows

Phase 1.5 - Framework Refactoring (COMPLETED)
Goals:
- Separate orchestration logic from application logic ✅
- Create reusable agent interface ✅
- Prepare the system for domain-specific applications ✅
Tasks:
✅ Extract Orchestrator class
✅ Create BaseAgent interface
✅ Add configuration management
✅ Improve module separation
✅ Add testing framework

Phase 1.6 – Intelligent Request Routing (COMPLETED)
 
**Intent Analysis Layer** ✅
- Added an [IntentAnalyzer](../intent/intent_analyzer.py) module before the Router to analyze user intent
- Distinguishes between coding, academic, casual, and general requests
- Provides confidence scoring and complexity estimation
 
**Conditional RAG** ✅
- Added a `needs_rag` decision function based on intent analysis
- Triggers RAG only when historical context or domain-specific knowledge is required
- Skips RAG for simple queries and casual conversations

## Phase 1.7 - Memory Improvement

- [x] Pass user_id correctly from Orchestrator to SimpleMemory
- [x] Add test for custom user_id
- [x] Fix style preference default structure
- [x] Add test for save_style_preference
- [x] Save final reviewed response instead of first draft
- [x] Add test for final reviewed response memory behavior
- [ ] Improve `retrieve_relevant` scoring with simple keyword overlap
- [ ] Add recency as a small ranking factor
- [ ] Add tests for relevant memory retrieval order
- [ ] Add basic memory logging for save and retrieval actions
- [ ] Document the memory flow in README or HANDOFF

Phase 2 – Advanced Agent Capabilities

**Tool Integration**
- Implement a unified tool-calling framework
- Support external tools such as search APIs and weather APIs
- Adopt a **Tool-First** architecture

**Advanced Decision Layer**
- Introduce a confidence scoring mechanism
- Add goal-driven stopping criteria
- Support goal tracking across multi-turn conversations

**User Interface**
- Implement Streamlit-based web interface
- Add chat interface for user interactions
- Display conversation history and agent information
- Support file upload for knowledge base
- Add settings panel for configuration management
- Implement real-time response streaming

#### Long-Term Improvements

- Improve RAG with better retrieval (semantic search instead of keyword matching)
- Make the preference system more intelligent by tracking more nuanced user preferences
- Add evaluation metrics and automated testing
- Improve the project for GitHub presentation and English-friendly documentation
- Consider LangGraph integration for more complex workflows

## 3. What has already been completed

### Core system
- A working orchestrator loop in main.py with clear ReAct steps
- A router that sends input to different agent types
- Specialized agents for coding, academic, humanize, and general tasks
- A memory layer that stores conversation history in JSON files

### Model and API layer
- OpenRouter integration as the main model provider
- Ollama fallback support for local use
- Basic token budget control through simple routing settings
- Enhanced error logging for API failures

### RAG layer
- Simple keyword-based retrieval implemented in agents/rag.py
- Knowledge file integration (Notebook.md)
- Context merging with conversation history
- RAG status logging for debugging

### Review and reflection
- A reviewer module returns structured JSON with verdict, confidence, critique, and suggestion
- The orchestrator can trigger a retry when the reviewer asks for one
- Reviewer outputs detailed feedback for improvement
- Review process logging for transparency

### User preference learning
- The memory module stores user feedback scores (1-5 scale)
- Preferences saved to separate preferences file
- Used as simple routing tie-breaker in main.py
- Feedback collection optimized to reduce user annoyance (only on complex tasks)

### Logging and observability
- Comprehensive logging module added to main.py and llm_client.py
- Daily log files (orchestrator_YYYYMMDD.log)
- Structured logging for REASONING, RAG, ACTION, OBSERVATION, REFLECT, REVIEWER steps
- API call success/failure logging with error details

### Stability improvements
- Environment loading handled with path-based approach
- UTF-8 output handling for Windows terminal encoding issues
- Fixed RAG context merging bug (knowledge chunks were being overwritten)
- Fixed duplicate JSON parsing bug in llm_client.py

### Framework improvements
- Modular architecture with separated concerns (orchestrator/, retrieval/, review/, intent/)
- BaseAgent interface for all agents
- Centralized configuration management (config/config.py + JSON)
- Comprehensive testing framework (pytest-based with 18 tests)
- Intent analysis layer for optimized routing
- Conditional RAG based on intent analysis

## 4. Current progress

The project is currently in Phase 1.7 - Memory Improvement.
The first memory reliability tasks have been completed and tested.

### Recently completed (feature/intent-analysis branch)
- Intent analysis layer fully integrated and tested
- Conditional RAG based on intent analysis
- Router enhanced with intent-based suggestions
- All Phase 1.5 refactoring tasks completed
- Testing framework with 18 passing tests
- All core functionality working end-to-end
- Fixed `Orchestrator` so custom `user_id` is passed into `SimpleMemory`
- Added integration test for custom memory user IDs
- Added default preference fields for style preferences
- Added test coverage for `save_style_preference`
- Test suite now has 20 passing tests

### Current branch status
- Branch: main
- All Phase 1.6 features merged
- Ready for Phase 2 development

### Still not fully mature
- RAG uses simple keyword matching (could be upgraded to semantic search)
- Preference system is basic (only tracks agent satisfaction)
- Could benefit from more sophisticated error handling
- No web interface yet

## 5. Next steps

### Immediate next step
Continue Phase 1.7 memory improvements before moving to Phase 2 UI work.
Next immediate task:
- Save the final reviewed response instead of the first draft response

### Phase 2 priorities
- Implement Streamlit-based web interface
- Add semantic search for RAG (using embeddings)
- Enhance testing coverage and integration tests
- Implement more sophisticated preference tracking
- Consider LangGraph integration for complex multi-agent workflows

## 6. Important implementation notes

### Keep the architecture simple
The project should stay lightweight and easy to follow. Avoid over-engineering too early.

### Keep prompts simple and clear
Most prompts and comments should be written in simple English. This helps with readability and future job-market presentation.

### Keep the review loop controlled
Feedback collection thresholds: input > 50 words for coding/academic, > 25 words for general tasks.

### Keep the user preference feature modest
The preference system should remain simple. A small tie-breaker is enough for now.

### RAG context merging
Always merge RAG knowledge with conversation history, never overwrite one with the other.

## 7. Common pitfalls to avoid

### Context merging bugs
- **CRITICAL**: When building prompt_with_context, always merge RAG chunks and conversation history. Never overwrite one with the other.
- The correct order is: knowledge + history + current input, not history + knowledge + current input.

### JSON parsing bugs
- Do not call response.json() multiple times. Store result in a variable first.
- Do not assume reviewer output is always a plain string. It may be a dict or structured JSON-like object.
- Always extract text content first when needed.

### Environment variable loading
- Load environment variables at the very top of files, before any API calls.
- Use path-based dotenv loading: `load_dotenv(dotenv_path=Path(__file__).resolve().parent / ".env")`

### Feedback collection UX
- Do not ask feedback too often. It makes the UI feel noisy.
- Current thresholds: input > 50 words (coding/academic), > 25 words (general), response > 300 words (coding/academic), > 200 words (general).
- Keep feedback simple: single 1-5 rating is enough.

### RAG implementation
- Do not overcomplicate the first version of RAG. Start with simple keyword matching.
- Ensure knowledge file exists before calling search_knowledge.
- Add logging to verify RAG is actually finding relevant chunks.

### API error handling
- OpenRouter free models may return "User Safety: safe" responses. This is a safety filter, not an error.
- Add detailed error logging to distinguish between network errors, API errors, and safety filters.
- Fallback to Ollama is already implemented, ensure it works.

### Git workflow
- Make small, focused commits with clear English messages.
- Test thoroughly before merging branches.
- Keep feature branches focused on single features.

## 8. Recommended working style for the next session

When continuing from a new conversation:
1. Read this file first.
2. Check the current branch (git branch).
3. Inspect main files: main.py, llm_client.py, memory/memory.py, agents/reviewer.py, agents/rag.py.
4. Check the latest log file to understand recent runs.
5. Continue from the next planned improvement.
6. Keep changes small and test them before committing.

## 9. Quick start for the next session

Run the project with:
- python main.py

Main files to inspect first:
- main.py (orchestrator loop)
- orchestrator/orchestrator.py (main orchestration logic)
- intent/intent_analyzer.py (intent analysis)
- retrieval/rag.py (knowledge retrieval)
- retrieval/context_builder.py (context construction)
- review/reviewer.py (quality control)
- memory/memory.py (conversation and preference storage)
- config/config.py (configuration management)
- router/router.py (agent routing with intent support)
- llm_client.py (API integration)

Check logs:
- orchestrator_YYYYMMDD.log (daily run logs)

Run tests:
- pytest tests/ -v

## 10. Current working mindset

This project is a good example of a personal learning project that gradually becomes more professional:
- simple at first
- clear in structure
- meaningful in behavior
- ready for future growth

Focus on incremental improvements and avoid scope creep. Each feature should be tested and documented before moving to the next.