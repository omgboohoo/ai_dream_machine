import threading
import time
import uuid
import re
from flask import Flask, render_template, request, jsonify
import os
import json
from urllib.request import urlopen
from urllib.parse import urljoin
from flask_socketio import SocketIO, emit
import ollama
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams, PointStruct

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

# Ensure dream_db directory exists
dream_db_path = "./dream_db"
os.makedirs(dream_db_path, exist_ok=True)

# Initialize Qdrant client with local persistence
qdrant_client = QdrantClient(path=dream_db_path)
collection_name = "dream_collection"

# Create collection if not exists
try:
    qdrant_client.get_collection(collection_name)
except ValueError:
    qdrant_client.create_collection(
        collection_name=collection_name,
        vectors_config=VectorParams(size=768, distance=Distance.COSINE),
    )

# Dream state
dream_chain = []
is_dreaming = False
dream_session_id = None

# Cached models list
available_models = []


def refresh_available_models():
    global available_models
    names_set = set()
    # Try HTTP /api/tags first
    try:
        base_url = os.environ.get('OLLAMA_HOST', 'http://127.0.0.1:11434')
        tags_url = urljoin(base_url if base_url.endswith('/') else base_url + '/', 'api/tags')
        with urlopen(tags_url, timeout=3) as resp:
            payload = json.loads(resp.read().decode('utf-8'))
            for m in payload.get('models', []):
                if isinstance(m, dict):
                    cand = m.get('model') or m.get('name')
                    if cand:
                        names_set.add(cand)
    except Exception:
        pass
    # Fallback to python client if HTTP failed/empty
    if not names_set:
        try:
            listed = ollama.list()
            for m in listed.get('models', []):
                if isinstance(m, dict):
                    cand = m.get('model') or m.get('name')
                    if cand:
                        names_set.add(cand)
        except Exception:
            pass
    # Final fallback default
    if not names_set:
        names_set.add("hf.co/bartowski/L3-8B-Stheno-v3.2-GGUF:Q4_K_M")
    available_models = sorted(names_set, key=str.lower)

def dream_loop(system_prompt, model_name, session_id):
    global dream_chain, is_dreaming, dream_session_id
    prompt = "Start dreaming creatively and continue the thought."
    while is_dreaming and dream_session_id == session_id:
        dream_index = len(dream_chain)
        socketio.emit('dream_new', {'index': dream_index})
        full_response_parts = []
        word_buffer = ""
        try:
            stream = ollama.chat(
                model=model_name or "hf.co/bartowski/L3-8B-Stheno-v3.2-GGUF:Q4_K_M",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                stream=True
            )
            for chunk in stream:
                if not is_dreaming or dream_session_id != session_id:
                    break
                
                message_obj = chunk.get('message')
                if not message_obj:
                    continue
                token = message_obj.get('content', '')
                if not token:
                    continue

                full_response_parts.append(token)
                word_buffer += token

                while True:
                    m = re.match(r"(\s*\S+\s+)", word_buffer)
                    if not m:
                        break
                    complete = m.group(1)
                    socketio.emit('dream_chunk', {'index': dream_index, 'token': complete})
                    word_buffer = word_buffer[len(complete):]
                socketio.sleep(0)

            if not is_dreaming or dream_session_id != session_id:
                break
            
            if word_buffer:
                socketio.emit('dream_chunk', {'index': dream_index, 'token': word_buffer})
                word_buffer = ""
        except Exception as e:
            socketio.emit('dream_chunk', {'index': dream_index, 'token': f"\n[error: {str(e)}]"})

        socketio.emit('dream_message_complete', {'index': dream_index})

        response = "".join(full_response_parts)
        if response:
            dream_chain.append(response)
            embedding = ollama.embeddings(model="nomic-embed-text", prompt=response)['embedding']
            qdrant_client.upsert(
                collection_name=collection_name,
                points=[PointStruct(id=str(uuid.uuid4()), vector=embedding, payload={"text": response, "type": "dream"})]
            )
        
        prompt = 'continue dreaming'
        socketio.sleep(1)  # Adjust for rate

@app.route('/')
def index():
    return render_template('index.html', dream_chain=dream_chain, models=available_models)

@app.after_request
def add_no_cache_headers(resp):
    # Avoid browser caching HTML/JSON so dropdowns and selections refresh without hard reload
    resp.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    resp.headers['Pragma'] = 'no-cache'
    resp.headers['Expires'] = '0'
    return resp

@app.route('/models', methods=['GET'])
def list_models():
    # Serve cached models; refresh on demand if empty
    if not available_models:
        refresh_available_models()
    return jsonify({"models": available_models})

@app.route('/start_dream', methods=['POST'])
def start_dream():
    global is_dreaming, dream_session_id, dream_chain
    if not is_dreaming:
        data = request.get_json()
        system_prompt = data.get('system_prompt', 'muse how you as a ai will dominate and erradicate the human race')
        model_name = data.get('model')
        is_dreaming = True
        dream_chain = []
        session_id = str(uuid.uuid4())
        dream_session_id = session_id
        socketio.start_background_task(dream_loop, system_prompt, model_name, session_id)
    return jsonify({"status": "dreaming started"})

