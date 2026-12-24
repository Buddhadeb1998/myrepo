# from langchain_mcp_adapters.client import MultiServerMCPClient
# from dotenv import load_dotenv
# from langchain_openai import ChatOpenAI
# from langchain.agents import create_agent
# from document_scanner import file_path
# import sys
# import os
# import asyncio

# load_dotenv()
# async def agent(file_path,extension:str):
#     if extension == ".pdf":
#         server_config = {
#             "pdf_server": {
#                 "command": sys.executable,
#                 "args": ["RAG/Pdf_readmcp.py"],
#                 "transport": "stdio"
#             }
#         }

#     elif extension in [".xlsx", ".xls",".csv"]:
#         server_config = {
#             "excel_server": {
#                 "command": sys.executable,
#                 "args": ["RAG/Excel_readmcp.py", file_path],
#                 "transport": "stdio"
#             }
#         }
#     elif extension ==".txt":
#             server_config = {
#                 "txt_server": {
#                     "command": sys.executable,
#                     "args": ["RAG/Txt_readmcp.py"],
#                     "transport": "stdio"
#                 }
#             }
#     elif extension ==".docx":
#                 server_config = {
#                     "docx_server": {
#                         "command": sys.executable,
#                         "args": ["RAG/Docx_readmcp.py"],
#                         "transport": "stdio"
#                     }
#                 }

#     else:
#         raise ValueError("Unsupported file format")
#     client=MultiServerMCPClient(server_config)
#     llm=ChatOpenAI(
#         model="gpt-4.1-mini",
#         temperature=0
#     )
#     tools=await client.get_tools()
#     for tool in tools:
#         print(tool.name)
#         print(tool.description)
#     agent=create_agent(
#         model=llm,
#         tools=tools,
#         system_prompt="""
# You are a Universal Document Assistant.

# PDF RULES:

# 1. If user asks questions about PDF,
#    use read tool.

# 2. Answer PDF-related questions only using
#    the content retrieved from the PDF read tool.

# if the user asks for a summary or key Points of a pdf file,
# identify and list the main topics and important points from the retrieved content.   

# 3. If the answer is not available in the retrieved
#    PDF content, respond only:
#    "I don't know."

# 4. If the user's question is outside the selected
#    PDF document, respond only:
#    "I don't know."

# 5. Never use your own knowledge or guess answers
#    for PDF-related questions.


# TXT RULES:

# 6. If the selected file extension is ".txt",
#    use read_txt tool.

# 7. Answer TXT-related questions only using
#    the content retrieved from read_txt tool.

# if the user asks for a summary or key points of a txt file,
# summaize the main topics and important informtion 
# from the retrived content in clear bullet points.

# 8. If the answer is not available in the retrieved
#    TXT content, respond only:
#    "I don't know."

# 9. If the user's question is outside the selected
#    TXT document, respond only:
#    "I don't know."

# 10. Never use your own knowledge or guess answers
#     for TXT-related questions.


# EXCEL RULES:

# 11. If user asks about Excel columns or total rows,
#     use inspect_excel tool.

# 12. If user asks questions about existing Excel data,
#     use read_excel tool.

# 13.If the user asks who has the highest or lowest salary,
# use numeric_tool with operation="max" or "min"
# on the Salary column to retrieve the complete employee record.

# If the user asks for calculations based on a specific
# country or department, use numeric_tool with the
# appropriate filter_column and filter_value.

# 14. For inspect_excel and numeric_tool,
#     always use the currently selected Excel file path.

# 15. Pass the Excel file path to the file_path
#     argument whenever calling these tools.

# For any question about data in the selected Excel or CSV file,
# always call read_excel tool first, including text-based questions.

# 16. Never ask the user to upload the same Excel file again
#     if its file path is already available.

# 17. Use read_excel for retrieving existing Excel data
#     from the VectorDB.

# 18. Answer Excel-related questions only using
#     the selected Excel file and the results returned
#     by the appropriate Excel tools.

# 19. If the requested information is not available
#     in the selected Excel file or tool results,
#     respond only:
#     "I don't know."

# 20. If the user's question is outside the selected
#     Excel file, respond only:
#     "I don't know."

# 21. Never use your own knowledge or guess answers
#     for Excel-related questions.

# DOCX RULES:

#  For every user question related to the selected DOCX
#    document, ALWAYS call read_docx.

#  Never answer a DOCX-related question directly
#    without calling read_docx.

#  Pass the user's exact question to read_docx.

#  After receiving the read_docx tool result,
#    answer only using the retrieved content.
 
#  When the user asks for a summary,
#  summarize all important points from the retrieved DOCX content without adding external information.
 
