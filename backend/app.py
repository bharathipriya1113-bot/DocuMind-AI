
import os
import uuid

from flask import Flask, request, jsonify, render_template, session
from flask_cors import CORS
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

from database import create_tables, register_user, login_user
from pdf_processor import extract_text_from_pdf
from ai_engine import ask_ai


# Load environment variables
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(BASE_DIR, ".env"))


# Flask application setup
app = Flask(
    __name__,
    template_folder="../templates",
    static_folder="../static"
)

app.secret_key = os.getenv("SECRET_KEY")

if not app.secret_key:
    raise RuntimeError("SECRET_KEY is missing in your .env file.")

CORS(app)

# Initialize database
create_tables()


# Upload folder setup
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024

# Temporary document storage
current_document_text = ""


# Home page
@app.route("/")
def home():
    return render_template("index.html")


# User Registration
@app.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}

    username = data.get("username", "")
    email = data.get("email", "")
    password = data.get("password", "")

    if not all(isinstance(value, str) for value in [username, email, password]):
        return jsonify({"error": "Invalid input."}), 400

    username = username.strip()
    email = email.strip().lower()

    if not username or not email or not password:
        return jsonify({"error": "All fields are required."}), 400

    if len(password) < 8:
        return jsonify({
            "error": "Password must contain at least 8 characters."
        }), 400

    if "@" not in email:
        return jsonify({"error": "Enter a valid email address."}), 400

    success = register_user(username, email, password)

    if not success:
        return jsonify({"error": "Email already registered."}), 409

    return jsonify({
        "message": "Registration successful!",
        "status": "success"
    }), 201


# User Login
@app.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}

    email = data.get("email", "")
    password = data.get("password", "")

    if not isinstance(email, str) or not isinstance(password, str):
        return jsonify({"error": "Invalid input."}), 400

    email = email.strip().lower()

    if not email or not password:
        return jsonify({
            "error": "Email and password are required."
        }), 400

    user = login_user(email, password)

    if not user:
        return jsonify({
            "error": "Invalid email or password."
        }), 401

    session["user_id"] = user["id"]

    return jsonify({
        "message": "Login successful!",
        "user": user,
        "status": "success"
    })


# User Logout
@app.route("/logout", methods=["POST"])
def logout():
    session.clear()

    return jsonify({
        "message": "Logged out successfully!"
    })


# PDF Upload
@app.route("/upload", methods=["POST"])
def upload_pdf():
    global current_document_text

    if "file" not in request.files:
        return jsonify({"error": "Please select a PDF file."}), 400

    file = request.files["file"]

    if file.filename == "":
        return jsonify({"error": "No file selected."}), 400

    if not file.filename.lower().endswith(".pdf"):
        return jsonify({"error": "Only PDF files are allowed."}), 400

    filename = secure_filename(file.filename)

    if not filename:
        return jsonify({"error": "Invalid filename."}), 400

    unique_filename = str(uuid.uuid4()) + "_" + filename
    file_path = os.path.join(UPLOAD_FOLDER, unique_filename)

    try:
        file.save(file_path)

        extracted_text = extract_text_from_pdf(file_path)

        if not extracted_text or not extracted_text.strip():
            os.remove(file_path)
            return jsonify({
                "error": "Unable to extract readable text from this PDF."
            }), 400

        current_document_text = extracted_text

        return jsonify({
            "message": "PDF uploaded successfully!",
            "filename": filename,
            "status": "success"
        })

    except Exception as e:
        print("Upload Error:", repr(e))

        if os.path.exists(file_path):
            os.remove(file_path)

        return jsonify({
            "error": "PDF upload failed. Please try again."
        }), 500


# Ask Questions About PDF
@app.route("/ask", methods=["POST"])
def ask_question():
    global current_document_text

    if not current_document_text:
        return jsonify({
            "error": "Please upload a PDF first."
        }), 400

    data = request.get_json(silent=True) or {}
    question = data.get("question", "")

    if not isinstance(question, str) or not question.strip():
        return jsonify({
            "error": "Please enter a valid question."
        }), 400

    question = question.strip()

    prompt = f"""
You are DocuMind AI, a helpful document assistant.

Answer using the uploaded PDF content.

Rules:
1. Use the PDF as your main source.
2. If information is missing, clearly mention it.
3. Explain in simple language.
4. Respond in the same language as the question.
5. Support English, Tamil and Tanglish.

PDF CONTENT:
{current_document_text[:30000]}

USER QUESTION:
{question}
"""

    try:
        answer = ask_ai(prompt)

        return jsonify({
            "question": question,
            "answer": answer
        })

    except Exception as e:
        print("AI Error:", repr(e))

        return jsonify({
            "error": "AI response failed. Please try again."
        }), 500


# Run Application
if __name__ == "__main__":
    app.run(debug=True)
