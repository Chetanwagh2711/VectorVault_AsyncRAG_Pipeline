from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Filter,
    FieldCondition,
    MatchValue,
    FilterSelector
)

from app.core.config import QDRANT_URL, QDRANT_COLLECTION
from app.ingestion.embeddings import get_embedding_model


def store_chunks(chunks):
    embedding_model = get_embedding_model()

    vector_store = QdrantVectorStore.from_documents(
        documents=chunks,
        embedding=embedding_model,
        url=QDRANT_URL,
        collection_name=QDRANT_COLLECTION
    )

    print("Successfully stored document chunks in Qdrant!")

    return vector_store


def delete_document_vectors(file_path):
    """
    Delete all vectors belonging to a particular document.
    """

    client = QdrantClient(url=QDRANT_URL)

    client.delete(
        collection_name=QDRANT_COLLECTION,
        points_selector=FilterSelector(
            filter=Filter(
                must=[
                    FieldCondition(
                        key="metadata.source",
                        match=MatchValue(value=file_path)
                    )
                ]
            )
        ),
        wait=True
    )

    print("Document vectors deleted successfully!")