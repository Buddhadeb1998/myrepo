from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from mcp.server.fastmcp import FastMCP

load_dotenv()

# MCP Server
mcp = FastMCP("TXT-Server")

# Embedding Model
embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small"
)


txt_vector = Chroma(
    embedding_function=embeddings,
    collection_name="txt_data",
    persist_directory="./RAG/vectorDB"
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