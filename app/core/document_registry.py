import sqlite3
from datetime import datetime
from app.core.config import BASE_DIR

DATABASE_PATH = BASE_DIR / "data" / "document_registry.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            document_id TEXT PRIMARY KEY,
            job_id TEXT,
            filename TEXT NOT NULL,
            file_path TEXT NOT NULL,
            file_type TEXT NOT NULL,
            uploaded_at TEXT NOT NULL,
            status TEXT DEFAULT 'queued',
            total_sections INTEGER DEFAULT 0,
            total_chunks INTEGER DEFAULT 0,
            error_message TEXT
        )
    """)

    connection.commit()
    connection.close()

    print("Document registry initialized successfully!")


def add_document(document_id, job_id, filename, file_path, file_type):
    connection = get_connection()
    cursor = connection.cursor()

    uploaded_at = datetime.now().isoformat(timespec="seconds")

    cursor.execute("""
        INSERT INTO documents (
            document_id, job_id, filename, file_path,
            file_type, uploaded_at, status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        document_id, job_id, filename, file_path,
        file_type, uploaded_at, "queued"
    ))

    connection.commit()
    connection.close()


def update_document_status(
    document_id,
    status,
    total_sections=0,
    total_chunks=0,
    error_message=None
):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE documents
        SET status = ?,
            total_sections = ?,
            total_chunks = ?,
            error_message = ?
        WHERE document_id = ?
    """, (
        status, total_sections, total_chunks,
        error_message, document_id
    ))

    connection.commit()
    connection.close()


def update_document_job(document_id, job_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE documents
        SET job_id = ?, status = 'queued', error_message = NULL
        WHERE document_id = ?
    """, (job_id, document_id))

    connection.commit()
    connection.close()


def get_document(document_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM documents WHERE document_id = ?",
        (document_id,)
    )

    document = cursor.fetchone()
    connection.close()

    return dict(document) if document else None


def get_all_documents():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM documents
        ORDER BY uploaded_at DESC
    """)

    documents = cursor.fetchall()
    connection.close()

    return [dict(document) for document in documents]


def delete_document_record(document_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM documents WHERE document_id = ?",
        (document_id,)
    )

    connection.commit()
    connection.close()