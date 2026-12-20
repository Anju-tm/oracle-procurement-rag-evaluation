import json
import os
from statistics import mean

retriever_k = int(os.getenv("RETRIEVER_K", "3"))
suffix = "" if retriever_k == 3 else f"_k{retriever_k}"
results_path = f"evaluated_results_po_approvals{suffix}.jsonl"

with open(results_path, "r", encoding="utf-8") as file:
    results = [json.loads(line) for line in file]

metrics = [
    "answer_relevancy",
    "faithfulness",
    "context_relevancy",
    "correctness"
]

threshold = 0.7

print("\n================RAG Evaluation Summary ===========\n")

for metric in metrics:
    scores = [result[metric] for result in results]
    average_score = mean(scores)

    passed = sum(score>=threshold for score in scores)
    failed = len(scores)-passed

    pass_rate = passed / len(scores) * 100

    print(metric.replace("_", " ").title())
    print(f"Average Score: {average_score:.2f}")
    print(f"Passed       : {passed}/{len(scores)}")
    print(f"Failed       : {failed}/{len(scores)}")
    print(f"Pass RAte    : {pass_rate:.1f}%")
    print()
