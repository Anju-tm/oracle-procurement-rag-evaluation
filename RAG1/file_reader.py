from pathlib import Path
import re
import pymupdf
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PDF = PROJECT_ROOT / "pdfs" / "Oracle_Fusion_Cloud_Procurement_Implementing_Procurement_26D.pdf"
SOURCE_PAGE_OFFSET = 281

def load_and_split_pdf(pdf_path: str | Path = DEFAULT_PDF, chunk_size: int = 1000, chunk_overlap: int = 150) -> list[Document]:
    """Extract page-aware text and split it into retrieval-sized chunks."""
    path = Path(pdf_path)
    if not path.exists():
        raise FileNotFoundError(
            f"Knowledge PDF not found: {path}\nDownload Oracle's official 26D Implementing Procurement PDF "
            "from https://docs.oracle.com/en/cloud/saas/procurement/26d/oapro/implementing-procurement.pdf "
            f"and save it as {path.name} inside the pdfs/ folder."
        )
    page_documents: list[Document] = []
    with pymupdf.open(path) as pdf:
        for page_number, page in enumerate(pdf, start=1):
            text = page.get_text("text")
            text = re.sub(r"[ \t]+", " ", text)
            text = re.sub(r"\n{3,}", "\n\n", text).strip()
            if text:
                page_documents.append(Document(page_content=text, metadata={
                    "source": path.name, "page": page_number + SOURCE_PAGE_OFFSET, "document_title": "Oracle Fusion Cloud Procurement — Implementing Procurement (26D)"
                }))
    splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap, add_start_index=True)
    chunks = splitter.split_documents(page_documents)
    for index, chunk in enumerate(chunks):
        chunk.metadata["chunk_id"] = index
    return chunks
