from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings
# from pdf_vector import embeddings
from mcp.server.fastmcp import FastMCP
from pathlib import Path
import sys

RAG_DIR = Path(__file__).resolve().parent
load_dotenv(RAG_DIR / ".env")
mcp=FastMCP("Mcp-server")
embeddings=OpenAIEmbeddings(
    model="text-embedding-3-small"

)
from vector_utils import VECTOR_DB_DIR
vector=Chroma(
    embedding_function=embeddings,
    collection_name="pdf_data",
    persist_directory=str(VECTOR_DB_DIR)
)
@mcp.tool()
def read(question:str):
    
    "Search relevent information from pdf_vector and If user asks questions about PDF, use read tool."
    print(file=sys.stderr)
    print(question,file=sys.stderr)
    docs=vector.max_marginal_relevance_search(
        question,
        k=3,
        fetch_k=20,
    )
    # for i,doc in enumerate(docs):
    #     print(f"{i+1}:",file=sys.stderr)
    #     print (doc.page_content,file=sys.stderr)


    content="\n".join(
        doc.page_content for doc in docs
    )
    # print(content)
    # if not docs:
    #     return "No relevant content found in PDF VectorDB."

    return f"Retrieved chunks: {len(docs)}\n{content}"
    print(content)
    # return content

mcp.run()


# from dotenv import load_dotenv
# from langchain_chroma import Chroma
# from langchain_openai import OpenAIEmbeddings
# from mcp.server.fastmcp import FastMCP

# load_dotenv()

# mcp = FastMCP("PDF-Server")

# embeddings = OpenAIEmbeddings(
#     model="text-embedding-3-small"
# )

# vector = Chroma(
#     embedding_function=embeddings,
#     collection_name="pdf_data",
#     persist_directory="./RAG/vectorDB",
# )


# @mcp.tool()
# def read(question: str):
#     """Retrieve relevant passages from the currently selected PDF."""

#     docs = vector.similarity_search(
#         question,
#         k=5
#     )

#     if not docs:
#         return "No relevant content found in the selected PDF."

#     return "\n\n".join(
#         doc.page_content for doc in docs
#     )


# if __name__ == "__main__":
#     mcp.run()
