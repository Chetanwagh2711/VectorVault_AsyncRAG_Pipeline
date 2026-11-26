from langchain_qdrant import QdrantVectorStore

from app.core.config import (
    QDRANT_URL,
    QDRANT_API_KEY,
    QDRANT_COLLECTION
)

from app.ingestion.embeddings import get_embedding_model


def store_chunks(chunks):

    embedding_model = get_embedding_model()

    vector_store = QdrantVectorStore.from_documents(
        documents=chunks,
        embedding=embedding_model,
        url=QDRANT_URL,
        api_key=QDRANT_API_KEY,
        collection_name=QDRANT_COLLECTION
    )

    print("Successfully stored document chunks in Qdrant!")

    return vector_store