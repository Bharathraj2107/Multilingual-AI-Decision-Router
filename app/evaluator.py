import time
from typing import List, Dict
from app.models import (
    BenchmarkItem,
    EvaluationResponse,
    EvaluationResultItem,
    LanguageBenchmarkSummary,
    RouteActionEnum
)
from app.presets import PRESET_TEST_CASES
from app.router import LayaDecisionRouter

class LayaEvaluator:
    def __init__(self, router: LayaDecisionRouter):
        self.router = router

    def evaluate(self, threshold: float = 0.85, test_cases: List[BenchmarkItem] = None) -> EvaluationResponse:
        start_time = time.time()
        cases = test_cases if test_cases is not None else PRESET_TEST_CASES
        
        detailed_results: List[EvaluationResultItem] = []
        lang_groups: Dict[str, Dict] = {}

        total_samples = len(cases)
        correct_count = 0
        total_confidence = 0.0
        auto_route_count = 0
        engine_name = "laya-heuristic"

        for case in cases:
            res = self.router.route(case.input_text, custom_threshold=threshold)
            engine_name = res.engine_used

            is_correct = (res.top_category.lower() == case.expected_category.lower())
            if is_correct:
                correct_count += 1
            
            total_confidence += res.confidence
            if res.action == RouteActionEnum.AUTO_ROUTE:
                auto_route_count += 1

            # Detailed item
            detailed_item = EvaluationResultItem(
                item_id=case.id,
                language=case.language,
                flag=case.flag,
                input_text=case.input_text,
                expected_category=case.expected_category,
                predicted_category=res.top_category,
                probabilities=res.probabilities,
                confidence=res.confidence,
                is_correct=is_correct,
                action=res.action.value,
                is_code_mixed=case.is_code_mixed,
                execution_time_ms=res.execution_time_ms
            )
            detailed_results.append(detailed_item)

            # Language grouping
            lang_key = case.language
            if lang_key not in lang_groups:
                lang_groups[lang_key] = {
                    "flag": case.flag,
                    "total": 0,
                    "correct": 0,
                    "conf_sum": 0.0,
                    "auto_route": 0,
                    "clarification": 0,
                    "latency_sum": 0.0
                }
            
            grp = lang_groups[lang_key]
            grp["total"] += 1
            if is_correct:
                grp["correct"] += 1
            grp["conf_sum"] += res.confidence
            grp["latency_sum"] += res.execution_time_ms
            if res.action == RouteActionEnum.AUTO_ROUTE:
                grp["auto_route"] += 1
            else:
                grp["clarification"] += 1

        by_language_summaries: List[LanguageBenchmarkSummary] = []
        for lang_name, data in lang_groups.items():
            tot = data["total"]
            accuracy = round((data["correct"] / tot) * 100, 1) if tot > 0 else 0.0
            mean_prob = round(data["conf_sum"] / tot, 4) if tot > 0 else 0.0
            avg_lat = round(data["latency_sum"] / tot, 2) if tot > 0 else 0.0
            
            by_language_summaries.append(LanguageBenchmarkSummary(
                language=lang_name,
                flag=data["flag"],
                total_samples=tot,
                correct_samples=data["correct"],
                accuracy=accuracy,
                mean_probability=mean_prob,
                auto_route_count=data["auto_route"],
                clarification_count=data["clarification"],
                avg_latency_ms=avg_lat
            ))

        total_duration = round((time.time() - start_time) * 1000, 2)
        overall_acc = round((correct_count / total_samples) * 100, 1) if total_samples > 0 else 0.0
        mean_conf = round(total_confidence / total_samples, 4) if total_samples > 0 else 0.0
        auto_route_rate = round((auto_route_count / total_samples) * 100, 1) if total_samples > 0 else 0.0

        return EvaluationResponse(
            overall_accuracy=overall_acc,
            total_samples=total_samples,
            correct_samples=correct_count,
            mean_confidence=mean_conf,
            threshold_used=threshold,
            auto_route_rate=auto_route_rate,
            by_language=by_language_summaries,
            detailed_results=detailed_results,
            execution_time_total_ms=total_duration,
            engine_used=engine_name
        )
