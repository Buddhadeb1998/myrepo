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

from pathlib import Path

from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from pypdf import PdfReader
from langchain_chroma import Chroma
import sys

try:
    from .vector_utils import clear_collection, VECTOR_DB_DIR
except ImportError:
    try:
        from RAG.vector_utils import clear_collection, VECTOR_DB_DIR
    except ImportError:
        from vector_utils import clear_collection, VECTOR_DB_DIR

RAG_DIR = Path(__file__).resolve().parent
load_dotenv(RAG_DIR / ".env")

embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small"
)




def _ocr_pdf_pages(file_path: str) -> list[str]:
    try:
        import fitz
        import easyocr
    except ImportError as exc:
        raise RuntimeError(
            "OCR dependencies are missing. Install PyMuPDF and easyocr "
            "and restart the application."
        ) from exc

    reader = fitz.open(file_path)
    ocr_reader = easyocr.Reader(["en"], gpu=False)
    ocr_pages = []

    try:
        for page_number, page in enumerate(reader, start=1):
            pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
            image = __import__("numpy").frombuffer(
                pix.samples,
                dtype=__import__("numpy").uint8
            ).reshape(pix.height, pix.width, pix.n)

            lines = ocr_reader.readtext(
                image,
                detail=0,
                paragraph=True
            )
            page_text = "\n".join(lines).strip()

            if page_text:
                ocr_pages.append(page_text)
            else:
                ocr_pages.append(
                    f"[OCR produced no text for page {page_number}]"
                )
    finally:
        reader.close()

    return ocr_pages


def create_pdf_vector(file_path: str):

    reader = PdfReader(file_path)

    pages_text = []

    for page in reader.pages:

        page_text = page.extract_text() or ""

        if page_text.strip():
            pages_text.append(page_text)

    text = "\n".join(pages_text).strip()

    if not text:
        try:
            pages_text = _ocr_pdf_pages(file_path)
            text = "\n".join(pages_text).strip()
        except Exception as exc:
            raise RuntimeError(
                "This PDF contains no selectable text and OCR could not "
                f"process it: {exc}"
            ) from exc

    if not text:
        raise ValueError(
            "No selectable text or readable OCR text was found in this PDF."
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
    VECTOR_DB_DIR.mkdir(parents=True, exist_ok=True)

    Chroma.from_texts(
        docs,
        embedding=embeddings,
        collection_name="pdf_data",
        persist_directory=str(VECTOR_DB_DIR),
    )

    return (
        f"PDF indexed successfully "
        f"({len(reader.pages)} pages, {len(docs)} chunks)."
    )