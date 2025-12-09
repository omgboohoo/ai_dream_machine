# Product Requirements Document: AI Dream Machine

## Document Information

- **Version**: 0.1.0
- **Last Updated**: 2024
- **Status**: Active Development

## Executive Summary

AI Dream Machine is an innovative web application that combines continuous AI-driven creative generation (Dream Chain) with intelligent Retrieval Augmented Generation (RAG) chat capabilities. The system uses vector embeddings to create a persistent memory layer that enhances both creative generation and conversational AI interactions.

## Product Overview

### Vision Statement
Create an AI system that continuously generates creative content while building a semantic knowledge base, enabling increasingly sophisticated and context-aware interactions over time.

### Target Users
- AI researchers and experimenters
- Creative writers and content creators
- Developers exploring RAG and vector databases
- Users interested in AI behavior and emergent patterns

### Core Value Propositions
1. **Continuous Creative Generation**: Watch AI generate creative content in real-time
2. **Persistent Memory**: All interactions are stored and retrievable via semantic search
3. **Context-Aware Chat**: Chat responses are enhanced with relevant context from stored memories
4. **Auto-Evolution**: System can automatically refine its behavior based on generated content

## Features & Requirements

### 1. Dream Chain System

#### 1.1 Continuous Generation
**Priority**: P0 (Critical)

**Description**: System continuously generates creative text content based on a customizable system prompt.

**Requirements**:
- Generate text continuously until stopped
- Stream output word-by-word in real-time
- Use configurable system prompt
- Support multiple Ollama models
- Store each generated dream segment in vector database

**Acceptance Criteria**:
- [ ] Dreams generate continuously without manual intervention
- [ ] Output streams in real-time (< 100ms latency per word)
- [ ] System prompt can be customized before starting
- [ ] Each dream segment is stored as a vector embedding
- [ ] User can stop generation at any time

**Technical Specifications**:
- Uses Ollama streaming API
- Emits WebSocket events: `dream_new`, `dream_chunk`, `dream_message_complete`
- Vector storage via Qdrant with `nomic-embed-text` embeddings

#### 1.2 Real-Time Display
**Priority**: P0 (Critical)

**Description**: Display dream generation in real-time with smooth scrolling.

**Requirements**:
- Show each dream as a separate message bubble
- Auto-scroll to latest content
- Allow manual scroll control (pause auto-scroll on user interaction)
- Display streaming text word-by-word

**Acceptance Criteria**:
- [ ] Dreams appear immediately as they're generated
- [ ] Auto-scroll works smoothly
- [ ] User can manually scroll without interference
- [ ] Text wraps properly in message bubbles

#### 1.3 Dream Storage
**Priority**: P0 (Critical)

**Description**: Store all generated dreams in vector database for future retrieval.

**Requirements**:
- Generate embeddings for each dream segment
- Store in Qdrant with metadata (type: "dream")
- Maintain persistent storage across sessions
- Support vector similarity search

**Acceptance Criteria**:
- [ ] All dreams are stored with embeddings
- [ ] Dreams persist after application restart
- [ ] Dreams are searchable via vector similarity
- [ ] Metadata correctly identifies dream type

### 2. Enhanced RAG Chat System

#### 2.1 Context Retrieval
**Priority**: P0 (Critical)

**Description**: Retrieve relevant context from vector database before generating chat responses.

**Requirements**:
- Generate embedding for user message
- Search vector database for top 5 similar vectors
- Include retrieved context in system prompt
- Display which vectors were used

**Acceptance Criteria**:
- [ ] User messages trigger vector search
- [ ] Top 5 most similar vectors are retrieved
- [ ] Context is included in LLM system prompt
- [ ] Vector hits are displayed to user

**Technical Specifications**:
- Cosine similarity search
- Limit: 5 results
- Include context in system message: "Use the following context..."

#### 2.2 Streaming Chat Responses
**Priority**: P0 (Critical)

**Description**: Stream AI chat responses word-by-word in real-time.

**Requirements**:
- Stream responses as they're generated
- Display in chat message bubbles
- Support markdown rendering
- Show vector hits after response completes

**Acceptance Criteria**:
- [ ] Responses stream smoothly
- [ ] Markdown is rendered correctly
- [ ] Vector hits appear after response
- [ ] User and AI messages are visually distinct

#### 2.3 Chat Memory Storage
**Priority**: P0 (Critical)

**Description**: Store user messages and AI responses in vector database.

**Requirements**:
- Store user messages with type: "user"
- Store AI responses with type: "ai"
- Generate embeddings for both
- Make searchable via vector similarity

**Acceptance Criteria**:
- [ ] User messages are stored with correct type
- [ ] AI responses are stored with correct type
- [ ] Both are searchable in future queries
- [ ] Metadata correctly identifies message type