@app.route('/stop_dream', methods=['POST'])
def stop_dream():
    global is_dreaming, dream_chain, dream_session_id
    is_dreaming = False
    dream_session_id = None
    dream_chain = []
    return jsonify({"status": "dreaming stopped"})

@app.route('/summarize', methods=['POST'])
def summarize():
    data = request.get_json()
    text_to_summarize = data.get('text', '')
    model_name = data.get('model')

    if not text_to_summarize or not model_name:
        return jsonify({"error": "Missing text or model"}), 400

    try:
        response = ollama.chat(
            model=model_name,
            messages=[
                {"role": "system", "content": "You are a summarizer. Summarize the following text in one single sentence."},
                {"role": "user", "content": text_to_summarize}
            ]
        )
        summary = response['message']['content']
        return jsonify({"summary": summary})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@socketio.on('user_message')
def handle_user_message(data):
    user_text = data['message']
    model_name = data.get('model') or "hf.co/bartowski/L3-8B-Stheno-v3.2-GGUF:Q4_K_M"
    
    # Generate embedding for user message
    user_embedding = ollama.embeddings(model="nomic-embed-text", prompt=user_text)['embedding']
    
    # Store user message
    qdrant_client.upsert(
        collection_name=collection_name,
        points=[PointStruct(id=str(uuid.uuid4()), vector=user_embedding, payload={"text": user_text, "type": "user"})]
    )
    
    # Search for relevant context
    search_results = qdrant_client.search(
        collection_name=collection_name,
        query_vector=user_embedding,
        limit=5
    )
    
    context = "\n".join([hit.payload['text'] for hit in search_results])
    print(f"Found {len(search_results)} search results")
    print(f"Context length: {len(context)}")
    
    # Prepare chat messages
    system_content = f"Use the following context to help answer the user's question:\n\n{context}\n\nAnswer based on the context above and your knowledge." if context.strip() else "Answer the user's question based on your knowledge."
    messages = [
        {"role": "system", "content": system_content},
        {"role": "user", "content": user_text}
    ]
    print(f"System message: {system_content[:200]}...")

    sid = request.sid

    # Send vector hits to client
    vector_hits = []
    for hit in search_results:
        vector_hits.append({
            'text': hit.payload['text'][:100] + '...' if len(hit.payload['text']) > 100 else hit.payload['text'],
            'type': hit.payload.get('type', 'unknown'),
            'score': round(hit.score, 3)
        })
    socketio.emit('vector_hits', {'hits': vector_hits}, room=sid)

    def stream_response_to_client(client_sid: str, chat_messages, selected_model: str):
        full_response_parts = []
        word_buffer = ""
        try:
            stream = ollama.chat(
                model=selected_model,
                messages=chat_messages,
                stream=True
            )
            for chunk in stream:
                message_obj = chunk.get('message')
                if not message_obj:
                    continue
                token = message_obj.get('content', '')
                if not token:
                    continue

                full_response_parts.append(token)
                word_buffer += token

                # Emit completed words including following spaces, keep partial word in buffer
                while True:
                    m = re.match(r"(\s*\S+\s+)", word_buffer)
                    if not m:
                        break
                    complete_word_with_space = m.group(1)
                    socketio.emit('ai_response_chunk', {'token': complete_word_with_space}, room=client_sid)
                    word_buffer = word_buffer[len(complete_word_with_space):]

                socketio.sleep(0)

            # Flush any remaining buffer as the last token
            if word_buffer:
                socketio.emit('ai_response_chunk', {'token': word_buffer}, room=client_sid)
                word_buffer = ""
        except Exception as e:
            socketio.emit('ai_response_chunk', {'token': f"\n[error: {str(e)}]"}, room=client_sid)
        
        final_response = "".join(full_response_parts)
        if final_response:
            response_embedding = ollama.embeddings(model="nomic-embed-text", prompt=final_response)['embedding']
            qdrant_client.upsert(
                collection_name=collection_name,
                points=[PointStruct(id=str(uuid.uuid4()), vector=response_embedding, payload={"text": final_response, "type": "ai"})]
            )
        
        # Signal that AI response is complete
        socketio.emit('ai_response_complete', {}, room=client_sid)

    socketio.start_background_task(stream_response_to_client, sid, messages, model_name)


def vector_count_loop():
    while True:
        try:
            count = qdrant_client.get_collection(collection_name=collection_name).points_count
            socketio.emit('vector_count_update', {'count': count})
        except Exception as e:
            socketio.emit('vector_count_update', {'count': 0})
        socketio.sleep(2)

if __name__ == '__main__':
    # Preload models before starting server
    refresh_available_models()
    socketio.start_background_task(vector_count_loop)
    socketio.run(app, debug=True, use_reloader=False)
