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

try:
    from .vector_utils import clear_collection
except ImportError:
    from vector_utils import clear_collection

load_dotenv()

embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small"
)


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

    Chroma.from_texts(
        docs,
        embedding=embeddings,
        collection_name="txt_data",
        persist_directory="./RAG/vectorDB",
    )

    return f"TXT indexed successfully ({len(docs)} chunks)."