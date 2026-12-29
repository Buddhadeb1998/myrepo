import shutil
import os
import tempfile
import time
from pathlib import Path

from langchain_chroma import Chroma

RAG_DIR = Path(__file__).resolve().parent
VECTOR_DB_DIR = Path(
    os.environ.get(
        "RAG_VECTOR_DB_DIR",
        str(Path(tempfile.gettempdir()) / "ejob-rag-vectorDB")
    )
)
VECTOR_DB_DIR.mkdir(parents=True, exist_ok=True)


def reset_vector_db(persist_directory: str = str(VECTOR_DB_DIR)):
    """Delete the persisted vector database so Chroma can rebuild it."""

    vector_db = Path(persist_directory)

    if vector_db.exists():
        for attempt in range(5):
            try:
                shutil.rmtree(vector_db)
                break
            except PermissionError:
                if attempt == 4:
                    raise
                time.sleep(0.25)


def clear_collection(
    collection_name: str,
    embeddings,
    persist_directory: str = str(VECTOR_DB_DIR)
):
    """Remove the previous selected document's vectors for this file type."""

    try:
        store = Chroma(
            collection_name=collection_name,
            embedding_function=embeddings,
            persist_directory=persist_directory,
        )

        store.delete_collection()

    except Exception:
        # Collection may not exist yet.
        pass

    