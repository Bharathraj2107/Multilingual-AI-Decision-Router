from pydantic import BaseModel, Field
from typing import Dict, List, Optional
from enum import Enum

class CategoryEnum(str, Enum):
    BILLING = "Billing"
    TECHNICAL_SUPPORT = "Technical Support"
    ACCOUNT = "Account"
    SHIPPING = "Shipping"
    CANCELLATION = "Cancellation"
    OTHER = "Other"

class RouteActionEnum(str, Enum):
    AUTO_ROUTE = "AUTO_ROUTE"
    LLM_CLARIFICATION = "LLM_CLARIFICATION"

class DecisionRequest(BaseModel):
    text: str = Field(..., description="User input in any language or code-mixed format")
    threshold: Optional[float] = Field(None, description="Optional custom threshold (overrides server config)")

class DecisionResponse(BaseModel):
    input_text: str
    detected_language: str
    is_code_mixed: bool
    code_mix_details: Optional[str] = None
    probabilities: Dict[str, float]
    top_category: str
    confidence: float
    threshold_used: float
    action: RouteActionEnum
    destination_workflow: str
    clarification_question: Optional[str] = None
    rationale: str
    execution_time_ms: float
    engine_used: str  # "gemini-live" or "laya-heuristic"

class BenchmarkItem(BaseModel):
    id: str
    language: str  # e.g., "English", "Hindi", "Kannada", "Tamil", "Telugu", "Hinglish", "Kanglish", etc.
    language_code: str
    flag: str
    input_text: str
    expected_category: str
    is_code_mixed: bool = False

class EvaluationResultItem(BaseModel):
    item_id: str
    language: str
    flag: str
    input_text: str
    expected_category: str
    predicted_category: str
    probabilities: Dict[str, float]
    confidence: float
    is_correct: bool
    action: str
    is_code_mixed: bool
    execution_time_ms: float

class LanguageBenchmarkSummary(BaseModel):
    language: str
    flag: str
    total_samples: int
    correct_samples: int
    accuracy: float
    mean_probability: float
    auto_route_count: int
    clarification_count: int
    avg_latency_ms: float

class EvaluationResponse(BaseModel):
    overall_accuracy: float
    total_samples: int
    correct_samples: int
    mean_confidence: float
    threshold_used: float
    auto_route_rate: float
    by_language: List[LanguageBenchmarkSummary]
    detailed_results: List[EvaluationResultItem]
    execution_time_total_ms: float
    engine_used: str

class ThresholdConfig(BaseModel):
    threshold: float = Field(..., ge=0.0, le=1.0)