### 3. Auto-Evolution System

#### 3.1 Prompt Evolution
**Priority**: P1 (High)

**Description**: Automatically evolve system prompt based on generated dream content.

**Requirements**:
- Summarize entire dream chain every 60 seconds
- Replace system prompt with summary
- Clear dream chain
- Restart dreaming with new prompt
- Wait for current dream to complete before evolving

**Acceptance Criteria**:
- [ ] Evolution occurs every 60 seconds when enabled
- [ ] Dream chain is summarized correctly
- [ ] System prompt is updated
- [ ] Dream chain is cleared
- [ ] Dreaming restarts automatically
- [ ] Evolution waits for streaming to complete

**Technical Specifications**:
- Uses `/summarize` endpoint
- Timer: 60 seconds
- Checks `isDreamMessageStreaming` flag before evolution

#### 3.2 Evolution Controls
**Priority**: P1 (High)

**Description**: User controls for enabling/disabling auto-evolution.

**Requirements**:
- Toggle switch to enable/disable evolution
- Display countdown timer
- Show "waiting" state when evolution is pending

**Acceptance Criteria**:
- [ ] Toggle switch works correctly
- [ ] Timer displays countdown
- [ ] "Waiting" state shows when appropriate
- [ ] Evolution can be disabled mid-cycle

### 4. Vector Intelligence System

#### 4.1 Vector Database
**Priority**: P0 (Critical)

**Description**: Persistent vector storage using Qdrant.

**Requirements**:
- Local Qdrant instance with SQLite backend
- Collection: `dream_collection`
- Vector dimensions: 768 (nomic-embed-text)
- Distance metric: Cosine similarity
- Persistent storage across sessions

**Acceptance Criteria**:
- [ ] Database persists in `./dream_db/`
- [ ] Collection is created automatically if missing
- [ ] Vectors are stored correctly
- [ ] Database survives application restarts

#### 4.2 Vector Count Display
**Priority**: P1 (High)

**Description**: Display total number of vectors in database.

**Requirements**:
- Show real-time count of stored vectors
- Update every 2 seconds
- Display prominently in UI

**Acceptance Criteria**:
- [ ] Count updates automatically
- [ ] Updates every 2 seconds
- [ ] Count is accurate
- [ ] Displayed in header

**Technical Specifications**:
- Background task updates count every 2 seconds
- Emits `vector_count_update` WebSocket event

#### 4.3 Vector Search Visualization
**Priority**: P1 (High)

**Description**: Show which vectors were used to inform chat responses.

**Requirements**:
- Display vector hits after AI response
- Show vector type (dream/user/ai)
- Show similarity score
- Show truncated text preview

**Acceptance Criteria**:
- [ ] Vector hits are displayed
- [ ] Type badges are color-coded
- [ ] Scores are shown
- [ ] Text previews are readable

### 5. Model Management

#### 5.1 Model Discovery
**Priority**: P0 (Critical)

**Description**: Automatically discover available Ollama models.

**Requirements**:
- Query Ollama API for available models
- Cache model list
- Refresh on demand
- Support remote Ollama instances

**Acceptance Criteria**:
- [ ] Models are discovered automatically
- [ ] List is cached for performance
- [ ] Can refresh manually if needed
- [ ] Works with remote Ollama via `OLLAMA_HOST`

**Technical Specifications**:
- Try HTTP `/api/tags` endpoint first
- Fallback to Python `ollama.list()` client
- Default fallback model if none found

#### 5.2 Model Selection
**Priority**: P0 (Critical)

**Description**: Independent model selection for Dream Chain and Chat.

**Requirements**:
- Separate dropdowns for dream and chat models
- Persist selections in localStorage
- Support all discovered models
- Default model fallback

**Acceptance Criteria**:
- [ ] Two independent model selectors
- [ ] Selections persist across page reloads
- [ ] All models are available
- [ ] Default model works if none selected

### 6. User Interface

#### 6.1 Layout
**Priority**: P0 (Critical)

**Description**: Two-panel layout with Dream Chain and Chat.

**Requirements**:
- Left panel: Dream Chain
- Right panel: Chat
- Header with controls
- Responsive design
- Bootstrap styling

**Acceptance Criteria**:
- [ ] Two-column layout on desktop
- [ ] Responsive on mobile
- [ ] Header contains system prompt and controls
- [ ] Panels are scrollable independently

#### 6.2 Real-Time Updates
**Priority**: P0 (Critical)

**Description**: All updates happen in real-time via WebSocket.

**Requirements**:
- WebSocket connection for all real-time features
- Graceful reconnection handling
- Low latency updates

**Acceptance Criteria**:
- [ ] WebSocket connects on page load
- [ ] Updates appear immediately
- [ ] Connection errors are handled gracefully

