import json
import os
from statistics import mean
from pathlib import Path

retriever_k = int(os.getenv("RETRIEVER_K", "3"))
suffix = "" if retriever_k == 3 else f"_k{retriever_k}"
results_path = Path(f"evaluated_results_po_approvals{suffix}.jsonl")
with results_path.open("r", encoding="utf-8") as file:
    results = [json.loads(line) for line in file]

if not results:
    raise ValueError(f"No evaluated results found in {results_path}")

experiment = {
    "experiment": f"procurement_purchase_order_approvals_k{retriever_k}",
    "retriever_k": retriever_k,
    "number_of_test_cases" : len(results),
    "evaluation_scope": "Oracle Fusion Procurement purchase order approval rules and routing",

    "metrics":{
        "answer_relevancy": mean(r["answer_relevancy"] for r in results),
        "faithfulness":mean(r["faithfulness"] for r in results),
        "context_relevancy":mean(r["context_relevancy"] for r in results),
        "correctness":mean(r["correctness"] for r in results),
    }
}

summary_path = Path(f"experiment_procurement_purchase_order_approvals{suffix}.jsonl")
with summary_path.open("w", encoding="utf-8") as file:
    json.dump(experiment, file, indent=4)

print(f"Experiment saved to {summary_path}")
