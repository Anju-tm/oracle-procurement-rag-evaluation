import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from RAG1.agent import ask

dataset_path = ROOT / "eval_dataset.jsonl"
retriever_k = int(os.getenv("RETRIEVER_K", "3"))
suffix = "" if retriever_k == 3 else f"_k{retriever_k}"
output_path = ROOT / f"results_po_approvals{suffix}.jsonl"
test_cases = [json.loads(line) for line in dataset_path.read_text(encoding="utf-8").splitlines() if line.strip()]
if not test_cases:
    raise ValueError(f"No evaluation cases found in {dataset_path}")
results = []
print(f"Running {len(test_cases)} test cases with retriever k={retriever_k}")
for i, test_case in enumerate(test_cases, start=1):
    question = test_case["question"]
    print(f"\nQuestion {i}/{len(test_cases)}: {question}")
    rag_result = ask(question)
    result = {"question": question, "expected_answer": test_case["expected_answer"], "actual_answer": rag_result["answer"], "context": rag_result["context"], "sources": rag_result["sources"]}
    results.append(result)
    print(f"Answer: {rag_result['answer']}")
with output_path.open("w", encoding="utf-8") as file:
    for result in results:
        file.write(json.dumps(result, ensure_ascii=False) + "\n")
print(f"\nSaved {len(results)} results to {output_path}")
