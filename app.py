import os
import json
import fitz

from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

# Maximum PDF size: 5 MB
app.config["MAX_CONTENT_LENGTH"] = 15 * 1024 * 1024

# Gemini API setup
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY missing in .env file")

client = genai.Client(api_key=api_key)


@app.route("/")
def home():
    return "ResumeIQ AI Backend is Running!"


@app.route("/analyze", methods=["POST"])
def analyze_resume():

    # Check resume
    if "resume" not in request.files:
        return jsonify({"error": "Resume not found"}), 400

    file = request.files["resume"]

    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    if not file.filename.lower().endswith(".pdf"):
        return jsonify({"error": "Please upload PDF only"}), 400

    # Get job description
    job_description = request.form.get("jobDescription", "")

    if not job_description.strip():
        return jsonify({"error": "Job description required"}), 400

    try:
        # Extract PDF text
        pdf_data = file.read()

        document = fitz.open(
            stream=pdf_data,
            filetype="pdf"
        )

        resume_text = ""

        for page in document:
            resume_text += page.get_text()

        document.close()

        if not resume_text.strip():
            return jsonify({
                "error": "No readable text found in PDF"
            }), 400

        # Prepare AI prompt
        prompt = f"""
        You are a professional resume analyzer.

        Analyze the resume against the job description.

        Return only valid JSON in this format:

        {{
            "resume_score": 0,
            "ats_score": 0,
            "skills_match": 0,
            "strengths": [],
            "weaknesses": [],
            "missing_skills": [],
            "suggestions": [],
            "summary": ""
        }}

        Scores must be between 0 and 100.
        Do not invent qualifications or experience.

        RESUME:
        {resume_text[:12000]}

        JOB DESCRIPTION:
        {job_description[:5000]}
        """

        # Generate AI response
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        ai_text = response.text.strip()

        # Remove Markdown formatting if present
        if ai_text.startswith("```"):
            ai_text = ai_text.split("```", 2)[1]
            ai_text = ai_text.removeprefix("json").strip()

        # Convert response into JSON
        result = json.loads(ai_text)

        return jsonify(result)

    except Exception as e:
        print("ERROR:", str(e))

        return jsonify({
            "error": str(e)
        }), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)