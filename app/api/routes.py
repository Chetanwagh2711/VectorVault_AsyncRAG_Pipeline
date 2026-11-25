from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel
from pathlib import Path
from uuid import uuid4
from app.evaluation.ragas_evaluator import evaluate_rag

import redis
from rq import Queue
from rq.job import Job
from rq.exceptions import NoSuchJobError

from app.core.config import (
    UPLOAD_DIR,
    VALKEY_URL
)

from app.core.document_registry import (
    initialize_database,
    add_document,
    update_document_status,
    update_document_job,
    get_all_documents,
    get_document,
    delete_document_record
)

from app.retrieval.vector_store import delete_document_vectors
from app.rag_pipeline import ask_question


router = APIRouter()

initialize_database()

redis_client = redis.Redis.from_url(VALKEY_URL)

document_queue = Queue(
    "document_processing_queue",
    connection=redis_client
)

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}


class QuestionRequest(BaseModel):
    question: str

class EvaluationRequest(BaseModel):
    question: str
    reference_answer: str    


@router.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "RAG backend is running"
    }


# ---------------------------------------
# DOCUMENT LIST
# ---------------------------------------

@router.get("/documents")
def get_documents():

    documents = get_all_documents()

    return {
        "total_documents": len(documents),
        "documents": documents
    }


# ---------------------------------------
# ASK QUESTION
# ---------------------------------------

@router.post("/ask")
def answer_question(request: QuestionRequest):

    try:
        return ask_question(request.question)

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


# ---------------------------------------
# DOCUMENT UPLOAD
# ---------------------------------------

@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):

    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided.")

    extension = Path(file.filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, DOCX and TXT files are supported."
        )

    try:
        document_id = str(uuid4())
        job_id = str(uuid4())

        unique_filename = f"{uuid4().hex}_{Path(file.filename).name}"
        file_path = UPLOAD_DIR / unique_filename

        contents = await file.read()

        if not contents:
            raise HTTPException(status_code=400, detail="Uploaded file is empty.")

        file_path.write_bytes(contents)

        add_document(
            document_id,
            job_id,
            file.filename,
            str(file_path),
            extension.replace(".", "").upper()
        )

        try:
            document_queue.enqueue(
                "app.workers.document_worker.process_document",
                str(file_path),
                document_id,
                job_id=job_id,
                job_timeout="30m"
            )

        except Exception as error:
            update_document_status(
                document_id,
                "failed",
                error_message=str(error)
            )
            raise

        return {
            "message": "Document uploaded successfully!",
            "document_id": document_id,
            "filename": file.filename,
            "job_id": job_id,
            "status": "queued"
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))

    finally:
        await file.close()


# ---------------------------------------
# JOB STATUS
# ---------------------------------------

@router.get("/jobs/{job_id}")
def get_job_status(job_id: str):

    try:
        job = Job.fetch(job_id, connection=redis_client)

        return {
            "job_id": job.id,
            "status": job.get_status(),
            "result": job.result
        }

    except NoSuchJobError:
        raise HTTPException(status_code=404, detail="Job not found")

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


# ---------------------------------------
# RETRY FAILED DOCUMENT
# ---------------------------------------

@router.post("/documents/{document_id}/retry")
def retry_document(document_id: str):

    document = get_document(document_id)

    if not document:
        raise HTTPException(status_code=404, detail="Document not found.")

    if document["status"] != "failed":
        raise HTTPException(
            status_code=400,
            detail="Only failed documents can be retried."
        )

    file_path = Path(document["file_path"])

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Original uploaded file not found."
        )

    new_job_id = str(uuid4())

    try:
        document_queue.enqueue(
            "app.workers.document_worker.process_document",
            str(file_path),
            document_id,
            job_id=new_job_id,
            job_timeout="30m"
        )

        update_document_job(document_id, new_job_id)

        return {
            "message": "Document retry submitted successfully!",
            "document_id": document_id,
            "job_id": new_job_id,
            "status": "queued"
        }

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


# ---------------------------------------
# DELETE DOCUMENT
# ---------------------------------------

@router.delete("/documents/{document_id}")
def delete_document(document_id: str):

    document = get_document(document_id)

    if not document:
        raise HTTPException(status_code=404, detail="Document not found.")

    if document["status"] == "processing":
        raise HTTPException(
            status_code=400,
            detail="Cannot delete a document while it is processing."
        )

    try:
        # Delete vectors from Qdrant.
        delete_document_vectors(document["file_path"])

        # Delete original uploaded file.
        file_path = Path(document["file_path"])

        if file_path.exists():
            file_path.unlink()

        # Delete SQLite record.
        delete_document_record(document_id)

        return {
            "message": "Document deleted successfully!",
            "document_id": document_id
        }

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))

# ---------------------------------------
# RAGAS EVALUATION API
# ---------------------------------------

@router.post("/evaluate")
def evaluate_application(request: EvaluationRequest):

    try:

        # STEP 1: Generate RAG answer.
        result = ask_question(request.question)

        # STEP 2: Extract retrieved contexts.
        contexts = [
            source["content"]
            for source in result["sources"]
        ]

        if not contexts:
            raise HTTPException(
                status_code=400,
                detail="No retrieved contexts available for evaluation."
            )

        # STEP 3: Evaluate using RAGAS.
        evaluation = evaluate_rag(
            question=request.question,
            answer=result["answer"],
            contexts=contexts,
            reference_answer=request.reference_answer
        )

        return {
            "rag_answer": result["answer"],
            "sources": result["sources"],
            "evaluation": evaluation
        }

    except HTTPException:
        raise

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )    