import os
import re
import json
import time
import math
import httpx
from typing import Dict, Tuple, Optional
from dotenv import load_dotenv
from app.models import DecisionResponse, RouteActionEnum, CategoryEnum

load_dotenv()

CATEGORIES = [
    CategoryEnum.BILLING.value,
    CategoryEnum.TECHNICAL_SUPPORT.value,
    CategoryEnum.ACCOUNT.value,
    CategoryEnum.SHIPPING.value,
    CategoryEnum.CANCELLATION.value,
    CategoryEnum.OTHER.value,
]

WORKFLOW_MAP = {
    CategoryEnum.BILLING.value: "Billing Automated Refund & Invoice Workflow",
    CategoryEnum.TECHNICAL_SUPPORT.value: "Technical Support Diagnostics & Ticket Router",
    CategoryEnum.ACCOUNT.value: "Account Security & Authentication Workflow",
    CategoryEnum.SHIPPING.value: "Logistics & Order Tracking System",
    CategoryEnum.CANCELLATION.value: "Subscription Cancellation & Retention Workflow",
    CategoryEnum.OTHER.value: "General Customer Support Queue",
}

class LayaDecisionRouter:
    def __init__(self, default_threshold: float = 0.85):
        self.default_threshold = default_threshold

    def route(self, text: str, custom_threshold: Optional[float] = None) -> DecisionResponse:
        start_time = time.time()
        load_dotenv(override=True)
        threshold = custom_threshold if custom_threshold is not None else float(os.getenv("DECISION_THRESHOLD", str(self.default_threshold)))

        laya_key = os.getenv("LAYA_API_KEY", "").strip()
        openrouter_key = os.getenv("OPENROUTER_API_KEY", "").strip() or os.getenv("QWEN_API_KEY", "").strip()
        gemini_key = os.getenv("GEMINI_API_KEY", "").strip()

        # 1. Try Laya API if key present
        if laya_key and laya_key != "your_laya_api_key_here":
            try:
                res = self._route_with_laya_api(text, threshold, laya_key)
                res.execution_time_ms = round((time.time() - start_time) * 1000, 2)
                return res
            except Exception as e:
                print(f"[LayaRouter] Laya API error: {e}. Falling back to OpenRouter/Gemini/Heuristic...")

        # 2. Try OpenRouter API if key present
        if openrouter_key and openrouter_key != "your_openrouter_api_key_here":
            try:
                res = self._route_with_openrouter(text, threshold, openrouter_key)
                res.execution_time_ms = round((time.time() - start_time) * 1000, 2)
                return res
            except Exception as e:
                print(f"[LayaRouter] OpenRouter API error: {e}. Falling back...")

        # 3. Try direct Gemini API if key present
        if gemini_key and gemini_key != "your_gemini_api_key_here":
            try:
                res = self._route_with_gemini(text, threshold, gemini_key)
                res.execution_time_ms = round((time.time() - start_time) * 1000, 2)
                return res
            except Exception as e:
                print(f"[LayaRouter] Gemini API error: {e}. Falling back...")

        # 4. Fallback to Laya Heuristic probabilistic engine
        res = self._route_with_heuristic(text, threshold)
        res.execution_time_ms = round((time.time() - start_time) * 1000, 2)
        return res

    def _route_with_laya_api(self, text: str, threshold: float, api_key: str) -> DecisionResponse:
        api_url = os.getenv("LAYA_API_URL", "https://api.laya.ai/v1/decision").strip()
        model_name = os.getenv("LAYA_MODEL", "laya-decision-v1").strip()

        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": model_name,
            "query": text,
            "categories": CATEGORIES,
            "threshold": threshold
        }

        with httpx.Client(timeout=15.0) as client:
            resp = client.post(api_url, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()

            probs = data.get("probabilities", {})
            normalized_probs = {}
            for c in CATEGORIES:
                normalized_probs[c] = float(probs.get(c, 0.01))
            
            total_p = sum(normalized_probs.values()) or 1.0
            normalized_probs = {k: round(v / total_p, 4) for k, v in normalized_probs.items()}

            top_cat = data.get("top_category") or max(normalized_probs, key=normalized_probs.get)
            confidence = normalized_probs[top_cat]

            action = RouteActionEnum.AUTO_ROUTE if confidence >= threshold else RouteActionEnum.LLM_CLARIFICATION
            workflow = WORKFLOW_MAP.get(top_cat, "General Support") if action == RouteActionEnum.AUTO_ROUTE else "LLM Clarification Route"

            return DecisionResponse(
                input_text=text,
                detected_language=data.get("detected_language", "Detected Language"),
                is_code_mixed=bool(data.get("is_code_mixed", False)),
                code_mix_details=data.get("code_mix_details"),
                probabilities=normalized_probs,
                top_category=top_cat,
                confidence=confidence,
                threshold_used=threshold,
                action=action,
                destination_workflow=workflow,
                clarification_question=data.get("clarification_question") if action == RouteActionEnum.LLM_CLARIFICATION else None,
                rationale=data.get("rationale", "Laya API probabilistic decision classification."),
                execution_time_ms=0,
                engine_used=f"laya-api ({model_name})"
            )

    def _route_with_openrouter(self, text: str, threshold: float, api_key: str) -> DecisionResponse:
        model_name = os.getenv("OPENROUTER_MODEL", "google/gemini-2.5-flash").strip()
        
        prompt = f"""
You are the Laya Multilingual AI Decision Router model.
Analyze the user query:
"{text}"

Categories:
1. Billing
2. Technical Support
3. Account
4. Shipping
5. Cancellation
6. Other

Instructions:
1. Identify detected language (e.g. English, Hindi, Kannada, Tamil, Telugu, Hinglish, Kanglish, Tanglish, Teluglish).
2. Is code-mixing used (mixing Indian regional words with English)?
3. Estimate probabilities for EVERY category (floats between 0.0 and 1.0, summing to 1.0).
4. Identify top category and confidence level.
5. Provide a short 1-sentence rationale.
6. Provide a clarification question if confidence is low.

Return ONLY JSON:
{{
  "detected_language": "Language name",
  "is_code_mixed": true,
  "code_mix_details": "Details",
  "probabilities": {{
    "Billing": 0.88,
    "Technical Support": 0.05,
    "Account": 0.04,
    "Shipping": 0.01,
    "Cancellation": 0.01,
    "Other": 0.01
  }},
  "rationale": "Reasoning",
  "clarification_question": "Clarification if needed"
}}
"""

        headers = {
            "Authorization": f"Bearer {api_key}",
            "HTTP-Referer": "https://laya-decision.local",
            "X-Title": "Laya AI Decision Router",
            "Content-Type": "application/json"
        }

        payload = {
            "model": model_name,
            "messages": [
                {"role": "system", "content": "You are a precise multilingual classifier JSON output model."},
                {"role": "user", "content": prompt}
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0.1
        }

        with httpx.Client(timeout=15.0) as client:
            resp = client.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload)
            resp.raise_for_status()
            result = resp.json()
            content_str = result["choices"][0]["message"]["content"]
            
            clean_json = re.sub(r'```json\s*|\s*```', '', content_str).strip()
            data = json.loads(clean_json)

            probs = data.get("probabilities", {})
            normalized_probs = {}
            for c in CATEGORIES:
                normalized_probs[c] = float(probs.get(c, 0.01))
            
            total_p = sum(normalized_probs.values()) or 1.0
            normalized_probs = {k: round(v / total_p, 4) for k, v in normalized_probs.items()}

            top_cat = max(normalized_probs, key=normalized_probs.get)
            confidence = normalized_probs[top_cat]

            action = RouteActionEnum.AUTO_ROUTE if confidence >= threshold else RouteActionEnum.LLM_CLARIFICATION
            workflow = WORKFLOW_MAP.get(top_cat, "General Support") if action == RouteActionEnum.AUTO_ROUTE else "LLM Clarification Route"

            return DecisionResponse(
                input_text=text,
                detected_language=data.get("detected_language", "Unknown"),
                is_code_mixed=bool(data.get("is_code_mixed", False)),
                code_mix_details=data.get("code_mix_details"),
                probabilities=normalized_probs,
                top_category=top_cat,
                confidence=confidence,
                threshold_used=threshold,
                action=action,
                destination_workflow=workflow,
                clarification_question=data.get("clarification_question") if action == RouteActionEnum.LLM_CLARIFICATION else None,
                rationale=data.get("rationale", "OpenRouter model probabilistic classification."),
                execution_time_ms=0,
                engine_used=f"openrouter ({model_name})"
            )

    def _route_with_gemini(self, text: str, threshold: float, api_key: str) -> DecisionResponse:
        from google import genai
        from google.genai import types

        model_name = os.getenv("DEFAULT_MODEL", "gemini-2.5-flash")
        client = genai.Client(api_key=api_key)

        prompt = f"""
Analyze the user query: "{text}"
Categories: Billing, Technical Support, Account, Shipping, Cancellation, Other.

Return JSON:
{{
  "detected_language": "Language name",
  "is_code_mixed": true/false,
  "code_mix_details": "Details",
  "probabilities": {{
    "Billing": 0.88,
    "Technical Support": 0.05,
    "Account": 0.04,
    "Shipping": 0.01,
    "Cancellation": 0.01,
    "Other": 0.01
  }},
  "rationale": "Reasoning",
  "clarification_question": "Clarification if needed"
}}
"""
        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.1,
            ),
        )

        data = json.loads(response.text)
        probs = data.get("probabilities", {})
        
        normalized_probs = {}
        for c in CATEGORIES:
            normalized_probs[c] = float(probs.get(c, 0.01))
        
        total_p = sum(normalized_probs.values()) or 1.0
        normalized_probs = {k: round(v / total_p, 4) for k, v in normalized_probs.items()}

        top_cat = max(normalized_probs, key=normalized_probs.get)
        confidence = normalized_probs[top_cat]

        action = RouteActionEnum.AUTO_ROUTE if confidence >= threshold else RouteActionEnum.LLM_CLARIFICATION
        workflow = WORKFLOW_MAP.get(top_cat, "General Support") if action == RouteActionEnum.AUTO_ROUTE else "LLM Clarification Route"

        return DecisionResponse(
            input_text=text,
            detected_language=data.get("detected_language", "Unknown"),
            is_code_mixed=bool(data.get("is_code_mixed", False)),
            code_mix_details=data.get("code_mix_details"),
            probabilities=normalized_probs,
            top_category=top_cat,
            confidence=confidence,
            threshold_used=threshold,
            action=action,
            destination_workflow=workflow,
            clarification_question=data.get("clarification_question") if action == RouteActionEnum.LLM_CLARIFICATION else None,
            rationale=data.get("rationale", "Gemini live probabilistic classification."),
            execution_time_ms=0,
            engine_used="gemini-live"
        )

    def _route_with_heuristic(self, text: str, threshold: float) -> DecisionResponse:
        detected_lang, is_code_mixed, mix_details = self._detect_language(text)
        
        logits = {c: 0.2 for c in CATEGORIES}
        clean_text = text.lower()
        
        billing_kw = [
            "charged", "charge", "twice", "double", "money", "payment", "subscription", "refund", "invoice", "receipt",
            "bill", "amount", "deduct", "deducted", "pay", "paid", "transaction", "bank", "credit card", "price",
            "पैसे", "शुल्क", "चार्ज", "सब्सक्रिप्शन", "कट गए", "भुगतान", "पैसे कट", "दो बार", "पेमेंट",
            "deduct ho gaya", "two times", "dobara", "paisey", "katt gaye", "paisa", "rupees", "double charge",
            "ಸಬ್ಸ್ಕ್ರಿಪ್ಶನ್", "ಹಣ", "ಕಡಿತಗೊಳಿಸಲಾಗಿದೆ", "ಎರಡು ಬಾರಿ", "ದುಡ್ಡು", "ಪಾವತಿ",
            "two times amount", "amount deduct", "aagide", "duddu",
            "சந்தா", "கட்டணம்", "வசூலிக்கப்பட்டது", "இரண்டு முறை", "பணம்", "billing-la", "double charge", "pannitaanga",
            "సబ్‌స్క్రిప్షన్", "ఛార్జ్", "రెండుసార్లు", "డబ్బులు", "చెల్లింపు", "double charge padindi", "amount cut"
        ]
        
        tech_kw = [
            "crash", "crashes", "bug", "error", "freeze", "freezes", "issue", "upload", "broken", "loading",
            "slow", "connection", "server", "app", "not working", "fails", "failed", "glitch",
            "क्रैश", "ऐप", "फोटो", "अपलोड", "खराब", "काम नहीं", "धीमा", "एरर",
            "crash ho gaya", "freeze hota hai", "kam nahi kar raha", "open nahi ho raha", "problem aa raha",
            "ಅಪ್ಲಿಕೇಶನ್", "ಕ್ರ್ಯಾಶ್", "ಚಿತ್ರವನ್ನು", "ಅಪ್ಲೋಡ್", "ತೊಂದರೆ", "ಕೆಲಸ ಮಾಡುತ್ತಿಲ್ಲ", "crash aagta ide", "aagtilla",
            "செயலி", "செயலிழக்கிறது", "பதிவேற்ற", "பிரச்சனை", "வேலை செய்யவில்லை", "app open aagala", "work aagala",
            "యాప్", "క్రాష్", "అప్‌లోడ్", "పనిచేయడం లేదు", "సమస్య", "app crash aindi", "work kavadam ledu"
        ]
        
        account_kw = [
            "password", "reset", "login", "log in", "email", "account", "profile", "otp", "verify", "authentication",
            "sign in", "user id", "forgot", "lock",
            "पासवर्ड", "ईमेल", "रीसेट", "लॉगिन", "भूल गया", "खाता", "bhool gaya", "login nahi", "otp issue",
            "ಪಾಸ್‌ವರ್ಡ್", "ಇಮೇಲ್", "ಮರುಹೊಂದಿಸಲು", "ಖಾತೆ", "ಮರೆತಿದ್ದರೆ", "maratu hogide",
            "கடவுச்சொல்", "மறந்துவிட்டேன்", "கணக்கு", "மின்னஞ்சல்", "password reset panna",
            "పాస్‌వర్డ్", "మరిచిపోయాను", "ఖాతా", "ఈమెయిల్", "password marchipoya"
        ]
        
        shipping_kw = [
            "shipping", "shipment", "package", "order", "delivery", "tracking", "courier", "delayed", "where is my",
            "ऑर्डर", "पार्सल", "ट्रैकिंग", "देरी", "डिलीवरी", "deliver nahi hua", "live tracking",
            "ಆರ್ಡರ್", "ಡೆಲಿವರಿ", "ಟ್ರ್ಯಾಕಿಂಗ್", "ವಿಳಂಬ", "ಎಲ್ಲಿದೆ", "delivery yavaga",
            "ஆர்டர்", "பார்சல்", "டிராக்கிங்", "தாமதம்", "எங்கே", "parcel eppo varum",
            "ఆర్డర్", "పార్శిల్", "ట్రాకింగ్", "ఆలస్యం", "ఎక్కడ", "order ekkada"
        ]
        
        canc_kw = [
            "cancel", "cancellation", "membership", "terminate", "unsubscribe", "stop", "close account",
            "रद्द", "सदस्यता", "बंद", "कैंसल", "cancel kar do",
            "ರದ್ದುಗೊಳಿಸಲು", "ಸದಸ್ಯತ್ವ", "ಕ್ಯಾನ್ಸಲ್", "cancel madbeku",
            "ரத்து", "உறுப்பினர்", "cancel pannanum",
            "రద్దు", "సభ్యత్వం", "cancel cheyali"
        ]
        
        for kw in billing_kw:
            if kw in clean_text:
                logits[CategoryEnum.BILLING.value] += 1.8
        for kw in tech_kw:
            if kw in clean_text:
                logits[CategoryEnum.TECHNICAL_SUPPORT.value] += 1.8
        for kw in account_kw:
            if kw in clean_text:
                logits[CategoryEnum.ACCOUNT.value] += 1.8
        for kw in shipping_kw:
            if kw in clean_text:
                logits[CategoryEnum.SHIPPING.value] += 1.8
        for kw in canc_kw:
            if kw in clean_text:
                logits[CategoryEnum.CANCELLATION.value] += 1.8

        words = clean_text.split()
        if len(words) <= 4 and max(logits.values()) <= 0.5:
            logits[CategoryEnum.OTHER.value] += 1.5

        exp_logits = {k: math.exp(v) for k, v in logits.items()}
        sum_exp = sum(exp_logits.values())
        probabilities = {k: round(exp_logits[k] / sum_exp, 4) for k in CATEGORIES}

        top_cat = max(probabilities, key=probabilities.get)
        confidence = probabilities[top_cat]

        action = RouteActionEnum.AUTO_ROUTE if confidence >= threshold else RouteActionEnum.LLM_CLARIFICATION
        workflow = WORKFLOW_MAP.get(top_cat, "General Support Queue") if action == RouteActionEnum.AUTO_ROUTE else "LLM Clarification Request"

        rationale = f"Categorized as {top_cat} with {confidence*100:.1f}% probabilistic confidence based on multi-lingual n-gram feature activation."
        
        clarification = None
        if action == RouteActionEnum.LLM_CLARIFICATION:
            clarification = self._generate_clarification_prompt(detected_lang, text)

        return DecisionResponse(
            input_text=text,
            detected_language=detected_lang,
            is_code_mixed=is_code_mixed,
            code_mix_details=mix_details,
            probabilities=probabilities,
            top_category=top_cat,
            confidence=confidence,
            threshold_used=threshold,
            action=action,
            destination_workflow=workflow,
            clarification_question=clarification,
            rationale=rationale,
            execution_time_ms=0,
            engine_used="laya-heuristic"
        )

    def _detect_language(self, text: str) -> Tuple[str, bool, Optional[str]]:
        devanagari = len(re.findall(r'[\u0900-\u097F]', text))
        kannada = len(re.findall(r'[\u0C80-\u0CFF]', text))
        tamil = len(re.findall(r'[\u0B80-\u0BFF]', text))
        telugu = len(re.findall(r'[\u0C00-\u0C7F]', text))
        latin = len(re.findall(r'[a-zA-Z]', text))

        clean = text.lower()
        hinglish_words = ["mere", "ka", "gaya", "ho", "nahi", "kar", "hai", "raha", "par", "ko", "kya", "bhi", "hu"]
        kanglish_words = ["nanna", "ge", "aagide", "ide", "madu", "aagtilla", "ukki", "alla", "madi", "yavaga", "ittua"]
        tanglish_words = ["ennudaiya", "la", "pannitaanga", "panna", "mudiyala", "aagala", "varum", "seri"]
        teluglish_words = ["naa", "ki", "aindi", "bro", "avvatledu", "cheyali", "ledu", "kavadampadindi"]

        is_hinglish = any(w in clean.split() for w in hinglish_words)
        is_kanglish = any(w in clean.split() for w in kanglish_words)
        is_tanglish = any(w in clean.split() for w in tanglish_words)
        is_teluglish = any(w in clean.split() for w in teluglish_words)

        if devanagari > 3:
            return ("Hindi 🇮🇳", False, None)
        elif kannada > 3:
            return ("Kannada 🇮🇳", False, None)
        elif tamil > 3:
            return ("Tamil 🇮🇳", False, None)
        elif telugu > 3:
            return ("Telugu 🇮🇳", False, None)
        elif latin > 0 and is_hinglish:
            return ("Hinglish (Hindi + English) 🔀", True, "Hindi vocabulary in Latin script")
        elif latin > 0 and is_kanglish:
            return ("Kanglish (Kannada + English) 🔀", True, "Kannada vocabulary in Latin script")
        elif latin > 0 and is_tanglish:
            return ("Tanglish (Tamil + English) 🔀", True, "Tamil vocabulary in Latin script")
        elif latin > 0 and is_teluglish:
            return ("Teluglish (Telugu + English) 🔀", True, "Telugu vocabulary in Latin script")
        elif latin > 0:
            return ("English 🇬🇧", False, None)
        
        return ("Multilingual / Mixed", True, "Mixed script elements")

    def _generate_clarification_prompt(self, lang: str, text: str) -> str:
        if "Hindi" in lang or "Hinglish" in lang:
            return "क्या आप कृपया अपनी समस्या के बारे में थोड़ा और विस्तार से बता सकते हैं (जैसे बिलिंग, तकनीकी सहायता, या अकाउंट)? / Could you please specify if your query relates to billing, technical support, or your account?"
        elif "Kannada" in lang or "Kanglish" in lang:
            return "ದಯವಿಟ್ಟು ನಿಮ್ಮ ಸಮಸ್ಯೆಯ ವಿವರಗಳನ್ನು (ಉದಾ. ಬಿಲ್ಲಿಂಗ್, ತಾಂತ್ರಿಕ ಬೆಂಬಲ, ಅಥವಾ ಖಾತೆ) ಸ್ಪಷ್ಟಪಡಿಸಬಹುದೇ? / Could you clarify if this is regarding billing or technical issues?"
        elif "Tamil" in lang or "Tanglish" in lang:
            return "தயவுசெய்து உங்கள் கேள்வி பில்லிங், தொழில்நுட்ப உதவி அல்லது கணக்கு பற்றியதா என தெளிவுபடுத்த முடியுமா?"
        elif "Telugu" in lang or "Teluglish" in lang:
            return "దయచేసి మీ సమస్య బిల్లింగ్, సాంకేతిక సహాయం లేదా ఖాతాకు సంబంధించినదా అని స్పష్టం చేయగలరా?"
        return "Could you please provide a few more details so we can route your query to the correct department (e.g. Billing, Technical Support, Account, Shipping)?"
