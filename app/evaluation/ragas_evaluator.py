import asyncio
from ragas.embeddings.base import embedding_factory

from openai import AsyncOpenAI
from ragas.llms import llm_factory

from ragas.metrics.collections import (
    Faithfulness,
    AnswerRelevancy,
    ContextPrecision,
    ContextRecall
)

from app.core.config import GROQ_API_KEY


# Connect RAGAS to Groq using its OpenAI-compatible API
groq_client = AsyncOpenAI(
    api_key=GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1"
)

# Create RAGAS-compatible evaluator LLM
evaluator_llm = llm_factory(
    model="openai/gpt-oss-120b",
    provider="openai",
    client=groq_client
)

# Use the same Hugging Face embedding model as the RAG application
evaluator_embeddings = embedding_factory(
    provider="huggingface",
    model="sentence-transformers/all-MiniLM-L6-v2"
)


async def evaluate_rag_async(
    question,
    answer,
    contexts,
    reference_answer
):

    # Initialize evaluation metrics
    faithfulness = Faithfulness(llm=evaluator_llm)

    answer_relevancy = AnswerRelevancy(
    llm=evaluator_llm,
    embeddings=evaluator_embeddings
)

    context_precision = ContextPrecision(
        llm=evaluator_llm
    )

    context_recall = ContextRecall(
        llm=evaluator_llm
    )

    # Calculate scores
    faithfulness_result = await faithfulness.ascore(
        user_input=question,
        response=answer,
        retrieved_contexts=contexts
    )

    relevancy_result = await answer_relevancy.ascore(
    user_input=question,
    response=answer
)

    precision_result = await context_precision.ascore(
        user_input=question,
        retrieved_contexts=contexts,
        reference=reference_answer
    )

    recall_result = await context_recall.ascore(
        user_input=question,
        retrieved_contexts=contexts,
        reference=reference_answer
    )

    return {
        "faithfulness": faithfulness_result.value,
        "answer_relevancy": relevancy_result.value,
        "context_precision": precision_result.value,
        "context_recall": recall_result.value
    }


def evaluate_rag(question, answer, contexts, reference_answer):

    return asyncio.run(
        evaluate_rag_async(
            question,
            answer,
            contexts,
            reference_answer
        )
    )