from mcp.server.fastmcp import FastMCP
# from dotenv import load_dotenv
from Vector import vectorstore

# load_dotenv()
mcp=FastMCP("legal server")

@mcp.tool()
def read_document(query: str, section: str):
    """
    Search legal information from ChromaDB.
    Select the relevant section:
    13 = Divorce
    13B = Mutual Consent Divorce
    24 = Interim Maintenance
    25 = Permanent Alimony
    26 = Child Custody
    """

    docs = vectorstore.similarity_search(
        query,
        k=4,
        filter={"section": section}
    )

    context = "\n\n".join(
        doc.page_content for doc in docs
    )

    return context
mcp.run()