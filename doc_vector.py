# from dotenv import load_dotenv
# from langchain_openai import OpenAIEmbeddings
# from langchain_text_splitters import RecursiveCharacterTextSplitter
# from langchain_chroma import Chroma
# from docx import Document

# load_dotenv()
# embeddings = OpenAIEmbeddings(
#     model="text-embedding-3-small"
# )
# def create_docx_text(file_path:str):
#     document=Document(file_path)
#     text=""
#     for paragraph in document.paragraphs:
#         text=text+paragraph.text+"\n"
#     for table in document.tables:
#       for row in table.rows:
#         for cell in row.cells:
#             text += cell.text + " "
#         text += "\n"
#     return text
# def create_docx_vector(file_path:str):
#     text=create_docx_text(file_path)
#     text_splitter = RecursiveCharacterTextSplitter(
#         chunk_size=1000,
#         chunk_overlap=200
#     )

#     docs = text_splitter.split_text(text)

#     Chroma.from_texts(
#         docs,
#         embedding=embeddings,
#         collection_name="docx_data",
#         persist_directory="./RAG/vectorDB"
#     )
#     return "Docx vectorDB created successfully"


from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from docx import Document
from pathlib import Path
import sys

try:
    from .vector_utils import clear_collection
except ImportError:
    try:
        from RAG.vector_utils import clear_collection
    except ImportError:
        from vector_utils import clear_collection

RAG_DIR = Path(__file__).resolve().parent
if str(RAG_DIR) not in sys.path:
    sys.path.insert(0, str(RAG_DIR))
load_dotenv(RAG_DIR / ".env")

embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small"
)

from vector_utils import VECTOR_DB_DIR


def create_docx_text(file_path: str):

    document = Document(file_path)

    parts = [
        paragraph.text
        for paragraph in document.paragraphs
        if paragraph.text.strip()
    ]

    for table in document.tables:

        for row in table.rows:

            parts.append(
                " | ".join(cell.text for cell in row.cells)
            )

    return "\n".join(parts)


def create_docx_vector(file_path: str):

    text = create_docx_text(file_path).strip()

    if not text:
        raise ValueError(
            "No text was found in this DOCX file."
        )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    docs = splitter.split_text(text)

    clear_collection("docx_data", embeddings)
    VECTOR_DB_DIR.mkdir(parents=True, exist_ok=True)

    Chroma.from_texts(
        docs,
        embedding=embeddings,
        collection_name="docx_data",
        persist_directory=str(VECTOR_DB_DIR),
    )

    return f"DOCX indexed successfully ({len(docs)} chunks)."