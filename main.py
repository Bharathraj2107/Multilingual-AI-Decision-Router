import os
from fastapi import FastAPI, HTTPException, Query, Body
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv, set_key

from app.models import (
    DecisionRequest,
    DecisionResponse,
    EvaluationResponse,
    ThresholdConfig
)
from app.router import LayaDecisionRouter
from app.evaluator import LayaEvaluator
from app.presets import PRESET_TEST_CASES

load_dotenv()

app = FastAPI(
    title="🌍 Multilingual AI Decision Router",
    description="Evaluating Multilingual & Code-Mixed Probabilistic Decision Routing with Laya Engine",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

router_engine = LayaDecisionRouter()
evaluator_engine = LayaEvaluator(router_engine)

static_path = os.path.join(os.path.dirname(__file__), "static")
if not os.path.exists(static_path):
    os.makedirs(static_path, exist_ok=True)
app.mount("/static", StaticFiles(directory=static_path), name="static")

@app.get("/")
def read_root():
    index_file = os.path.join(static_path, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file)
    return {"message": "Multilingual AI Decision Router Backend Active"}

@app.post("/api/route", response_model=DecisionResponse)
def route_query(request: DecisionRequest):
    if not request.text or not request.text.strip():
        raise HTTPException(status_code=400, detail="Query text cannot be empty")
    return router_engine.route(request.text.strip(), custom_threshold=request.threshold)

@app.get("/api/evaluate", response_model=EvaluationResponse)
def run_evaluation(threshold: float = Query(0.85, ge=0.0, le=1.0)):
    return evaluator_engine.evaluate(threshold=threshold)

@app.get("/api/presets")
def get_presets():
    return PRESET_TEST_CASES

@app.get("/api/config")
def get_config():
    load_dotenv(override=True)
    laya_key = os.getenv("LAYA_API_KEY", "").strip()
    openrouter_key = os.getenv("OPENROUTER_API_KEY", "").strip() or os.getenv("QWEN_API_KEY", "").strip()
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    
    active_engine = "Laya Probabilistic Heuristic Engine (Local)"
    has_api_key = False
    provider = "None"
    
    if laya_key and laya_key != "your_laya_api_key_here":
        active_engine = f"Laya API ({os.getenv('LAYA_MODEL', 'laya-decision-v1')})"
        has_api_key = True
        provider = "Laya API"
    elif openrouter_key and openrouter_key != "your_openrouter_api_key_here":
        active_engine = f"OpenRouter ({os.getenv('OPENROUTER_MODEL', 'google/gemini-2.5-flash')})"
        has_api_key = True
        provider = "OpenRouter"
    elif gemini_key and gemini_key != "your_gemini_api_key_here":
        active_engine = f"Direct Gemini ({os.getenv('DEFAULT_MODEL', 'gemini-2.5-flash')})"
        has_api_key = True
        provider = "Gemini API"

    return {
        "threshold": float(os.getenv("DECISION_THRESHOLD", "0.85")),
        "active_engine": active_engine,
        "has_api_key": has_api_key,
        "provider": provider,
        "laya_model": os.getenv("LAYA_MODEL", "laya-decision-v1"),
        "laya_api_url": os.getenv("LAYA_API_URL", "https://api.laya.ai/v1/decision"),
        "openrouter_model": os.getenv("OPENROUTER_MODEL", "google/gemini-2.5-flash"),
        "gemini_model": os.getenv("DEFAULT_MODEL", "gemini-2.5-flash")
    }

@app.post("/api/config")
def update_config(payload: dict = Body(...)):
    env_path = os.path.join(os.path.dirname(__file__), ".env")
    
    if "threshold" in payload:
        val = str(float(payload["threshold"]))
        set_key(env_path, "DECISION_THRESHOLD", val)
    if "laya_api_key" in payload and payload["laya_api_key"].strip():
        set_key(env_path, "LAYA_API_KEY", payload["laya_api_key"].strip())
    if "laya_api_url" in payload and payload["laya_api_url"].strip():
        set_key(env_path, "LAYA_API_URL", payload["laya_api_url"].strip())
    if "laya_model" in payload and payload["laya_model"].strip():
        set_key(env_path, "LAYA_MODEL", payload["laya_model"].strip())
    if "openrouter_api_key" in payload and payload["openrouter_api_key"].strip():
        set_key(env_path, "OPENROUTER_API_KEY", payload["openrouter_api_key"].strip())
    if "openrouter_model" in payload and payload["openrouter_model"].strip():
        set_key(env_path, "OPENROUTER_MODEL", payload["openrouter_model"].strip())
    if "gemini_api_key" in payload and payload["gemini_api_key"].strip():
        set_key(env_path, "GEMINI_API_KEY", payload["gemini_api_key"].strip())

    load_dotenv(override=True)
    return get_config()

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting Multilingual AI Decision Router on http://127.0.0.1:8080")
    uvicorn.run("main:app", host="127.0.0.1", port=8080, reload=True)

