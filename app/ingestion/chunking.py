from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_documents(documents):
    """
    Divide loaded documents into smaller text chunks.

    Args:
        documents: List of LangChain Document objects.

    Returns:
        List of smaller Document chunks.
    """

    # Configure the text splitter.
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100,
        separators=["\n\n", "\n", " ", ""]
    )

    # Split documents while preserving their metadata.
    chunks = text_splitter.split_documents(documents)

    print(f"Original pages: {len(documents)}")
    print(f"Generated chunks: {len(chunks)}")

    return chunks


if __name__ == "__main__":

    # Import our PDF loader.
    from app.ingestion.document_loader import load_pdf

    # Load sample PDF.
    documents = load_pdf("data/uploads/sample.pdf")

    # Generate chunks.
    chunks = split_documents(documents)

    # Display the first chunk.
    if chunks:
        print("\nFirst chunk:\n")
        print(chunks[0].page_content)

        print("\nChunk metadata:\n")
        print(chunks[0].metadata)