## Technical Architecture

### System Components

1. **Frontend (index.html)**
   - Bootstrap UI framework
   - Socket.IO client
   - Marked.js for markdown rendering
   - Real-time event handling

2. **Backend (app.py)**
   - Flask web framework
   - Flask-SocketIO for WebSocket support
   - REST API endpoints
   - Background tasks for continuous operations

3. **AI Services**
   - Ollama LLM service
   - Streaming chat API
   - Embedding generation

4. **Vector Database**
   - Qdrant local instance
   - SQLite persistence
   - Vector similarity search

### Data Flow

```
User Input → Flask App → Ollama (LLM)
                      ↓
                   Embedding
                      ↓
                   Qdrant (Store)
                      ↓
                   Vector Search
                      ↓
                   Context Retrieval
                      ↓
                   Enhanced Response
```

### API Design

#### REST Endpoints
- `GET /` - Serve main interface
- `GET /models` - List available models
- `POST /start_dream` - Start dream generation
- `POST /stop_dream` - Stop dream generation
- `POST /summarize` - Summarize text

#### WebSocket Events
- Client → Server: `user_message`
- Server → Client: `dream_new`, `dream_chunk`, `dream_message_complete`, `ai_response_chunk`, `ai_response_complete`, `vector_hits`, `vector_count_update`

## Quality Metrics

### Performance Requirements
- Dream chunk latency: < 100ms
- Vector search: < 200ms
- Chat response start: < 500ms
- Page load: < 2s

### Reliability Requirements
- Uptime: 99% (development)
- Vector storage persistence: 100%
- Graceful error handling for all external services

### Scalability Considerations
- Vector database can scale to millions of vectors
- Supports multiple concurrent users
- Background tasks don't block main thread

## Security Considerations

### Current State
- No authentication required
- Local vector database (not exposed)
- CORS enabled for SocketIO

### Future Enhancements
- User authentication
- API key management
- Rate limiting
- Input sanitization

## Future Enhancements

### Phase 2 Features
1. **Multi-User Support**
   - User accounts and sessions
   - Per-user vector collections
   - Shared/public dream chains

2. **Advanced Evolution**
   - Configurable evolution intervals
   - Multiple evolution strategies
   - Evolution history tracking

3. **Enhanced Search**
   - Full-text search combined with vector search
   - Filter by type, date, score
   - Search within dream chains

4. **Export/Import**
   - Export dream chains as text/markdown
   - Import external content
   - Backup/restore vector database

5. **Analytics Dashboard**
   - Dream generation statistics
   - Vector database insights
   - Model performance metrics

### Phase 3 Features
1. **Multi-Model Ensembles**
   - Combine multiple models for generation
   - Model comparison tools
   - A/B testing framework

2. **Advanced RAG**
   - Hierarchical context retrieval
   - Context re-ranking
   - Multi-hop reasoning

3. **Dream Visualization**
   - Graph visualization of dream connections
   - Timeline view
   - Semantic clustering

## Success Criteria

### MVP (Current)
- ✅ Continuous dream generation works
- ✅ RAG chat retrieves relevant context
- ✅ Vector storage persists correctly
- ✅ Real-time updates function smoothly

### Phase 1 Complete
- [ ] Auto-evolution works reliably
- [ ] Model discovery handles edge cases
- [ ] Error handling is comprehensive
- [ ] Performance meets requirements

### Phase 2 Complete
- [ ] Multi-user support implemented
- [ ] Advanced search features working
- [ ] Export/import functionality complete
- [ ] Analytics dashboard operational

## Dependencies

### External Services
- Ollama (required)
- nomic-embed-text model (required)

### Python Packages
- flask
- flask-socketio
- ollama
- qdrant-client

### Frontend Libraries
- Bootstrap 5.3.3
- Socket.IO 4.0.1
- Marked.js

## Deployment

### Development
- Run locally with `./run.sh`
- Debug mode enabled
- Hot reload disabled (SocketIO compatibility)

### Production Considerations
- Use Gunicorn with eventlet worker
- Set `debug=False`
- Configure proper CORS origins
- Set up monitoring and logging
- Database backup strategy

## Open Questions

1. Should evolution be configurable per user?
2. What's the optimal vector search limit?
3. Should we support multiple vector collections?
4. How to handle very large dream chains?
5. Should we add model fine-tuning capabilities?

## Appendix

### Glossary
- **Dream Chain**: Sequence of continuously generated creative content
- **RAG**: Retrieval Augmented Generation
- **Vector Embedding**: Numerical representation of text in high-dimensional space
- **Evolution**: Process of refining system prompt based on generated content

### Related Documents
- README.md - User documentation
- requirements.txt - Python dependencies

