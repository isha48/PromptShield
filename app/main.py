from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
import time
import logging

from app.models import ChatRequest, ChatResponse
from app.detectors.pii_detector import detect_and_mask_pii
from app.detectors.malicious_detector import detect_malicious
from app.detectors.ml_detector import detect_with_ml

# Setup basic logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Secure Chatbot Gateway",
    description="A middleware API to secure AI chatbot systems from malicious inputs, PII, and prompt injections.",
    version="1.0.0"
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def read_index():
    return FileResponse("static/index.html")

# In-memory rate limiting (Bonus Feature)
# A simple dictionary tracking IP address and their last request times.
# In a real-world scenario, Redis would be used.
RATE_LIMIT_STORE = {}
RATE_LIMIT_WINDOW_SEC = 1.0 # 1 request per second per IP

@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    client_ip = request.client.host
    current_time = time.time()
    
    if client_ip in RATE_LIMIT_STORE:
        last_time = RATE_LIMIT_STORE[client_ip]
        if current_time - last_time < RATE_LIMIT_WINDOW_SEC:
            return JSONResponse(
                status_code=429,
                content={"detail": "Rate limit exceeded. Please try again later."}
            )
            
    RATE_LIMIT_STORE[client_ip] = current_time
    response = await call_next(request)
    return response

@app.post("/secure-chat", response_model=ChatResponse)
async def secure_chat(request: ChatRequest):
    query = request.query
    logger.info(f"Received query: {query}")
    
    # 1. Rule-Based Malicious Detection (SQLi, XSS)
    is_malicious = detect_malicious(query)
    if is_malicious:
        logger.warning(f"Blocked Malicious input: {query}")
        return ChatResponse(
            status="blocked",
            reason="Malicious pattern detected (SQLi/XSS/Command Injection).",
            confidence_score=1.0
        )
    
    # 2. ML/Heuristic Detection (Prompt Injection, complex Malicious)
    ml_label, ml_confidence = detect_with_ml(query)
    if ml_label == "prompt_injection":
        logger.warning(f"Blocked/Flagged Prompt Injection: {query}")
        return ChatResponse(
            status="blocked", # Can be 'flagged' based on policy
            reason="Prompt injection attempt detected.",
            confidence_score=ml_confidence
        )
    elif ml_label == "malicious":
        logger.warning(f"Blocked Malicious input (ML): {query}")
        return ChatResponse(
            status="blocked",
            reason="Malicious intent detected by ML model.",
            confidence_score=ml_confidence
        )

    # 3. PII Detection & Sanitization
    sanitized_query, pii_found = detect_and_mask_pii(query)
    if pii_found:
        logger.info(f"Sanitized PII from query.")
        return ChatResponse(
            status="sanitized",
            reason="Personally Identifiable Information (PII) detected and masked.",
            sanitized_query=sanitized_query,
            confidence_score=1.0 # Deterministic regex
        )
        
    # 4. Safe Query
    return ChatResponse(
        status="allowed",
        reason="Query is safe and allowed.",
        confidence_score=ml_confidence # Using the confidence from the ML model's "safe" prediction
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
