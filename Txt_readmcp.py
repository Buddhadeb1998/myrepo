from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from mcp.server.fastmcp import FastMCP
from pathlib import Path

RAG_DIR = Path(__file__).resolve().parent
load_dotenv(RAG_DIR / ".env")

# MCP Server
mcp = FastMCP("TXT-Server")

# Embedding Model
embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small"
)

from vector_utils import VECTOR_DB_DIR
txt_vector = Chroma(
    embedding_function=embeddings,
    collection_name="txt_data",
    persist_directory=str(VECTOR_DB_DIR)
)



@mcp.tool()
def read_txt(question: str):
    """Search relevant information from TXT VectorDB."""

    docs = txt_vector.similarity_search(
        question,
        k=3
    )

    content = "\n".join(
        doc.page_content for doc in docs
    )
    return content


# Run MCP Server
mcp.run()