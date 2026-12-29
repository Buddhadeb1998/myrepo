# from dotenv import load_dotenv
# from langchain_openai import OpenAIEmbeddings
# from langchain_text_splitters import RecursiveCharacterTextSplitter
# from langchain_chroma import Chroma

# load_dotenv()

# embeddings = OpenAIEmbeddings(
#     model="text-embedding-3-small"
# )

# def create_txt_vector(file_path: str):

#     with open(file_path, "r", encoding="utf-8") as f:
#         text = f.read()

#     text_splitter = RecursiveCharacterTextSplitter(
#         chunk_size=500,
#         chunk_overlap=20
#     )

#     docs = text_splitter.split_text(text)

#     Chroma.from_texts(
#         docs,
#         embedding=embeddings,
#         collection_name="txt_data",
#         persist_directory="./RAG/vectorDB"
#     )

#     return "TXT VectorDB created successfully"


from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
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


def create_txt_vector(file_path: str):

    with open(file_path, "r", encoding="utf-8") as file:
        text = file.read().strip()

    if not text:
        raise ValueError("The TXT file is empty.")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    docs = splitter.split_text(text)

    clear_collection("txt_data", embeddings)
    VECTOR_DB_DIR.mkdir(parents=True, exist_ok=True)

    Chroma.from_texts(
        docs,
        embedding=embeddings,
        collection_name="txt_data",
        persist_directory=str(VECTOR_DB_DIR),
    )

    return f"TXT indexed successfully ({len(docs)} chunks)."