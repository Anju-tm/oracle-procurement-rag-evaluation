from pathlib import Path
from dotenv import load_dotenv
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_openai import OpenAIEmbeddings
from .file_reader import DEFAULT_PDF, load_and_split_pdf

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

if not __import__("os").getenv("OPENAI_API_KEY"):
    raise EnvironmentError("OPENAI_API_KEY is missing. Add it to the project-root .env file.")

embedding = OpenAIEmbeddings(model="text-embedding-3-large",chunk_size=100)
vector_store = InMemoryVectorStore(embedding)
chunks = load_and_split_pdf(DEFAULT_PDF)
batch_size = 50
for start in range(0, len(chunks), batch_size):
    batch = chunks[start:start + batch_size]
    vector_store.add_documents(batch)
    print(f"Indexed {min(start + batch_size, len(chunks))}/{len(chunks)} chunks", flush=True)
