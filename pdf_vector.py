# from dotenv import load_dotenv
# from langchain_text_splitters import RecursiveCharacterTextSplitter
# from langchain_openai import OpenAIEmbeddings
# from pypdf import PdfReader
# from langchain_chroma import Chroma

# load_dotenv()
# embeddings=OpenAIEmbeddings(
#     model="text-embedding-3-small"

# )
# def create_pdf_vector(file_path: str):

#     reader = PdfReader(file_path)
#     text = ""

#     for page in reader.pages:
#         page_text = page.extract_text()
#         print(page_text)
#         if page_text:
#             text += page_text + "\n"

#     text_spliters = RecursiveCharacterTextSplitter(
#         chunk_size=1000,
#         chunk_overlap=200
#     )

#     docs = text_spliters.split_text(text)

#     # Delete previous PDF collection
#     try:
#         old_vector = Chroma(
#             embedding_function=embeddings,
#             collection_name="pdf_data",
#             persist_directory="./RAG/vectorDB"
#         )
#         old_vector.delete_collection()
#     except Exception:
#         pass

#     # Create new PDF VectorDB
#     Chroma.from_texts(
#         docs,
#         embedding=embeddings,
#         collection_name="pdf_data",
#         persist_directory="./RAG/vectorDB"
#     )

#     print("PDF VectorDB created successfully...")

from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from pypdf import PdfReader
from langchain_chroma import Chroma

from RAG.vector_utils import clear_collection

load_dotenv()

embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small"
)


def create_pdf_vector(file_path: str):

    reader = PdfReader(file_path)

    pages_text = []

    for page in reader.pages:

        page_text = page.extract_text() or ""

        if page_text.strip():
            pages_text.append(page_text)

    text = "\n".join(pages_text).strip()

    if not text:
        raise ValueError(
            "No selectable text was found in this PDF. "
            "It may be a scanned image PDF."
        )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    docs = splitter.split_text(text)

    if not docs:
        raise ValueError(
            "No text chunks could be created from this PDF."
        )

    clear_collection("pdf_data", embeddings)

    Chroma.from_texts(
        docs,
        embedding=embeddings,
        collection_name="pdf_data",
        persist_directory="./RAG/vectorDB",
    )

    return (
        f"PDF indexed successfully "
        f"({len(reader.pages)} pages, {len(docs)} chunks)."
    )