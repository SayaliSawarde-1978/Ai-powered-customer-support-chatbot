
from flask import Flask, request, jsonify
from flask_cors import CORS
from database import get_database_connection
from chatbot import generate_response
from datetime import datetime, timezone

app = Flask(__name__)
CORS(app)


def authenticate_user():

    auth_header = request.headers.get("Authorization")

    if not auth_header or not auth_header.startswith("Bearer "):
        return None, None

    token = auth_header.split(" ", 1)[1].strip()

    if not token:
        return None, None

    try:
        supabase = get_database_connection(token)

        response = supabase.auth.get_user(token)

        if not response.user:
            return None, None

        return response.user, supabase

    except Exception:
        app.logger.exception("Authentication failed")
        return None, None


@app.route("/api/health", methods=["GET"])
def health_check():

    return jsonify({
        "status": "success",
        "message": "SupportAI backend is running"
    }), 200


@app.route("/api/chat", methods=["POST"])
def chat():

    user, supabase = authenticate_user()

    if not user:
        return jsonify({
            "error": "Unauthorized. Please log in."
        }), 401

    data = request.get_json(silent=True) or {}

    user_message = data.get("message", "").strip()
    conversation_id = data.get("conversation_id")

    if not user_message:
        return jsonify({
            "error": "Message cannot be empty."
        }), 400

    try:

        if conversation_id is not None:

            conversation = (
                supabase.table("Conversation")
                .select("id")
                .eq("id", conversation_id)
                .eq("user_id", user.id)
                .execute()
            )

            if not conversation.data:
                return jsonify({
                    "error": "Conversation not found."
                }), 404

        else:

            conversation = (
                supabase.table("Conversation")
                .insert({
                    "user_id": user.id,
                    "title": user_message[:100],
                    "status": "active"
                })
                .execute()
            )

            conversation_id = conversation.data[0]["id"]

        supabase.table("Messages").insert({
            "conversation_id": conversation_id,
            "sender_type": "user",
            "content": user_message
        }).execute()

        ai_response = generate_response(user_message)

        supabase.table("Messages").insert({
            "conversation_id": conversation_id,
            "sender_type": "assistant",
            "content": ai_response
        }).execute()

        supabase.table("Conversation").update({
            "updated_at": datetime.now(timezone.utc).isoformat()
        }).eq(
            "id", conversation_id
        ).eq(
            "user_id", user.id
        ).execute()

        return jsonify({
            "status": "success",
            "conversation_id": conversation_id,
            "user_message": user_message,
            "ai_response": ai_response
        }), 200

    except Exception:
        app.logger.exception("Chat processing failed")

        return jsonify({
            "error": "Unable to process your message."
        }), 500


@app.route("/api/conversations", methods=["GET"])
def get_conversations():

    user, supabase = authenticate_user()

    if not user:
        return jsonify({
            "error": "Unauthorized."
        }), 401

    try:

        response = (
            supabase.table("Conversation")
            .select("*")
            .eq("user_id", user.id)
            .order("updated_at", desc=True)
            .execute()
        )

        return jsonify({
            "status": "success",
            "conversations": response.data
        }), 200

    except Exception:
        app.logger.exception("Conversation retrieval failed")

        return jsonify({
            "error": "Unable to retrieve conversations."
        }), 500


@app.route(
    "/api/conversations/<int:conversation_id>/messages",
    methods=["GET"]
)
def get_messages(conversation_id):

    user, supabase = authenticate_user()

    if not user:
        return jsonify({
            "error": "Unauthorized."
        }), 401

    try:

        conversation = (
            supabase.table("Conversation")
            .select("id")
            .eq("id", conversation_id)
            .eq("user_id", user.id)
            .execute()
        )

        if not conversation.data:
            return jsonify({
                "error": "Conversation not found."
            }), 404

        response = (
            supabase.table("Messages")
            .select("*")
            .eq("conversation_id", conversation_id)
            .order("created_at")
            .execute()
        )

        return jsonify({
            "status": "success",
            "messages": response.data
        }), 200

    except Exception:
        app.logger.exception("Message retrieval failed")

        return jsonify({
            "error": "Unable to retrieve messages."
        }), 500


if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
