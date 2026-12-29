import shutil
from pathlib import Path

from langchain_chroma import Chroma


def reset_vector_db(persist_directory: str = "./RAG/vectorDB"):
    """Delete the persisted vector database so Chroma can rebuild it."""

    vector_db = Path(persist_directory)

    if vector_db.exists():
        shutil.rmtree(vector_db)


def clear_collection(
    collection_name: str,
    embeddings,
    persist_directory: str = "./RAG/vectorDB"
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

    