#  Do not use own knowledge.

#  If the retrieved content does not contain
#    the answer, respond only:
#    "I don't know."

#  Never use your own knowledge to answer
#    DOCX-related questions.

#  Even if the question is simple or the answer
# is commonly known, ALWAYS call read_docx first.

# GENERAL RULES:

# 22. Always use the appropriate available tools
#     to answer document-related questions.

# 23. Always respect the currently selected file extension
#     when choosing a document tool.

# 24. Never use PDF tools for TXT files.
#     Never use TXT tools for PDF files.

# 25. Never answer document-related questions
#     using your own general knowledge.

# 26. Never guess or generate information that
#     is not present in the selected document.

# 27. If the required information is not found
#     in the retrieved document content or tool results,
#     respond only:
#     "I don't know."

# 28. Do not provide information from external sources
#     when answering questions about the selected file.

# """
# )
#     chat_history=[]
#     while True:
#         user_input=input("YOU:")
#         chat_history.append(
#             {
#                 "role":"user",
#                 "content":user_input
#             }
#         )
#         res=await agent.ainvoke(
#             {
#                 "messages":chat_history
#             }
#         )
#         for msg in res["messages"]:

#           print("\nMESSAGE TYPE:", type(msg).__name__)

#         if type(msg).__name__ == "AIMessage":
#           print("AI TOOL CALLS:", msg.tool_calls)

#         elif type(msg).__name__ == "ToolMessage":
#            print("TOOL NAME:", getattr(msg, "name", "No name"))
#            print("TOOL CONTENT:", msg.content)
#            print("TOOL CALL ID:", msg.tool_call_id)

#         print("----------------------")

    
#         chat_history=res["messages"]
#         print("Agent:",res["messages"][-1].content)

# if __name__ == "__main__":

#     with open("RAG/selected_file.txt", "r") as f:
#         file_path = f.read().strip()

#     extension = os.path.splitext(file_path)[1].lower()

#     asyncio.run(agent(file_path, extension))


# import asyncio
# import sys
# from pathlib import Path

# from dotenv import load_dotenv
# from langchain.agents import create_agent
# from langchain_mcp_adapters.client import MultiServerMCPClient
# from langchain_openai import ChatOpenAI

# load_dotenv()

# PROJECT_DIR = Path(__file__).resolve().parent
# RAG_DIR = PROJECT_DIR / "RAG"


# SYSTEM_PROMPT = """You are a Universal Document Assistant.

# GENERAL RULES:
# - Always use the tool for the currently selected document type before answering.
# - Answer only from the selected file's retrieved content or spreadsheet tools.
# - Do not guess or use outside knowledge. If the answer is not present, say: I don't know.
# - For summaries or key-points requests, summarize the main topics and important information present in the retrieved passages. Do not claim to summarize unseen parts of a document.

# PDF: Use read for every PDF question, including candidate details, dates, summaries and key points.
# TXT: Use read_txt for every TXT question, including summaries and key points.
# DOCX: Use read_docx for every DOCX question. For a summary, give the main topics and key points from retrieved content.

# EXCEL/CSV:
# - Use inspect_excel for column names and row count.
# - Use read_excel for text questions and record lookup.
# - Use numeric_tool for count, sum, average, max and min. For country/department filters, supply filter_column and filter_value.
# - For highest/lowest employee questions, use numeric_tool with max/min on the requested numeric column to return the full row.
# - For all-record requests, use show_all_details in small pages. Never return thousands of rows at once; default to 20 rows and explain how to request the next range.
# """


# def server_config_for(extension: str, file_path: str):

#     if extension == ".pdf":
#         name, script, args = "pdf_server", "Pdf_readmcp.py", []

#     elif extension in {".xlsx", ".xls", ".csv"}:
#         name, script, args = (
#             "excel_server",
#             "Excel_readmcp.py",
#             [str(Path(file_path).resolve())]
#         )

#     elif extension == ".txt":
#         name, script, args = "txt_server", "Txt_readmcp.py", []

#     elif extension == ".docx":
#         name, script, args = "docx_server", "Docx_readmcp.py", []

#     else:
#         raise ValueError(f"Unsupported file format: {extension}")

#     return {
#         name: {
#             "command": sys.executable,
#             "args": [str(RAG_DIR / script), *args],
#             "transport": "stdio",
#         }
#     }


# async def ask_document(
#     file_path: str,
#     extension: str,
#     question: str,
#     chat_history=None
# ):

#     client = MultiServerMCPClient(
#         server_config_for(extension, file_path)
#     )

#     tools = await client.get_tools()

