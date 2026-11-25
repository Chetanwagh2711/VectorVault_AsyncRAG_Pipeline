from app.ingestion.document_loader import load_document
from app.ingestion.chunking import split_documents
from app.retrieval.vector_store import store_chunks

# Import SQLite status update function.
from app.core.document_registry import update_document_status


def process_document(file_path: str, document_id: str):
    """
    Background document processing workflow.

    Status lifecycle:
    queued -> processing -> completed / failed
    """

    print(f"\nStarting document processing: {file_path}")

    try:
        # STEP 1: Mark document as processing.
        update_document_status(
            document_id=document_id,
            status="processing"
        )

        # STEP 2: Load document.
        documents = load_document(file_path)

        print(f"Original sections: {len(documents)}")

        # STEP 3: Split into chunks.
        chunks = split_documents(documents)

        print(f"Generated chunks: {len(chunks)}")

        # Attach document ID to every chunk.
        for chunk in chunks:
            chunk.metadata["document_id"] = document_id

        # STEP 4: Generate embeddings and store in Qdrant.
        store_chunks(chunks)

        # STEP 5: Update SQLite after successful processing.
        update_document_status(
            document_id=document_id,
            status="completed",
            total_sections=len(documents),
            total_chunks=len(chunks)
        )

        print(f"Successfully processed: {file_path}")

        return {
            "status": "completed",
            "document_id": document_id,
            "file": file_path,
            "total_sections": len(documents),
            "total_chunks": len(chunks)
        }

    except Exception as error:

        # Record failure in SQLite.
        update_document_status(
            document_id=document_id,
            status="failed",
            error_message=str(error)
        )

        print(f"Document processing failed: {error}")

        raise