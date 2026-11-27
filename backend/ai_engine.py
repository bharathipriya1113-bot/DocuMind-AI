
import os
from dotenv import load_dotenv
from google import genai

# Load environment variables from root .env file
BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

load_dotenv(os.path.join(BASE_DIR, ".env"))

API_KEY = os.getenv("GEMINI_API_KEY")

# Initialize Gemini client
client = genai.Client(api_key=API_KEY) if API_KEY else None


def ask_ai(question):

    if not API_KEY or client is None:
        print("AI Error: Gemini API key is missing.")
        return "Gemini API key is missing. Please check your .env file."

    try:
        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=question
        )

        if response.text:
            return response.text

        print("AI Error: Gemini returned an empty response.")
        return "AI could not generate an answer. Please try again."

    except Exception as e:
        print("AI Error:", repr(e))
        return "Sorry, AI response failed. Please try again."


if __name__ == "__main__":
    answer = ask_ai("Explain Artificial Intelligence in simple English.")
    print("\nGemini Response:\n")
    print(answer)
