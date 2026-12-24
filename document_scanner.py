# import os
# from pdf_vector import create_pdf_vector
# from Excel_vector import create_excel_Vector
# from txt_vector import create_txt_vector
# from doc_vector import create_docx_vector
# from tkinter.filedialog import askopenfilename
# # from Excel_Agent import agent


# def document_scanner(file_path:str):
#     extension=os.path.splitext(file_path)[1].lower()
#     if extension==".pdf":
#         return create_pdf_vector(file_path)
#     elif extension in [".xlsx",".xls",".csv"]:
#         return create_excel_Vector(file_path)
#     elif extension==".txt":
#             return create_txt_vector(file_path)
#     elif extension==".docx" :
#                 return create_docx_vector(file_path)
#     else:
#         return "unsupported file format"

# # if __name__=="__main__":
# #     file_path=askopenfilename()
# #     if file_path:
# #       result=document_scanner(file_path)
# #       print(result)
# #       extension=os.path.splitext(file_path)[1].lower()
# #     asyncio.run(agent(file_path,extension))

# if __name__ == "__main__":
#     file_path = askopenfilename()

#     if file_path:
#         result = document_scanner(file_path)
#         print(result)

#         with open("RAG/selected_file.txt", "w") as f:
#             f.write(file_path)

import os
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent

if (PROJECT_DIR / "pdf_vector.py").exists():
    from pdf_vector import create_pdf_vector
    from Excel_vector import create_excel_Vector
    from txt_vector import create_txt_vector
    from doc_vector import create_docx_vector
else:
    from RAG.pdf_vector import create_pdf_vector
    from RAG.Excel_vector import create_excel_Vector
    from RAG.txt_vector import create_txt_vector
    from RAG.doc_vector import create_docx_vector


SUPPORTED_EXTENSIONS = {
    ".pdf",
    ".xlsx",
    ".xls",
    ".csv",
    ".txt",
    ".docx"
}


def document_scanner(file_path: str):

    extension = os.path.splitext(file_path)[1].lower()

    if extension == ".pdf":
        return create_pdf_vector(file_path)

    if extension in {".xlsx", ".xls", ".csv"}:
        return create_excel_Vector(file_path)

    if extension == ".txt":
        return create_txt_vector(file_path)

    if extension == ".docx":
        return create_docx_vector(file_path)

    raise ValueError(f"Unsupported file format: {extension}")