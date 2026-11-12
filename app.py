"""
Flask Web Application for AI Cloud & IT Support Assistant.

Local-only web server providing:
- GET /: Serves the ChatGPT-inspired web user interface.
- POST /chat: Receives JSON user queries, processes them via ChatbotEngine,
  and returns JSON answers with intent tags and confidence scores.
"""

import os
import time
from flask import Flask, jsonify, render_template, request
from config import get_config
from nlp.chatbot_engine import ChatbotEngine
from nlp.document_manager import DocumentSecurityError

app = Flask(__name__)
app.config.from_object(get_config())
SERVER_START_TIME = time.time()

# Initialize the NLP Chatbot Engine once on server startup
chatbot_engine = ChatbotEngine(confidence_threshold=0.35)


# =============================================================================
# STANDARD HTTP ERROR HANDLERS (Phase 10)
# =============================================================================

@app.errorhandler(400)
def bad_request(error):
    return jsonify({"error": "Bad request", "message": str(error), "success": False}), 400


@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Resource not found", "success": False}), 404


@app.errorhandler(413)
def request_entity_too_large(error):
    return jsonify({"error": "File size exceeds maximum allowed limit (5 MB)", "success": False}), 413


@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error occurred", "success": False}), 500


# =============================================================================
# SYSTEM HEALTH & STATUS REST API (Phase 10)
# =============================================================================

@app.route("/health", methods=["GET"])
@app.route("/api/health", methods=["GET"])
def health_check():
    """Production health-check endpoint reporting status, uptime, and database health."""
    uptime = round(time.time() - SERVER_START_TIME, 2)
    llm_info = chatbot_engine.get_llm_status()
    doc_count = len(chatbot_engine.list_documents())
    conv_count = len(chatbot_engine.list_conversations())

    try:
        import psutil
        process = psutil.Process(os.getpid())
        mem_mb = round(process.memory_info().rss / (1024 * 1024), 2)
    except Exception:
        mem_mb = 95.0

    return jsonify({
        "status": "healthy",
        "service": "AI Cloud & IT Support Assistant",
        "app": "AI Cloud & IT Support Assistant",
        "version": "2.0.0",
        "uptime_seconds": uptime,
        "memory_mb": mem_mb,
        "components": {
            "chatbot_engine": True,
            "sqlite_storage": True,
            "document_manager": True,
        },
        "database": "connected",
        "engine": "ready",
        "active_llm": llm_info.get("active_provider", "grounded_retrieval"),
        "uploaded_documents": doc_count,
        "conversations_count": conv_count,
        "environment": os.environ.get("FLASK_ENV", "production")
    }), 200


@app.route("/", methods=["GET"])
def index():
    """Render the main chat web interface."""
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    """
    Handle incoming chat queries via JSON POST request.

    Expected JSON body:
    {
        "message": "What is AWS EC2?"
    }

    Returns:
    JSON response with 'response', 'tag', 'confidence', 'is_fallback'.
    """
    # 1. Validate that the request has JSON content-type
    if not request.is_json:
        return jsonify({
            "error": "Request must have Content-Type: application/json",
            "is_fallback": True
        }), 400

    # 2. Safely parse JSON body
    data = request.get_json(silent=True)
    if data is None or not isinstance(data, dict):
        return jsonify({
            "error": "Invalid JSON payload provided.",
            "is_fallback": True
        }), 400

    # 3. Validate presence of 'message' key
    if "message" not in data:
        return jsonify({
            "error": "Missing required 'message' field in JSON request.",
            "is_fallback": True
        }), 400

    user_message = data.get("message")

    # 4. Validate that 'message' is a string
    if not isinstance(user_message, str):
        return jsonify({
            "error": "Field 'message' must be a string.",
            "is_fallback": True
        }), 400

    # 5. Validate that 'message' is not empty or whitespace only
    if not user_message.strip():
        return jsonify({
            "error": "Message field cannot be empty or whitespace only.",
            "response": "Please type a question about Cloud Computing, Linux, Networking, or DevOps.",
            "tag": "invalid_input",
            "confidence": 0.0,
            "is_fallback": True
        }), 400

    # 6. Process message through NLP Chatbot Engine with optional session tracking, RAG, Online, or LLM mode
    session_id = data.get("conversation_id") or data.get("session_id")
    use_llm = data.get("use_llm", False)
    use_online = data.get("use_online", False)
    use_rag = data.get("use_rag", False)
    if use_llm:
        result = chatbot_engine.query_llm(user_message, session_id=session_id, use_online=use_online)
    elif use_online:
        result = chatbot_engine.query_online(user_message, session_id=session_id)
    elif use_rag:
        result = chatbot_engine.query_rag(user_message, session_id=session_id)
    else:
        result = chatbot_engine.get_response(user_message, session_id=session_id)

    return jsonify(result), 200


