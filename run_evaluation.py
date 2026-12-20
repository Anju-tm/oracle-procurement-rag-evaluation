import argparse
import os
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent


def main() -> None:
    parser = argparse.ArgumentParser(description="Run and score the PO approvals evaluation set.")
    parser.add_argument("--k", type=int, default=3, help="Number of retrieved chunks per question (default: 3)")
    args = parser.parse_args()
    if args.k < 1:
        parser.error("--k must be a positive integer")

    environment = os.environ.copy()
    environment["RETRIEVER_K"] = str(args.k)
    scripts = [
        "versions/v3/eval_runner3.py",
        "versions/v3/eval_all_metrics3_fast.py",
        "versions/v3/evaluation_summary3.py",
        "save_experiment.py",
    ]
    for script in scripts:
        subprocess.run(
            [sys.executable, str(PROJECT_ROOT / script)],
            cwd=PROJECT_ROOT,
            env=environment,
            check=True,
        )


if __name__ == "__main__":
    main()
