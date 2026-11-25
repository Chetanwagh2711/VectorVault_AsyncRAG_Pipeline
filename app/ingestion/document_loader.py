from pathlib import Path

# PDF loader
from langchain_community.document_loaders import PyPDFLoader

# LangChain Document class
from langchain_core.documents import Document

# DOCX reader
from docx import Document as DocxDocument


def load_document(file_path: str):
    """
    Load PDF, DOCX, or TXT documents.

    Returns a list of LangChain Document objects.
    """

    file_path = Path(file_path)

    # Check whether file exists
    if not file_path.exists():
        raise FileNotFoundError(
            f"Document not found: {file_path}"
        )

    extension = file_path.suffix.lower()

    # --------------------------------
    # 1. LOAD PDF
    # --------------------------------
    if extension == ".pdf":

        loader = PyPDFLoader(str(file_path))
        documents = loader.load()

    # --------------------------------
    # 2. LOAD DOCX
    # --------------------------------
    elif extension == ".docx":

        word_document = DocxDocument(str(file_path))

        # Extract text from paragraphs
        text = "\n".join(
            paragraph.text
            for paragraph in word_document.paragraphs
            if paragraph.text.strip()
        )

        # Extract text from tables
        table_text = []

        for table in word_document.tables:
            for row in table.rows:
                table_text.append(
                    " | ".join(cell.text for cell in row.cells)
                )

        if table_text:
            text += "\n" + "\n".join(table_text)

        documents = [
            Document(
                page_content=text,
                metadata={
                    "source": str(file_path),
                    "page": 1
                }
            )
        ]

    # --------------------------------
    # 3. LOAD TXT
    # --------------------------------
    elif extension == ".txt":

        text = file_path.read_text(
            encoding="utf-8",
            errors="replace"
        )

        documents = [
            Document(
                page_content=text,
                metadata={
                    "source": str(file_path),
                    "page": 1
                }
            )
        ]

    else:
        raise ValueError(
            "Unsupported file format. "
            "Use PDF, DOCX, or TXT."
        )

    # Check whether text was extracted
    if not documents or not any(
        document.page_content.strip()
        for document in documents
    ):
        raise ValueError(
            "No readable text found in the document."
        )

    print(f"\nSuccessfully loaded: {file_path.name}")
    print(f"File format: {extension}")
    print(f"Total document sections: {len(documents)}")

    return documents


# --------------------------------
# TEST THE DOCUMENT LOADER
# --------------------------------
if __name__ == "__main__":

    file_path = input(
        "Enter document path: "
    )

    documents = load_document(file_path)

    print("\nFirst 1000 characters:\n")

    print(
        documents[0].page_content[:1000]
    )