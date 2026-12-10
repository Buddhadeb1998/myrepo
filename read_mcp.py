from pathlib import Path
import os
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

DB_DIR = Path(os.getenv("CHROMA_DB_DIR", str(BASE_DIR / "divorce_db")))
vectorstore = Chroma(
    collection_name="divorce_legal_knowledge",
    embedding_function=OpenAIEmbeddings(model="text-embedding-3-small"),
    persist_directory=str(DB_DIR),
)

mcp = FastMCP("divorce-legal-server")

@mcp.tool()
def read_document(query: str, section: str) -> str:
    """Search the supplied Hindu Marriage Act study guide by section.
    Section mapping: 13 Divorce; 13B Mutual Consent Divorce;
    24 Interim Maintenance; 25 Permanent Alimony; 26 Child Custody.
    """
    if section not in {"13", "13B", "24", "25", "26"}:
        return "Unsupported section. Ask the user to clarify the legal topic."
    docs = vectorstore.similarity_search(
        query, k=4, filter={"section": section}
    )
    if not docs:
        return f"No matching content found for Section {section}."
    return "\n\n".join(
        f"[Act: {doc.metadata.get('act')} | Section: {doc.metadata.get('section')} | Topic: {doc.metadata.get('topic')} | Source: {doc.metadata.get('source')}]\n{doc.page_content}"
        for doc in docs
    )

if __name__ == "__main__":
    mcp.run()
