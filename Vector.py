from pypdf import PdfReader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from dotenv import load_dotenv

load_dotenv()

# 1. PDF Read
reader = PdfReader("LegalProject\Hindu_Marriage_Act.pdf")

text = ""

for page in reader.pages:
    text += page.extract_text() or ""




sections = {
    "13": {
        "topic": "Divorce",
        "content": "Section 13-এর সম্পূর্ণ extracted text"
    },

    "13B": {
        "topic": "Mutual Consent Divorce",
        "content": "Section 13B-এর সম্পূর্ণ extracted text"
    },

    "24": {
        "topic": "Interim Maintenance",
        "content": "Section 24-এর সম্পূর্ণ extracted text"
    },

    "25": {
        "topic": "Permanent Alimony",
        "content": "Section 25-এর সম্পূর্ণ extracted text"
    },

    "26": {
        "topic": "Child Custody",
        "content": "Section 26-এর সম্পূর্ণ extracted text"
    }
}


# 3. Chunking
splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=100
)

documents = []

for section, data in sections.items():

    chunks = splitter.split_text(data["content"])

    for chunk in chunks:

        documents.append(
            Document(
                page_content=chunk,
                metadata={
                    "act": "Hindu Marriage Act, 1955",
                    "section": section,
                    "topic": data["topic"],
                    "source": "Hindu_Marriage_Act.pdf"
                }
            )
        )


# 4. Embedding
embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small"
)


# 5. ChromaDB Store
vectorstore = Chroma.from_documents(
    documents=documents,
    embedding=embeddings,
    collection_name="divorce",
    persist_directory="./LegalProject/divorce_db"
)

print("Data Stored Successfully!")