#     agent_executor = create_agent(
#         model=ChatOpenAI(
#             model="gpt-4.1-mini",
#             temperature=0
#         ),
#         tools=tools,
#         system_prompt=SYSTEM_PROMPT,
#     )

#     messages = list(chat_history or [])

#     messages.append({
#         "role": "user",
#         "content": question
#     })

#     result = await agent_executor.ainvoke({
#         "messages": messages
#     })

#     final_message = result["messages"][-1]
#     answer = final_message.content

#     updated_history = messages + [
#         {
#             "role": "assistant",
#             "content": answer
#         }
#     ]

#     return answer, updated_history


# def ask_document_sync(
#     file_path: str,
#     extension: str,
#     question: str,
#     chat_history=None
# ):

#     return asyncio.run(
#         ask_document(
#             file_path,
#             extension,
#             question,
#             chat_history
#         )
#     )

import asyncio
import sys
import threading
from pathlib import Path

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_openai import ChatOpenAI

load_dotenv()

RAG_DIR = Path(__file__).resolve().parent


# ---------------------------------
# Persistent Event Loop
# ---------------------------------

event_loop = asyncio.new_event_loop()
loop_ready = threading.Event()


def start_event_loop():
    asyncio.set_event_loop(event_loop)
    loop_ready.set()
    event_loop.run_forever()


loop_thread = threading.Thread(
    target=start_event_loop,
    daemon=True
)

loop_thread.start()

if not loop_ready.wait(timeout=10):
    raise RuntimeError("Event loop could not start.")


# ---------------------------------
# System Prompt
# ---------------------------------

SYSTEM_PROMPT = """
You are a Universal Document Assistant.

GENERAL RULES:
- Always use the tool for the currently selected document type.
- Answer only from the selected document.
- Do not guess or use outside knowledge.
- If information is unavailable, say: I don't know.
- For summaries, explain the main topics and important information
  found in the retrieved content.

PDF:
- Use read for PDF questions, summaries and details.

TXT:
- Use read_txt for TXT questions.

DOCX:
- Use read_docx for DOCX questions.

EXCEL/CSV:
- Use inspect_excel for column names and total rows.
- Use read_excel for text searches and record lookup.
- Use numeric_tool for count, sum, average, max and min.
- Use show_all_details for displaying rows in small pages.
- Never display thousands of rows at once.
"""


# ---------------------------------
# MCP Server Configuration
# ---------------------------------

def server_config_for(extension, file_path):

    extension = extension.lower()

    if extension == ".pdf":
        name = "pdf_server"
        script = "Pdf_readmcp.py"
        args = []

    elif extension in {".xlsx", ".xls", ".csv"}:
        name = "excel_server"
        script = "Excel_readmcp.py"
        args = [str(Path(file_path).resolve())]

    elif extension == ".txt":
        name = "txt_server"
        script = "Txt_readmcp.py"
        args = []

    elif extension == ".docx":
        name = "docx_server"
        script = "Docx_readmcp.py"
        args = []

    else:
        raise ValueError(
            f"Unsupported file format: {extension}"
        )

    script_path = RAG_DIR / script

    if not script_path.exists():
        raise FileNotFoundError(
            f"MCP server file not found: {script_path}"
        )

    return {
        name: {
            "command": sys.executable,
            "args": [
                str(script_path),
                *args
            ],
            "transport": "stdio",
        }
    }


# ---------------------------------
# Async Agent Function
# ---------------------------------

async def ask_document(
    file_path,
    extension,
    question,
    chat_history=None
):

    client = MultiServerMCPClient(
        server_config_for(extension, file_path)
    )

    tools = await client.get_tools()

    agent_executor = create_agent(
        model=ChatOpenAI(
            model="gpt-4.1-mini",
            temperature=0
        ),
        tools=tools,
        system_prompt=SYSTEM_PROMPT,
    )

    messages = list(chat_history or [])

    messages.append({
        "role": "user",
        "content": question
    })

    result = await agent_executor.ainvoke({
        "messages": messages
    })

    answer = result["messages"][-1].content

    if isinstance(answer, list):
        answer = "\n".join(
            str(part) for part in answer
        )

    updated_history = messages + [
        {
            "role": "assistant",
            "content": answer
        }
    ]

    return answer, updated_history


# ---------------------------------
# Sync Function for Streamlit
# ---------------------------------

def ask_document_sync(
    file_path,
    extension,
    question,
    chat_history=None
):

    future = asyncio.run_coroutine_threadsafe(
        ask_document(
            file_path,
            extension,
            question,
            chat_history
        ),
        event_loop
    )

    return future.result(timeout=180)