"""Root-level evaluation entrypoint delegating to backend.evaluation.evaluate."""

from backend.evaluation.evaluate import run_evaluation

if __name__ == "__main__":
    report = run_evaluation()
    print(
        f"TrustCart Evaluation ({report.total_questions} questions):\n"
        f"  Groundedness Score:      {report.groundedness_score}%\n"
        f"  Answer Helpfulness:      {report.answer_helpfulness}%\n"
        f"  Refusal Accuracy:        {report.refusal_accuracy}%\n"
        f"  Hallucinated Price Count:{report.hallucinated_price_count}\n"
        f"  Avg Response Latency:    {report.avg_response_latency_ms} ms\n"
        f"  Avg Tokens / Query:      {report.avg_tokens_per_query}"
    )
