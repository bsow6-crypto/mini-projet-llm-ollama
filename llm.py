
import requests
from config import OLLAMA_URL, DEFAULT_MODEL, SYSTEM_PROMPT


def get_available_models():
    """Récupère les modèles disponibles dans Ollama."""
    try:
        response = requests.get(
            f"{OLLAMA_URL}/tags",
            timeout=10
        )
        response.raise_for_status()

        data = response.json()

        return [
            model["name"]
            for model in data.get("models", [])
        ]

    except requests.exceptions.RequestException as error:
        print(f"Erreur Ollama : {error}")
        return []


def generate_response(prompt, history=None, model=None):
    """Génère une réponse avec Ollama."""

    if history is None:
        history = []

    if model is None:
        model = DEFAULT_MODEL

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    # Ajouter les anciens messages
    messages.extend(history)

    # Ajouter la nouvelle question
    messages.append({
        "role": "user",
        "content": prompt
    })

    payload = {
        "model": model,
        "messages": messages,
        "stream": False,
        "keep_alive": "10m",
        "options": {
            "num_predict": 512,
            "temperature": 0.7
        }
    }

    try:
        response = requests.post(
            f"{OLLAMA_URL}/chat",
            json=payload,
            timeout=(10, 600)
        )

        response.raise_for_status()

        result = response.json()

        return result["message"]["content"]

    except requests.exceptions.ConnectionError:
        return "Impossible de contacter Ollama. Vérifiez qu'il est démarré."

    except requests.exceptions.Timeout:
        return "Le modèle met trop de temps à répondre."

    except requests.exceptions.RequestException as error:
        return f"Erreur de communication : {error}"

    except (KeyError, ValueError):
        return "La réponse reçue par Ollama est invalide."
