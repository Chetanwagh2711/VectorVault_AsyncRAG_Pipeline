from langchain_huggingface import HuggingFaceEmbeddings

from app.core.config import EMBEDDING_MODEL


# Initialize the Hugging Face embedding model.
# The model is downloaded automatically the first time.
embedding_model = HuggingFaceEmbeddings(
    model_name=EMBEDDING_MODEL,
    model_kwargs={
        "device": "cpu"
    },
    encode_kwargs={
        "normalize_embeddings": True
    }
)


def get_embedding_model():
    """
    Return the initialized embedding model.
    """
    return embedding_model


def generate_embeddings(texts):
    """
    Convert a list of text strings into numerical vectors.

    Args:
        texts: List of text strings.

    Returns:
        List of embedding vectors.
    """

    vectors = embedding_model.embed_documents(texts)

    print(f"Successfully generated {len(vectors)} embeddings!")

    return vectors


if __name__ == "__main__":

    # Sample text for testing.
    sample_texts = [
        "Artificial Intelligence is transforming industries.",
        "Machine Learning is a subset of Artificial Intelligence.",
        "Deep Learning uses neural networks."
    ]

    # Generate embeddings.
    vectors = generate_embeddings(sample_texts)

    # Display embedding information.
    print("\nNumber of vectors:", len(vectors))

    print("Dimensions of first vector:", len(vectors[0]))

    print("\nFirst 10 values:")
    print(vectors[0][:10])