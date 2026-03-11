from flask import Flask, request, jsonify
from flask_cors import CORS
from PIL import Image
import pytesseract
import io
import re

from werkzeug.security import generate_password_hash, check_password_hash

# 🔹 Your existing advanced scam detection
from analyzeMessage import analyzeMessage

# 🔹 File-based complaint storage
from complaint_store import add_complaint, get_all_complaints

# 🔹 File-based user storage (PERMANENT LOGIN)
from user_store import add_user, get_user, user_exists


# 🔴 WINDOWS USERS: Tesseract path
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

app = Flask(__name__)
CORS(app)

# =================================================
# TEXT ANALYSIS API
# =================================================
@app.route("/api/analyze", methods=["POST"])
def analyze_text():
    data = request.json

    if not data or "message" not in data:
        return jsonify({
            "success": False,
            "message": "Message missing"
        }), 400

    result = analyzeMessage(data)

    return jsonify({
        "success": True,
        "verdict": result["verdict"],
        "explanation": result.get("explanation", "")
    })


# =================================================
# OCR + ANALYSIS API
# =================================================
@app.route("/api/ocr", methods=["POST"])
def ocr():
    try:
        if "image" not in request.files:
            return jsonify({
                "success": False,
                "message": "No image uploaded"
            }), 400

        image_bytes = request.files["image"].read()
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")

        extracted_text = pytesseract.image_to_string(image, lang="eng")

        # Clean OCR text
        extracted_text = re.sub(r"\n+", " ", extracted_text)
        extracted_text = re.sub(r"\s+", " ", extracted_text).strip()
        extracted_text = re.sub(r"https?\s*:\s*/\s*/", "https://", extracted_text)
        extracted_text = re.sub(r"\s*\.\s*", ".", extracted_text)

        if not extracted_text:
            return jsonify({
                "success": True,
                "extractedText": "",
                "verdict": "Safe",
                "explanation": "No readable text found"
            })

        result = analyzeMessage({"message": extracted_text})

        return jsonify({
            "success": True,
            "extractedText": extracted_text,
            "verdict": result["verdict"],
            "explanation": result.get("explanation", "")
        })

    except Exception as e:
        print("OCR ERROR:", e)
        return jsonify({
            "success": False,
            "message": "OCR processing failed"
        }), 500


# =================================================
# AUTH - SIGNUP (PERMANENT)
# =================================================
@app.route("/api/auth/signup", methods=["POST"])
def signup():
    data = request.json

    name = data.get("name")
    email = data.get("email")
    phone = data.get("phone")
    password = data.get("password")

    if not name or not password or (not email and not phone):
        return jsonify({
            "success": False,
            "message": "All fields are required"
        }), 400

    user_key = email if email else phone

    if user_exists(user_key):
        return jsonify({
            "success": False,
            "message": "User already exists"
        }), 409

    add_user(
        name=name,
        email=email,
        phone=phone,
        password_hash=generate_password_hash(password)
    )

    return jsonify({
        "success": True,
        "message": "Signup successful"
    })


# =================================================
# AUTH - LOGIN (PERMANENT)
# =================================================
@app.route("/api/auth/login", methods=["POST"])
def login():
    data = request.json

    email = data.get("email")
    phone = data.get("phone")
    password = data.get("password")

    user_key = email if email else phone
    user = get_user(user_key)

    if not user:
        return jsonify({
            "success": False,
            "message": "User not found"
        }), 404

    if not check_password_hash(user["password"], password):
        return jsonify({
            "success": False,
            "message": "Invalid credentials"
        }), 401

    return jsonify({
        "success": True,
        "message": "Login successful",
        "user": {
            "name": user["name"],
            "email": user["email"],
            "phone": user["phone"]
        }
    })


# =================================================
# COMPLAINT - SUBMIT (FILE BASED)
# =================================================
@app.route("/api/complaint/submit", methods=["POST"])
def submit_complaint():
    data = request.json

    sender = data.get("sender")
    description = data.get("description")
    user_id = data.get("userId")

    if not sender or not description or not user_id:
        return jsonify({
            "success": False,
            "message": "All fields are required"
        }), 400

    add_complaint(sender, description, user_id)

    return jsonify({
        "success": True,
        "message": "Complaint submitted successfully"
    })


# =================================================
# VIEW ALL COMPLAINTS
# =================================================
@app.route("/api/complaints", methods=["GET"])
def view_complaints():
    return jsonify({
        "success": True,
        "complaints": get_all_complaints()
    })


# =================================================
# ROOT CHECK
# =================================================
@app.route("/")
def home():
    return "Python Flask backend running successfully"


if __name__ == "__main__":
    app.run(debug=True, port=5000)