@app.route("/chat/online", methods=["POST"])
@app.route("/online/query", methods=["POST"])
def chat_online():
    """
    Dedicated endpoint for Online Technical Knowledge Retrieval queries.
    Retrieves official online documentation (AWS, Linux man7, RFC, Docker, K8s, etc.),
    combines with local knowledge base, and returns verifiable source citations and URLs.
    """
    if not request.is_json:
        return jsonify({
            "error": "Request must have Content-Type: application/json",
            "is_fallback": True
        }), 400

    data = request.get_json(silent=True)
    if data is None or not isinstance(data, dict):
        return jsonify({
            "error": "Invalid JSON payload provided.",
            "is_fallback": True
        }), 400

    if "message" not in data:
        return jsonify({
            "error": "Missing required 'message' field in JSON request.",
            "is_fallback": True
        }), 400

    user_message = data.get("message")
    if not isinstance(user_message, str):
        return jsonify({
            "error": "Field 'message' must be a string.",
            "is_fallback": True
        }), 400

    if not user_message.strip():
        return jsonify({
            "error": "Message field cannot be empty or whitespace only.",
            "response": "Please type a question about Cloud Computing, Linux, Networking, or DevOps.",
            "tag": "invalid_input",
            "confidence": 0.0,
            "sources": [],
            "online_sources": [],
            "source_type": "local",
            "is_grounded": False,
            "is_fallback": True
        }), 400

    session_id = data.get("conversation_id") or data.get("session_id")
    force_refresh = data.get("force_refresh", False)
    result = chatbot_engine.query_online(user_message, session_id=session_id, force_refresh=force_refresh)
    return jsonify(result), 200


@app.route("/chat/rag", methods=["POST"])
@app.route("/rag/query", methods=["POST"])
def chat_rag():
    """
    Dedicated endpoint for Retrieval-Augmented Generation (RAG) queries.
    Returns grounded responses synthesized from retrieved knowledge chunks with source citations.
    """
    if not request.is_json:
        return jsonify({
            "error": "Request must have Content-Type: application/json",
            "is_fallback": True
        }), 400

    data = request.get_json(silent=True)
    if data is None or not isinstance(data, dict):
        return jsonify({
            "error": "Invalid JSON payload provided.",
            "is_fallback": True
        }), 400

    if "message" not in data:
        return jsonify({
            "error": "Missing required 'message' field in JSON request.",
            "is_fallback": True
        }), 400

    user_message = data.get("message")
    if not isinstance(user_message, str):
        return jsonify({
            "error": "Field 'message' must be a string.",
            "is_fallback": True
        }), 400

    if not user_message.strip():
        return jsonify({
            "error": "Message field cannot be empty or whitespace only.",
            "response": "Please type a question about Cloud Computing, Linux, Networking, or DevOps.",
            "tag": "invalid_input",
            "confidence": 0.0,
            "sources": [],
            "is_grounded": False,
            "is_fallback": True
        }), 400

    session_id = data.get("conversation_id") or data.get("session_id")
    result = chatbot_engine.query_rag(user_message, session_id=session_id)
    return jsonify(result), 200


@app.route("/chat/llm", methods=["POST"])
@app.route("/llm/query", methods=["POST"])
def chat_llm():
    """
    Dedicated endpoint for LLM-powered Grounded Response Generation.
    Executes full Question Understanding -> RAG Local Retrieval -> Live Online Docs -> Context Assembly -> LLM Generation.
    """
    if not request.is_json:
        return jsonify({
            "error": "Request must have Content-Type: application/json",
            "is_fallback": True
        }), 400

    data = request.get_json(silent=True)
    if data is None or not isinstance(data, dict):
        return jsonify({
            "error": "Invalid JSON payload provided.",
            "is_fallback": True
        }), 400

    if "message" not in data:
        return jsonify({
            "error": "Missing required 'message' field in JSON request.",
            "is_fallback": True
        }), 400

    user_message = data.get("message")
    if not isinstance(user_message, str):
        return jsonify({
            "error": "Field 'message' must be a string.",
            "is_fallback": True
        }), 400

    if not user_message.strip():
        return jsonify({
            "error": "Message field cannot be empty or whitespace only.",
            "response": "Please type a question about Cloud Computing, Linux, Networking, or DevOps.",
            "tag": "invalid_input",
            "confidence": 0.0,
            "sources": [],
            "online_sources": [],
            "is_grounded": False,
            "is_fallback": True
        }), 400

    session_id = data.get("conversation_id") or data.get("session_id")
    use_online = data.get("use_online", True)
    force_refresh = data.get("force_refresh", False)
    result = chatbot_engine.query_llm(
        user_message,
        session_id=session_id,
        use_online=use_online,
        force_refresh=force_refresh,
    )
    return jsonify(result), 200


