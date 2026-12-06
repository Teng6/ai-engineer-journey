from fastapi import FastAPI
from pydantic import BaseModel
from AskMyDocs.pipeline import search, build_message, gemini_with_retry, format_sources, SYSTEM_PROMPT
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return { "message": "Ask My Docs is running"}

class AskRequest(BaseModel):
    question: str


@app.post("/ask")
def ask_route(request: AskRequest):
    chunks = search(request.question)
    message = build_message(request.question, chunks)
    result = gemini_with_retry(SYSTEM_PROMPT, message)
    
    if "not in your notes" in result.lower():
        chunks = []

    return {
        "answer": result,
        "sources": chunks
    }

