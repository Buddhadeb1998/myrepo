"""Build the ChromaDB collection from the supplied Divorce Legal Study Guide.
Run once: python Vector.py
"""
from pathlib import Path
import os
from dotenv import load_dotenv
from pypdf import PdfReader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
import chromadb

BASE_DIR = Path(__file__).resolve().parent
PDF_PATH = BASE_DIR.parent / "knowledge_base" / "Hindu_Marriage_Act_Detailed_Guide_Sections_13_13B_24_25_26_FINAL.pdf"
DB_DIR = Path(os.getenv("CHROMA_DB_DIR", str(BASE_DIR / "divorce_db")))
COLLECTION = "divorce_legal_knowledge"

load_dotenv(BASE_DIR / ".env")

# Page numbers are 1-based and follow the supplied 9-page PDF.
SECTION_PAGES = {
    "13": {"topic": "Divorce", "pages": [2, 3]},
    "13B": {"topic": "Mutual Consent Divorce", "pages": [4, 5]},
    "24": {"topic": "Interim Maintenance", "pages": [6]},
    "25": {"topic": "Permanent Alimony and Maintenance", "pages": [7]},
    "26": {"topic": "Child Custody, Maintenance and Education", "pages": [8]},
}


def build_vectorstore():
    if not PDF_PATH.exists():
        raise FileNotFoundError(f"Legal PDF not found: {PDF_PATH}")

    reader = PdfReader(str(PDF_PATH))
    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100)
    documents = []

    for section, info in SECTION_PAGES.items():
        section_text = "\n\n".join(
            (reader.pages[p - 1].extract_text() or "")
            for p in info["pages"]
        ).strip()
        if not section_text:
            raise ValueError(f"No text extracted for Section {section}")

        section_docs = splitter.create_documents(
            [section_text],
            metadatas=[{
                "act": "Hindu Marriage Act, 1955",
                "section": section,
                "topic": info["topic"],
                "source": PDF_PATH.name,
            }],
        )
        documents.extend(section_docs)

    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    # Rebuild cleanly and safely, including the first run when no collection exists.
    DB_DIR.mkdir(parents=True, exist_ok=True)
    chroma_client = chromadb.PersistentClient(path=str(DB_DIR))
    existing = {item.name for item in chroma_client.list_collections()}
    if COLLECTION in existing:
        chroma_client.delete_collection(COLLECTION)

    store = Chroma.from_documents(
        documents=documents,
        embedding=embeddings,
        collection_name=COLLECTION,
        client=chroma_client,
    )
    print(f"Stored {len(documents)} chunks in {DB_DIR}")
    return store


if __name__ == "__main__":
    build_vectorstore()
