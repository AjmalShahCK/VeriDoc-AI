
from database import get_db_connection


def save_document(
    document_id,
    original_filename,
    file_hash,
    extracted_text,
    digital_signature,
    signature_algorithm
):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO documents (
                    document_id, original_filename, file_hash, extracted_text,
                    digital_signature, signature_algorithm
                )
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                document_id, original_filename, file_hash, extracted_text,
                digital_signature, signature_algorithm
            ))
        conn.commit()
    finally:
        conn.close()


def get_document_by_id(document_id):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM documents WHERE document_id = %s",
                (document_id,)
            )
            row = cursor.fetchone()
            return dict(row) if row else None
    finally:
        conn.close()


def add_verification_history(filename, document_id, status, severity, sha256_actual):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO verification_history
                    (filename, document_id, status, severity, sha256_actual)
                VALUES (%s, %s, %s, %s, %s)
            """, (filename, document_id, status, severity, sha256_actual))
        conn.commit()
    finally:
        conn.close()


def get_verification_history(limit=100):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT checked_at, filename, document_id, status, severity
                FROM verification_history
                ORDER BY id DESC
                LIMIT %s
            """, (int(limit),))

            rows = cursor.fetchall()

            return [
                {
                    "ts": row["checked_at"],
                    "filename": row["filename"],
                    "doc_id": row["document_id"] or "-",
                    "status": row["status"],
                    "severity": row["severity"],
                }
                for row in rows
            ]
    finally:
        conn.close()
