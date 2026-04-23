"""
AI-Powered DOCX Editor — Entry Point
Run: python run.py
Then open: http://localhost:5000
"""
import sys
import os

# Ensure backend is on the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from dotenv import load_dotenv
load_dotenv()

if not os.getenv("GEMINI_API_KEY"):
    print("\n⚠️  WARNING: GEMINI_API_KEY not set!")
    print("   Copy .env.example to .env and add your key from:")
    print("   https://aistudio.google.com/app/apikey\n")

from backend.app import app

if __name__ == '__main__':
    print("\n[OK] AI DOCX Editor starting on http://localhost:5000\n")
    app.run(debug=True, port=5000)
