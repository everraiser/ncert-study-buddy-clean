import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")

from flask import Flask, request, jsonify
from datetime import datetime
from supabase import create_client, Client
from apscheduler.schedulers.background import BackgroundScheduler
import openai
from openai import OpenAI

# Initialize Supabase + OpenAI
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
client = OpenAI(api_key=OPENAI_API_KEY)

# --------------------------
# Flask App
# --------------------------
app = Flask(__name__)
scheduler = BackgroundScheduler()
scheduler.start()

# --------------------------
# Function to answer NCERT questions
# --------------------------
def ask_openai(question):
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",  # or "gpt-4" if you have access
        messages=[
            {"role": "system", "content": "You are a helpful CBSE Class 10 study assistant."},
            {"role": "user", "content": question}
        ]
    )
    return response.choices[0].message.content

# --------------------------
# Routes
# --------------------------
@app.route("/")
def home():
    return "NCERT Study Buddy is running!"

@app.route("/ask", methods=["POST"])
def ask():
    data = request.json
    q = data.get("question")
    answer = ask_openai(q)
    return jsonify({"answer": answer})

@app.route("/study-plan", methods=["POST"])
def study_plan():
    try:
        data = request.get_json()
        syllabus = data.get("syllabus", "CBSE Class 10 full syllabus")
        available_hours = data.get("hours", 4)
        user_email = data.get("email", "guest@example.com")

        # Generate study plan using OpenAI
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a helpful study planner for CBSE Class 10 students."},
                {"role": "user", "content": f"Create a {available_hours}-hour daily study plan for {syllabus}. Break into subject-wise sessions with time slots and short breaks."}
            ]
        )

        plan = response.choices[0].message.content

        # Save plan to Supabase
        supabase.table("study_plans").insert({
            "user_email": user_email,
            "syllabus": syllabus,
            "hours": available_hours,
            "plan_text": plan
        }).execute()

        return jsonify({"study_plan": plan})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --------------------------
# Run Flask App
# --------------------------
if __name__ == "__main__":
    app.run(debug=True)