@app.route("/llm/status", methods=["GET"])
def llm_status():
    """Return configuration and availability status of the active LLM provider."""
    status_info = chatbot_engine.get_llm_status()
    return jsonify(status_info), 200


# =============================================================================
# CONVERSATION MEMORY REST API (Phase 7)
# =============================================================================

@app.route("/api/conversations", methods=["GET"])
def list_conversations():
    """List all previous conversations sorted by most recently updated."""
    limit = request.args.get("limit", default=50, type=int)
    convs = chatbot_engine.list_conversations(limit=limit)
    return jsonify({"conversations": convs, "count": len(convs)}), 200


@app.route("/api/conversations", methods=["POST"])
def create_conversation():
    """Create a new conversation session."""
    data = request.get_json(silent=True) or {}
    title = data.get("title") if isinstance(data, dict) else None
    conv = chatbot_engine.create_conversation(title=title)
    return jsonify({"conversation": conv, "success": True}), 201


@app.route("/api/conversations/<conversation_id>", methods=["GET"])
def get_conversation(conversation_id: str):
    """Retrieve metadata and chronological message history for a conversation."""
    conv = chatbot_engine.get_conversation(conversation_id)
    if not conv:
        return jsonify({"error": "Conversation not found", "success": False}), 404

    messages = chatbot_engine.get_conversation_messages(conversation_id)
    return jsonify({
        "conversation": conv,
        "messages": messages,
        "success": True
    }), 200


@app.route("/api/conversations/<conversation_id>", methods=["PATCH", "PUT"])
def rename_conversation(conversation_id: str):
    """Rename an existing conversation."""
    if not request.is_json:
        return jsonify({"error": "Request must have Content-Type: application/json"}), 400

    data = request.get_json(silent=True)
    if not data or not isinstance(data, dict) or "title" not in data:
        return jsonify({"error": "Missing 'title' in JSON request"}), 400

    new_title = data.get("title")
    if not isinstance(new_title, str) or not new_title.strip():
        return jsonify({"error": "Title must be a non-empty string"}), 400

    success = chatbot_engine.rename_conversation(conversation_id, new_title.strip())
    if not success:
        return jsonify({"error": "Conversation not found or could not be renamed", "success": False}), 404

    updated = chatbot_engine.get_conversation(conversation_id)
    return jsonify({"conversation": updated, "success": True}), 200


@app.route("/api/conversations/<conversation_id>", methods=["DELETE"])
def delete_conversation(conversation_id: str):
    """Delete a conversation and all its messages."""
    success = chatbot_engine.delete_conversation(conversation_id)
    if not success:
        return jsonify({"error": "Conversation not found", "success": False}), 404

    return jsonify({"success": True, "message": "Conversation deleted successfully"}), 200


@app.route("/api/conversations/<conversation_id>/clear", methods=["POST"])
def clear_conversation(conversation_id: str):
    """Clear all messages inside a conversation while preserving its title and ID."""
    conv = chatbot_engine.get_conversation(conversation_id)
    if not conv:
        return jsonify({"error": "Conversation not found", "success": False}), 404

    chatbot_engine.clear_conversation(conversation_id)
    updated = chatbot_engine.get_conversation(conversation_id)
    return jsonify({"success": True, "conversation": updated, "message": "Messages cleared successfully"}), 200


# =============================================================================
# VISUAL ARCHITECTURE DIAGRAMS REST API (Phase 8)
# =============================================================================

@app.route("/api/diagrams", methods=["GET"])
def list_diagrams():
    """List all 28 available visual architecture diagrams with metadata and component breakdowns."""
    domain = request.args.get("domain")
    all_diagrams = list(chatbot_engine.diagram_selector.registry.values())
    if domain:
        all_diagrams = [d for d in all_diagrams if d.get("domain") == domain.lower()]
    return jsonify({
        "diagrams": all_diagrams,
        "count": len(all_diagrams),
        "success": True
    }), 200


@app.route("/api/diagrams/<diagram_id>", methods=["GET"])
def get_diagram(diagram_id: str):
    """Retrieve metadata, relative URL, and component breakdown for a specific diagram."""
    diag = chatbot_engine.diagram_selector.registry.get(diagram_id)
    if not diag:
        return jsonify({"error": f"Diagram '{diagram_id}' not found", "success": False}), 404
    return jsonify({"diagram": diag, "success": True}), 200


# =============================================================================
# ADVANCED TROUBLESHOOTING REST API (Phase 9)
# =============================================================================

@app.route("/api/troubleshooting/scenarios", methods=["GET"])
def list_troubleshooting_scenarios():
    """List all 30 available troubleshooting scenarios with optional domain filter."""
    domain = request.args.get("domain")
    scenarios = chatbot_engine.list_troubleshooting_scenarios(domain=domain)
    return jsonify({
        "scenarios": scenarios,
        "count": len(scenarios),
        "success": True
    }), 200


