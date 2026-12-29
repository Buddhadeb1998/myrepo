import pandas as pd
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from mcp.server.fastmcp import FastMCP
import sys
from pathlib import Path

RAG_DIR = Path(__file__).resolve().parent
load_dotenv(RAG_DIR / ".env")
mcp=FastMCP("Excel-server")
file_path=sys.argv[1]
embeddings=OpenAIEmbeddings(
    model="text-embedding-3-small"
)

from vector_utils import VECTOR_DB_DIR
vector=Chroma(
   
      collection_name="excel_data",
      embedding_function=embeddings,
      persist_directory=str(VECTOR_DB_DIR)
)

@mcp.tool()
def inspect_excel():
    """Inspect the Excel file and return all column names
    and total number of data rows.
    Use this tool when the user asks about
    Excel columns or total rows."""
    if file_path.lower().endswith(".csv"):
           df = pd.read_csv(file_path)
    else:
           df = pd.read_excel(file_path)
    return(
        f"coloums:{df.columns.to_list()}\n"
        f"Total Rows:{len(df)}"
    )

@mcp.tool()
def read_excel(question:str):
    """
    For any question about data in the selected Excel or CSV file,
always call read_excel tool first, including text-based questions.

    """
    docs=vector.similarity_search(question,k=3)
    content="\n".join(
        doc.page_content for doc in docs
    )
    return content

@mcp.tool()
def show_all_details():
    """Return all employee records from the Excel or CSV file."""

    if file_path.lower().endswith(".csv"):
        df = pd.read_csv(file_path)
    else:
        df = pd.read_excel(file_path)

    return df.to_string(index=False)

@mcp.tool()
def numeric_tool(
    column_name: str,
    operation: str,
    filter_column: str = "",
    filter_value: str = ""
):
    """
   Perform numerical calculations on an Excel column.
    Supported operations are count, sum, average,
    max and min.
    Use this tool when the user asks for numerical
    calculations such as total salary, average salary
    or highest salary.    
    """

    if file_path.lower().endswith(".csv"):
        df = pd.read_csv(file_path)
    else:
        df = pd.read_excel(file_path)

    # Apply filter
    if filter_column and filter_value:
        if filter_column not in df.columns:
            return f"Filter column {filter_column} not found"

        df = df[
            df[filter_column].astype(str).str.lower()
            == filter_value.lower()
        ]

    if df.empty:
        return "No matching records found"

    if column_name not in df.columns:
        return f"Column {column_name} not found"

    if operation == "count":
        return str(df[column_name].count())

    elif operation == "sum":
        return str(df[column_name].sum())

    elif operation == "average":
        return str(df[column_name].mean())

    elif operation == "max":
        return str(df.loc[df[column_name].idxmax()].to_dict())

    elif operation == "min":
        return str(df.loc[df[column_name].idxmin()].to_dict())

    else:
        return "Invalid operation"


mcp.run()



