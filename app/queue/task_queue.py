import redis

from rq import Queue

# Import the function that our worker will execute.
from app.workers.document_worker import process_document


# Connect Python to Valkey.
# Valkey supports the Redis protocol.
redis_client = redis.Redis(
    host="localhost",
    port=6379,
    db=0,
    decode_responses=True
)


# Create a queue named document_processing_queue.
# RQ will manage jobs inside this queue.
document_queue = Queue(
    "document_processing_queue",
    connection=redis_client
)


# Function to submit document-processing jobs.
def add_document_task(document_name):

    # Enqueue sends the function and its arguments to RQ.
    # The function will execute later in a background worker.
    job = document_queue.enqueue(
        process_document,
        document_name
    )

    print(f"Job submitted successfully!")
    print(f"Document: {document_name}")
    print(f"Job ID: {job.id}")


# Main function
if __name__ == "__main__":

    # Submit three document-processing jobs.
    add_document_task("document1.pdf")
    add_document_task("document2.pdf")
    add_document_task("document3.pdf")