import io
import os
import json
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel
from groq import Groq
from dotenv import load_dotenv
load_dotenv()

app = FastAPI(title="Voice AI")

# --- Mount static files (frontend) ---
app.mount("/static", StaticFiles(directory="static"), name="static")

# --- Groq client (free LLM API) ---
# client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# --- Request/Response models ---
class ChatRequest(BaseModel):
    message: str
    history: list = []
    system_prompt: str = "You are a helpful, friendly voice assistant. Keep responses concise and conversational — ideally 1-3 sentences unless more detail is needed."

class TTSRequest(BaseModel):
    text: str
    voice: str = "alloy"  # OpenAI-compatible voice names

# --- Routes ---
@app.get("/")
async def root():
    return FileResponse("static/index.html")

@app.post("/chat")
async def chat(req: ChatRequest):
    """Send a message and get an AI response."""
    try:
        messages = []
        
        # Add conversation history
        for msg in req.history[-10:]:  # Keep last 10 turns
            messages.append(msg)
        
        # Add current user message
        messages.append({"role": "user", "content": req.message})
        
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",  # Free fast model on Groq
            messages=[
                {"role": "system", "content": req.system_prompt},
                *messages
            ],
            max_tokens=300,
            temperature=0.7,
        )
        
        reply = response.choices[0].message.content
        return {"reply": reply, "status": "ok"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/tts")
async def text_to_speech(req: TTSRequest):
    """Convert text to speech using a free TTS provider."""
    try:
        # Using Kokoro TTS via Hugging Face Inference API (free)
        # Falls back to browser TTS if this fails
        hf_token = os.environ.get("HF_TOKEN", "")
        
        if not hf_token:
            return {"error": "No HF_TOKEN set, use browser TTS", "fallback": True}
        
        async with httpx.AsyncClient(timeout=30) as client_http:
            response = await client_http.post(
                "https://api-inference.huggingface.co/models/hexgrad/Kokoro-82M",
                headers={"Authorization": f"Bearer {hf_token}"},
                json={"inputs": req.text[:500]},  # Limit length
            )
            
            if response.status_code == 200:
                audio_bytes = response.content
                return StreamingResponse(
                    io.BytesIO(audio_bytes),
                    media_type="audio/flac",
                    headers={"Content-Disposition": "inline; filename=speech.flac"}
                )
            else:
                return {"error": "TTS failed", "fallback": True}
    
    except Exception as e:
        return {"error": str(e), "fallback": True}


@app.get("/health")
async def health():
    return {"status": "healthy"}
