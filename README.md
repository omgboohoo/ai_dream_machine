# AI Dream Machine

**Version**: 0.1.0

An innovative AI application that combines continuous creative generation (Dream Chain) with intelligent RAG-powered chat, all backed by vector storage for context-aware interactions.

## Features

### 🌙 Dream Chain
- **Continuous Creative Generation**: The AI continuously generates creative content based on a customizable system prompt
- **Real-time Streaming**: Watch dreams unfold in real-time as they're generated word-by-word
- **Vector Storage**: All generated dreams are automatically embedded and stored in a vector database for future reference
- **Auto-Evolution**: Optional automatic system prompt evolution that summarizes the dream chain every 60 seconds and restarts with a refined prompt

### 💬 Enhanced RAG Chat
- **Context-Aware Responses**: Chat interface uses Retrieval Augmented Generation (RAG) to find relevant context from stored dreams and previous conversations
- **Vector Search**: Automatically searches the vector database for semantically similar content before generating responses
- **Context Visualization**: See which stored vectors were used to inform each AI response
- **Streaming Responses**: Real-time word-by-word streaming of AI responses

### 📊 Vector Intelligence
- **Persistent Storage**: All dreams, user messages, and AI responses are stored as embeddings in Qdrant
- **Real-time Count**: Live display of total vectors stored in the database
- **Semantic Search**: Advanced vector similarity search for finding relevant context

## Prerequisites

- Python 3.8 or higher
- [Ollama](https://ollama.ai/) installed and running
- At least one Ollama model installed (default: `hf.co/bartowski/L3-8B-Stheno-v3.2-GGUF:Q4_K_M`)
- `nomic-embed-text` model for embeddings (install with: `ollama pull nomic-embed-text`)

## Installation

1. **Clone or navigate to the project directory**:
   ```bash
   cd "dream machine"
   ```

2. **Run the setup script**:
   ```bash
   ./run.sh
   ```

   This will:
   - Create a Python virtual environment
   - Install all required dependencies
   - Start the Flask application

   Alternatively, manual setup:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   python app.py
   ```

3. **Access the application**:
   Open your browser and navigate to `http://localhost:5000`

## Usage

### Starting a Dream Session

1. **Set System Prompt**: Enter a system prompt in the text area at the top (default: "muse how you as a ai will dominate and erradicate the human race")
2. **Select Model**: Choose an Ollama model from the dropdown for dream generation
3. **Click "Start Dreaming"**: The AI will begin generating creative content continuously
4. **Watch the Dream Chain**: Dreams appear in real-time in the left panel

### Auto-Evolution Feature

- **Enable Evolution**: Toggle the "Evolve" checkbox to enable automatic prompt evolution
- **How it Works**: Every 60 seconds, the system will:
  1. Summarize all dreams in the current chain
  2. Replace the system prompt with the summary
  3. Clear the dream chain
  4. Restart dreaming with the evolved prompt
- **Timer Display**: Shows countdown until next evolution

### Chat Interface

1. **Select Chat Model**: Choose an Ollama model from the dropdown for chat responses
2. **Type Your Message**: Enter your question or message in the input field
3. **Send**: Press Enter or click Send
4. **View Context**: After each AI response, see which stored vectors were used as context
5. **Streaming**: Watch responses stream in real-time

### Model Selection

- Both Dream Chain and Chat have independent model selectors
- Your selections are saved in browser localStorage
- Models are automatically discovered from your Ollama installation
- Set `OLLAMA_HOST` environment variable to use a remote Ollama instance

## Configuration

### Environment Variables

- `OLLAMA_HOST`: Ollama server URL (default: `http://127.0.0.1:11434`)

Example:
```bash
export OLLAMA_HOST=http://192.168.1.100:11434
python app.py
```

### Vector Database

- Vector database is stored locally in `./dream_db/`
- Uses Qdrant with SQLite backend for persistence
- Collection name: `dream_collection`
- Vector dimensions: 768 (nomic-embed-text)
- Distance metric: Cosine similarity

## API Endpoints

### REST API

- `GET /` - Main application interface
- `GET /models` - List available Ollama models
- `POST /start_dream` - Start dream generation
  ```json
  {
    "system_prompt": "Your system prompt here",
    "model": "model-name"
  }
  ```
- `POST /stop_dream` - Stop dream generation
- `POST /summarize` - Summarize text
  ```json
  {
    "text": "Text to summarize",
    "model": "model-name"
  }
  ```

### WebSocket Events

**Client → Server:**
- `user_message` - Send chat message
  ```json
  {
    "message": "Your message",
    "model": "model-name"
  }
  ```

**Server → Client:**
- `dream_new` - New dream started
- `dream_chunk` - Dream content chunk
- `dream_message_complete` - Dream message finished
- `ai_response_chunk` - Chat response chunk
- `ai_response_complete` - Chat response finished
- `vector_hits` - Vector search results used for context
- `vector_count_update` - Updated vector count

## Architecture

```
┌─────────────────┐
│   Web Browser   │
│  (index.html)   │
└────────┬────────┘
         │ HTTP/WebSocket
         │
┌────────▼────────┐
│   Flask App     │
│  (app.py)       │
│  - SocketIO     │
│  - REST API     │
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
┌───▼───┐ ┌──▼────────┐
│Ollama │ │  Qdrant   │
│       │ │  Vector   │
│ LLM   │ │   DB      │
│Embed  │ │           │
└───────┘ └───────────┘
```

## Dependencies

- `flask` - Web framework
- `flask-socketio` - WebSocket support for real-time communication
- `ollama` - Python client for Ollama LLM
- `qdrant-client` - Vector database client

## Troubleshooting

### Models Not Appearing
- Ensure Ollama is running: `ollama serve`
- Check `OLLAMA_HOST` environment variable if using remote instance
- Verify models are installed: `ollama list`

### Embedding Errors
- Install the embedding model: `ollama pull nomic-embed-text`
- Ensure the model name matches exactly

### Vector Database Issues
- Delete `./dream_db/` folder to reset the database
- Check file permissions in the project directory

### Port Already in Use
- Change the port in `app.py`: `socketio.run(app, debug=True, use_reloader=False, port=5001)`

## Development

### Project Structure

```
dream machine/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── run.sh                 # Setup and run script
├── templates/
│   └── index.html        # Frontend interface
└── dream_db/             # Qdrant vector database (auto-created)
    └── collection/
        └── dream_collection/
            └── storage.sqlite
```

### Running in Development Mode

The app runs with `debug=True` by default. For production:

1. Set `debug=False` in `app.py`
2. Use a production WSGI server like Gunicorn:
   ```bash
   pip install gunicorn
   gunicorn -k eventlet -w 1 app:app
   ```

## License

This project is provided as-is for educational and experimental purposes.

## Contributing

Contributions, issues, and feature requests are welcome!