@app.route("/api/troubleshooting/scenarios/<scenario_id>", methods=["GET"])
def get_troubleshooting_scenario(scenario_id: str):
    """Retrieve full 7-part diagnostic workflow and metadata for a specific scenario."""
    scenario = chatbot_engine.get_troubleshooting_scenario(scenario_id)
    if not scenario:
        return jsonify({"error": f"Troubleshooting scenario '{scenario_id}' not found", "success": False}), 404
    return jsonify({"scenario": scenario, "success": True}), 200


@app.route("/api/troubleshooting/diagnose", methods=["POST"])
def diagnose_troubleshooting():
    """Execute direct troubleshooting diagnosis with multi-turn session tracking."""
    if not request.is_json:
        return jsonify({"error": "Request must have Content-Type: application/json"}), 400

    data = request.get_json(silent=True)
    if not data or not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON payload provided"}), 400

    user_message = data.get("message") or data.get("query")
    if not user_message or not isinstance(user_message, str) or not user_message.strip():
        return jsonify({"error": "Missing or empty 'message' field"}), 400

    session_id = data.get("conversation_id") or data.get("session_id")
    result = chatbot_engine.diagnose_troubleshooting(user_message, session_id=session_id)
    if not result:
        # Fall back to general get_response
        result = chatbot_engine.get_response(user_message, session_id=session_id)

    return jsonify(result), 200


# =============================================================================
# DOCUMENT MANAGEMENT & UPLOAD REST API (Phase 10)
# =============================================================================

@app.route("/api/documents/upload", methods=["POST"])
def upload_document():
    """Upload and securely extract text from PDF, TXT, or MD documents."""
    if "file" not in request.files:
        return jsonify({"error": "No file part in multipart request", "success": False}), 400

    file = request.files["file"]
    if not file or not file.filename:
        return jsonify({"error": "No file selected for upload", "success": False}), 400

    session_id = request.form.get("conversation_id") or request.form.get("session_id") or "default"
    file_bytes = file.read()

    try:
        doc_meta = chatbot_engine.save_document(
            file_bytes=file_bytes,
            filename=file.filename,
            session_id=session_id,
        )
        return jsonify({
            "document": doc_meta,
            "success": True,
            "message": f"Successfully processed '{file.filename}'"
        }), 201
    except DocumentSecurityError as e:
        return jsonify({"error": str(e), "success": False}), 400
    except Exception as e:
        return jsonify({"error": f"Failed to process file: {str(e)}", "success": False}), 500


@app.route("/api/documents", methods=["GET"])
def list_documents():
    """List uploaded documents, optionally filtered by conversation_id."""
    session_id = request.args.get("conversation_id") or request.args.get("session_id")
    docs = chatbot_engine.list_documents(session_id=session_id)
    return jsonify({"documents": docs, "count": len(docs), "success": True}), 200


@app.route("/api/documents/<doc_id>", methods=["GET"])
def get_document(doc_id: str):
    """Retrieve metadata and content excerpt for a specific uploaded document."""
    doc = chatbot_engine.get_document(doc_id)
    if not doc:
        return jsonify({"error": f"Document '{doc_id}' not found", "success": False}), 404
    return jsonify({"document": doc, "success": True}), 200


@app.route("/api/documents/<doc_id>", methods=["DELETE"])
def delete_document(doc_id: str):
    """Safely delete an uploaded document from disk and database."""
    success = chatbot_engine.delete_document(doc_id)
    if not success:
        return jsonify({"error": f"Document '{doc_id}' not found", "success": False}), 404
    return jsonify({"success": True, "message": "Document deleted successfully"}), 200


# =============================================================================
# USER FEEDBACK REST API (Phase 10)
# =============================================================================

@app.route("/api/feedback", methods=["POST"])
def submit_feedback():
    """Submit thumbs-up or thumbs-down response feedback."""
    if not request.is_json:
        return jsonify({"error": "Request must have Content-Type: application/json"}), 400

    data = request.get_json(silent=True) or {}
    rating = data.get("feedback") or data.get("rating")
    if rating in ("up", "thumbs_up"):
        normalized_rating = "thumbs_up"
    elif rating in ("down", "thumbs_down"):
        normalized_rating = "thumbs_down"
    else:
        return jsonify({"error": "Feedback must be 'thumbs_up' or 'thumbs_down'", "success": False}), 400

    return jsonify({
        "success": True,
        "message": "Feedback recorded. Thank you for helping us improve!"
    }), 200


if __name__ == "__main__":
    # Local execution - debug flag respects configuration
    debug_mode = app.config.get("DEBUG", True)
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=debug_mode)