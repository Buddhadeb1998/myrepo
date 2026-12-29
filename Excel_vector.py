# import pandas as pd
# from dotenv import load_dotenv
# from langchain_openai import OpenAIEmbeddings
# from langchain_text_splitters import RecursiveCharacterTextSplitter
# from langchain_chroma import Chroma
# from langchain_core.documents import Document

# load_dotenv()
# embeddings=OpenAIEmbeddings(
#     model="text-embedding-3-small"
# )

# def create_excel_Vector(file_path:str):
#     if file_path.lower().endswith(".csv"):
#         df = pd.read_csv(file_path)
#     else:
#         df = pd.read_excel(file_path)
#     documents=[]
#     for index,row in df.iterrows():
#         content=str(row.to_dict())
#         documents.append(
#             Document(
#                 page_content=content,
#                 metadata={"row":index+1}
#             )
#         )
#     text_spliters=RecursiveCharacterTextSplitter(
#         chunk_size=500,
#         chunk_overlap=20
#     )
#     docs=text_spliters.split_documents(documents)
#     print(len(df))
#     print(len(docs))
#     Chroma.from_documents(
#       docs,
#       collection_name="excel_data",
#       embedding=embeddings,
#       persist_directory="./RAG/vectorDB"
#     )
#     return "Excel vectorDB create successfully"


import pandas as pd
from pathlib import Path
import sys

from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_core.documents import Document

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


def create_excel_Vector(file_path: str):

    if file_path.lower().endswith(".csv"):
        df = pd.read_csv(file_path)
    else:
        df = pd.read_excel(file_path)

    if df.empty:
        raise ValueError(
            "The selected Excel/CSV file has no data rows."
        )

    documents = []

    for index, row in df.iterrows():

        if "Question" in df.columns and "Answer" in df.columns:

            content = (
                f"Question: {row['Question']}\n"
                f"Answer: {row['Answer']}"
            )

        else:
            content = str(row.to_dict())

        documents.append(
            Document(
                page_content=content,
                metadata={"row": int(index + 1)}
            )
        )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=20
    )

    docs = splitter.split_documents(documents)

    clear_collection("excel_data", embeddings)
    VECTOR_DB_DIR.mkdir(parents=True, exist_ok=True)

    Chroma.from_documents(
        docs,
        collection_name="excel_data",
        embedding=embeddings,
        persist_directory=str(VECTOR_DB_DIR),
    )

    return (
        f"Excel/CSV indexed successfully "
        f"({len(df)} rows, {len(docs)} chunks)."
    )

