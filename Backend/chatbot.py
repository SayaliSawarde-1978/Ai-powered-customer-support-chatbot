import requests
from config import Config


def generate_response(user_message):

    if not user_message or not user_message.strip():
        return "Please enter a message."

    url = f"{Config.OLLAMA_URL}/api/chat"

    payload = {
        "model": Config.OLLAMA_MODEL,
        "messages": [
            {
                "role": "system",
                "content": "You are SupportAI, a helpful and professional customer support assistant. Provide clear, accurate, and friendly answers."
            },
            {
                "role": "user",
                "content": user_message
            }
        ],
        "stream": False
    }

    try:
        response = requests.post(
            url,
            json=payload,
            timeout=120
        )

        response.raise_for_status()

        result = response.json()

        return result["message"]["content"]

    except requests.exceptions.ConnectionError:
        return "Unable to connect to the AI server. Please check whether Ollama is running."

    except requests.exceptions.Timeout:
        return "The AI response is taking too long. Please try again."

    except requests.exceptions.RequestException:
        return "Something went wrong while generating the response."

    except (KeyError, ValueError):
        return "Unable to process the AI response."
