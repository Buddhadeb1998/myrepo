from pypdf import PdfReader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from dotenv import load_dotenv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

# 1. PDF Read
reader = PdfReader(str(BASE_DIR / "Hindu_Marriage_Act.pdf"))

text = ""

for page in reader.pages:
    text += page.extract_text() or ""




sections = {
    "13": {
        "topic": "Divorce",
        "content": "Section 13 extracted text"
    },

    "13B": {
        "topic": "Mutual Consent Divorce",
        "content": "Section 13B   extracted text"
    },

    "24": {
        "topic": "Interim Maintenance",
        "content": "Section 24   extracted text"
    },

    "25": {
        "topic": "Permanent Alimony",
        "content": "Section 25 extracted text"
    },

    "26": {
        "topic": "Child Custody",
        "content": "Section 26  extracted text"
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
    persist_directory=str(BASE_DIR / "divorce_db")
)


# from pathlib import Path

# from pypdf import PdfReader
# from langchain_core.documents import Document
# from langchain_text_splitters import RecursiveCharacterTextSplitter
# from langchain_openai import OpenAIEmbeddings
# from langchain_chroma import Chroma
# from dotenv import load_dotenv

# load_dotenv()

# BASE_DIR = Path(__file__).resolve().parent
# PDF_PATH = BASE_DIR / "Hindu_Marriage_Act.pdf"
# DB_PATH = BASE_DIR / "divorce_db"

# # PDF page numbers (zero-based)
# SECTION_PAGES = {
#     "13": {
#         "topic": "Divorce",
#         "pages": [1, 2]
#     },
#     "13B": {
#         "topic": "Mutual Consent Divorce",
#         "pages": [3, 4]
#     },
#     "24": {
#         "topic": "Interim Maintenance",
#         "pages": [5]
#     },
#     "25": {
#         "topic": "Permanent Alimony",
#         "pages": [6]
#     },
#     "26": {
#         "topic": "Child Custody",
#         "pages": [7]
#     }
# }

# if not PDF_PATH.exists():
#     raise FileNotFoundError(
#         f"Legal PDF not found: {PDF_PATH}"
#     )

# reader = PdfReader(str(PDF_PATH))

# splitter = RecursiveCharacterTextSplitter(
#     chunk_size=800,
#     chunk_overlap=100
# )

# documents = []

# for section, data in SECTION_PAGES.items():

#     section_text = ""

#     for page_number in data["pages"]:
#         if page_number < len(reader.pages):
#             section_text += (
#                 reader.pages[page_number].extract_text() or ""
#             ) + "\n"

#     chunks = splitter.split_text(section_text)

#     for chunk in chunks:
#         if chunk.strip():
#             documents.append(
#                 Document(
#                     page_content=chunk,
#                     metadata={
#                         "act": "Hindu Marriage Act, 1955",
#                         "section": section,
#                         "topic": data["topic"],
#                         "source": PDF_PATH.name
#                     }
#                 )
#             )

# embeddings = OpenAIEmbeddings(
#     model="text-embedding-3-small"
# )

# vectorstore = Chroma(
#     collection_name="divorce",
#     embedding_function=embeddings,
#     persist_directory=str(DB_PATH)
# )

# # Build the collection only when it is empty
# if vectorstore._collection.count() == 0:
#     vectorstore.add_documents(documents)

#     print("Legal data stored successfully!")

# else:
#     print("Existing ChromaDB collection loaded.")