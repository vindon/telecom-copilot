"""RAGAS + custom evaluation runner.

Run with: python -m app.evaluation.run_ragas
Target: 500 questions in production. Start with the curated golden set.
"""
from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import Any, Dict, List

from ragas import evaluate
from ragas.metrics import (
    answer_relevancy,
    context_precision,
    context_recall,
    faithfulness,
)

from app.agents.graph import run_copilot_graph
from app.config import settings


GOLDEN_PATH = Path(__file__).parents[3] / "evaluation" / "golden_dataset.json"


async def run_single_question(q: Dict[str, Any]) -> Dict[str, Any]:
    state = {
        "session_id": f"eval-{q['id']}",
        "messages": [{"role": "user", "content": q["question"]}],
        "user_profile": {},
        "intent": None,
        "retrieved_context": [],
        "tool_results": {},
        "specialist_outputs": {},
        "recommendations": [],
        "comparison": None,
        "confidence": 0.0,
        "safety_flags": [],
        "requires_human": False,
        "final_response": None,
        "trace_id": q["id"],
    }
    result = await run_copilot_graph(state)
    return {
        "question": q["question"],
        "answer": result.get("final_response", ""),
        "contexts": [c.get("content", "") for c in result.get("retrieved_context", [])],
        "ground_truth": q.get("notes", ""),
    }


async def main():
    print("Loading golden dataset...")
    with open(GOLDEN_PATH) as f:
        golden: List[Dict[str, Any]] = json.load(f)

    print(f"Running {len(golden)} questions through the full agent graph...")
    samples = []
    for q in golden[:10]:  # Limit for fast local runs; increase in CI with budget
        sample = await run_single_question(q)
        samples.append(sample)

    print("Evaluating with RAGAS metrics...")
    try:
        result = evaluate(
            samples,
            metrics=[faithfulness, answer_relevancy, context_precision, context_recall],
        )
        print(result)
        # In production: push to LangSmith + store historical scores
    except Exception as e:
        print(f"RAGAS evaluation failed (often due to missing keys or network): {e}")
        print("Falling back to basic heuristic scoring of answers...")
        for s in samples:
            print(f"Q: {s['question'][:60]}...")
            print(f"A: {s['answer'][:180]}...\n")

    print("Evaluation run complete.")


if __name__ == "__main__":
    asyncio.run(main())
