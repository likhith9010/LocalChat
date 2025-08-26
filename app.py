from flask import Flask, request, Response
from flask_cors import CORS
import requests
import json

app = Flask(__name__)
CORS(app)

@app.route('/chat', methods=['POST'])
def chat():
    # Get the data from the frontend
    data = request.get_json()
    user_message = data.get('message')
    # Get the optional image data
    image_data = data.get('image', None)

    # The messages payload is now a list
    messages = [
        {
            "role": "user",
            "content": user_message,
            # IMPORTANT: Add the images array if image_data exists
            "images": [image_data] if image_data else []
        }
    ]

    ollama_payload = {
        "model": "gemma3:4b",
        "messages": messages,
        "stream": True # We'll keep streaming enabled
    }

    def generate_stream():
        try:
            response = requests.post('http://localhost:11434/api/chat', json=ollama_payload, stream=True)
            response.raise_for_status()

            for line in response.iter_lines():
                if line:
                    chunk = json.loads(line)
                    content = chunk.get('message', {}).get('content', '')
                    yield content

        except requests.exceptions.RequestException as e:
            print(f"Error connecting to Ollama: {e}")
            yield "Error: Could not connect to the AI model."

    return Response(generate_stream(), mimetype='text/plain')

if __name__ == '__main__':
    app.run(port=5000, debug=True)