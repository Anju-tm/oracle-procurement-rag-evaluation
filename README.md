# Oracle Fusion Cloud Procurement Purchase Order Approvals RAG & Evaluation System

A Retrieval-Augmented Generation (RAG) application that answers questions using the **Purchase Order and Purchasing Document Approvals** section of Oracle's official *Oracle Fusion Cloud Procurement — Implementing Procurement (26D)* guide, then evaluates response quality with DeepEval. This is a learning/demo project; it is not connected to an Oracle Fusion tenant and does not change enterprise configuration.

## What it does

1. Extracts page-aware text from the Oracle implementation guide.
2. Splits text into overlapping chunks and creates OpenAI embeddings.
3. Retrieves the configured number of most relevant chunks for a question (default `k=3`).
4. Uses a LangChain agent to generate a concise answer from retrieved evidence.
5. Runs 20 purchase order approvals questions and scores answer relevancy, faithfulness, context relevancy, and correctness.
6. Compares runs at different `k` values in a Streamlit dashboard.

## Architecture

```mermaid
flowchart TD
  PDF[Oracle PO Approvals excerpt, pages 282-338] --> Reader[PyMuPDF page extraction]
  Reader --> Split[Recursive text chunking]
  Split --> Embeddings[OpenAI embeddings]
  Embeddings --> Store[In-memory vector store]
  Question[User question] --> Retriever[Similarity search top 3]
  Store --> Retriever
  Retriever --> Agent[LangChain agent + GPT-4o-mini]
  Agent --> Answer[Grounded answer + retrieved evidence]
  Dataset[20 PO approvals questions] --> Runner[Evaluation runner]
  Answer --> Runner
  Runner --> DeepEval[Answer relevancy / faithfulness / context relevancy / correctness]
  DeepEval --> Dashboard[Streamlit experiment dashboard]
```

## Baby steps: implement from zero

### Step 1 — Prerequisites
- Python 3.12+
- `uv` package manager
- An OpenAI API key with API access/credits

Check versions:
```bash
python3 --version
uv --version
```

### Step 2 — Set up the project
Clone the repository, open a terminal in the project root, then run:
```bash
uv sync
cp .env.example .env
```
Open `.env` in an editor and replace the placeholder with your own key:
```env
OPENAI_API_KEY=your_real_key_here
```
Never commit `.env` or paste your key into screenshots or source code.

### Step 3 — Add the Oracle source PDF
The active project source is the 57-page purchase order approvals excerpt from pages 282-338 of the Oracle 26D *Implementing Procurement* guide. Save that excerpt as `pdfs/Oracle_Fusion_Cloud_Procurement_Implementing_Procurement_26D.pdf`. Keep the full guide separately; don't replace the excerpt with the entire guide unless you also update `SOURCE_PAGE_OFFSET` and the evaluation dataset. The local full guide must be downloaded from Oracle's Help Center; it isn't included in this project.

### Step 4 — Understand PDF ingestion
Open `RAG1/file_reader.py`. It extracts text page by page, restores the original Oracle page numbers using the 281-page offset, then splits text into chunks of 1,000 characters with 150-character overlap.

### Step 5 — Build the searchable index
Open `RAG1/indexing.py`. `text-embedding-3-large` turns chunks into vectors and `InMemoryVectorStore` stores them in batches of 50 with progress output. The index is rebuilt when the app starts; this is easy for a portfolio demo but not persistent or ideal for a very large production corpus.

### Step 6 — Retrieve evidence
Open `RAG1/tools.py`. The retriever searches for `k` similar chunks (default `k=3`, configurable per evaluation run). It keeps the actual retrieved text and source page metadata separately so evaluation uses retrieved evidence, not a context summary invented by the model.

### Step 7 — Generate an answer
Open `RAG1/prompts.py` and `RAG1/agent.py`. The system prompt tells the agent to use retrieved Oracle documentation, avoid unsupported claims, and say when evidence is insufficient. The active model is `gpt-4o-mini`; change it only after establishing a baseline.

### Step 8 — Ask your first question
From the project root:
```bash
uv run python -u -c 'from RAG1.agent import ask; print(ask("How are purchase orders routed for approval?"))'
```
The first run embeds the 57-page excerpt and may use API credits. Check that the answer includes retrieved `context` and source pages from the original Oracle guide.

### Step 9 — Run the evaluation dataset
The `eval_dataset.jsonl` file contains 20 purchase order approvals questions and expected answers. They are a starter evaluation set and require human review. Run:
```bash
uv run python run_evaluation.py --k 3
```
This runs answer generation, all four scorers, and summary saving. It writes per-question answers and evidence to `results_po_approvals.jsonl` and `evaluated_results_po_approvals.jsonl`, plus the aggregate summary.

### Step 10 — Score answer quality
DeepEval uses LLM-as-judge metrics and makes additional API calls. The scores can vary. The summary is saved as `experiment_procurement_purchase_order_approvals.jsonl` for `k=3`.

To compare retrieval sizes, run separate experiments. Each run uses the same 20 questions and saves a separate summary that the dashboard loads automatically:
```bash
uv run python run_evaluation.py --k 2
uv run python run_evaluation.py --k 5
```
Each evaluation makes API calls and can incur usage costs. Compare the resulting metrics and review individual answers; a larger `k` isn't automatically better.

### Step 11 — View the dashboard
```bash
uv run streamlit run dashboard.py
```
The dashboard reads the PO approval summary for each `k` that has been run.

## Results (20 questions, gpt-4o-mini, text-embedding-3-large)

| k | Answer relevancy | Faithfulness | Context relevancy | Correctness |
|---|---|---|---|---|
| 2 | 0.93 | 0.89 | 0.66 | 0.64 |
| 3 | 1.00 | 0.93 | 0.64 | 0.69 |
| 5 | 0.97 | 1.00 | 0.57 | 0.79 |

Retrieving more chunks raised correctness and faithfulness but lowered context relevancy, because more irrelevant text is returned. Per-question answers and scores are in `results_po_approvals*.jsonl` and `evaluated_results_po_approvals*.jsonl`.

## Credits

This project started from an open-source LLM evaluation example (TODO: add the original repository link and author here). I adapted it to Oracle Fusion Procurement documentation: new source document, 20 PO-approval questions, configurable retrieval depth (`--k`), batched indexing, and the comparison runs above.

## Evaluation metrics

| Metric | What it checks |
|---|---|
| Answer relevancy | Does the answer address the question? |
| Faithfulness | Are claims supported by retrieved context? |
| Context relevancy | Is the retrieved evidence relevant to the question? |
| Correctness (GEval) | Does the generated answer match the expected answer? |

## Experiment ideas

Change one variable at a time and compare results: `k=2` vs `k=3` vs `k=5`; chunk size 700 vs 1,000 vs 1,400; overlap 100 vs 150 vs 200; and `gpt-4o-mini` vs another model you can afford. Record the setting, number of test cases, average metric scores, latency, and API cost where available. Never claim improvement unless the evaluation supports it.

## Important limitations

- The in-memory vector index is rebuilt at startup; no persistent vector database is configured yet.
- This uses public Oracle documentation, not customer data or a live Fusion environment.
- Oracle documentation is copyrighted. Download it from Oracle's official Help Center and comply with Oracle's terms; do not redistribute the guide as part of a public repository unless permitted. The PDF is intentionally not bundled here.
- The starter expected answers and evaluation set need human review. A high score does not guarantee production reliability.
- Scores come from an LLM judge (DeepEval) on 20 questions. Some correct answers received low correctness scores and a few answers are wrong, so treat the numbers as indicative, not as accuracy.
