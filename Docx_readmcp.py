from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from mcp.server.fastmcp import FastMCP
from pathlib import Path


RAG_DIR = Path(__file__).resolve().parent
load_dotenv(RAG_DIR / ".env")
mcp=FastMCP("Docx-server")
embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small"
)
from vector_utils import VECTOR_DB_DIR
vector=Chroma(
        embedding_function=embeddings,
        collection_name="docx_data",
        persist_directory=str(VECTOR_DB_DIR)
)

@mcp.tool()
def read_docx(question: str):
    
    """Search relevant information from Docx VectorDB."""

    
    # print("READ_DOCX CALLED:", question)

    docs =vector.similarity_search(
        question,
        k=3
    )

    content = "\n".join(doc.page_content for doc in docs)

    return content

# @mcp.tool()
# def read_docx(question: str):
#     """
#     Search or retrieve all information from DOCX.
#     """

#     if any(word in question.lower() for word in [
#         "all details",
#         "show me details",
#         "all questions",
#         "all answers",
#         "complete document",
#         "full document"
#     ]):

#         docs = vector.get(
#             include=["documents"]
#         )

#         contents = docs.get("documents", [])

#         if not contents:
#             return "I don't know."

#         return "\n".join(contents)

#     else:
#         docs = vector.similarity_search(
#             question,
#             k=3
#         )

#         if not docs:
#             return "I don't know."

#         return "\n".join(
#             doc.page_content for doc in docs
#         )


mcp.run()