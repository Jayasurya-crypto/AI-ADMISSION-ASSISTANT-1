
import os
import logging

from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv(override=True)

# Gemini API configuration
API_KEY = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=API_KEY) if API_KEY else None

# Logging configuration
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# FastAPI application
app = FastAPI(title="AdmitAI - AI Admission Assistant")

# Frontend configuration
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


# Request model
class Question(BaseModel):
    question: str


# Homepage
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html"
    )


# AI Chatbot
@app.post("/chat")
async def chat(data: Question):

    # Check API key
    if not client:
        raise HTTPException(
            status_code=500,
            detail="Gemini API key is missing. Check your .env file."
        )

    # Validate question
    if not data.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Please enter a question."
        )

    # AdmitAI system prompt
    prompt = f"""
You are AdmitAI, an intelligent college admission assistant.

Your main purpose is to help students with:

1. College admissions
2. Tamil Nadu engineering admissions
3. TNEA counselling
4. Course selection
5. Eligibility criteria
6. College fees and scholarships
7. Required admission documents
8. College comparisons
9. Entrance examinations
10. Admission procedures

Instructions:

- Give simple and accurate answers.
- Use student-friendly language.
- Use headings and bullet points.
- Explain procedures step by step.
- Never invent fees, cutoffs or deadlines.
- Recommend checking official college websites.
- Clearly mention when information is uncertain.
- Keep answers clear and useful.

Student Question:
{data.question}
"""

    try:
        # Generate response using Gemini
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        answer = response.text

        if not answer:
            raise ValueError("Gemini returned an empty response")

        return {
            "answer": answer
        }

    except Exception as e:

        logger.exception("Gemini API error: %s", e)

        error_message = str(e).lower()

        if "429" in error_message or "resource_exhausted" in error_message:
            raise HTTPException(
                status_code=429,
                detail="Gemini API quota exceeded. Please try again later."
            )

        elif "403" in error_message or "permission_denied" in error_message:
            raise HTTPException(
                status_code=403,
                detail="Gemini API access denied. Check your API key and project permissions."
            )

        elif "401" in error_message or "unauthenticated" in error_message:
            raise HTTPException(
                status_code=401,
                detail="Invalid Gemini API key. Please check your .env file."
            )

        else:
            raise HTTPException(
                status_code=502,
                detail="Gemini service is temporarily unavailable. Please try again."
            )


# Health check
@app.get("/health")
async def health():
    return {
        "status": "running",
        "ai_service": "Google Gemini",
        "api_key_configured": bool(API_KEY)
    }
