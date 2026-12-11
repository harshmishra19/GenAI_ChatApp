
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


def generate_response(messages):

    contents = []

    for message in messages:

        role = (
            "model"
            if message["role"] == "assistant"
            else "user"
        )

        contents.append({
            "role": role,
            "parts": [
                {"text": message["content"]}
            ]
        })

  
    response = client.models.generate_content_stream(
        model="gemini-3.5-flash-lite",
        contents=contents
    )

    for chunk in response:

        if chunk.text:
            yield chunk.text
