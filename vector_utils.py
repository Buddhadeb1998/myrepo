from langchain_chroma import Chroma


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

    