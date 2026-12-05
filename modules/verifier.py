import os

from modules.hashing import calculate_hash
from modules.signatures import verify_signature
from modules.qr_handler import read_qr
from modules.issuer import create_verification_payload
from models import get_document_by_id
from modules.text_extractor import extract_text, extract_text_ocr
from modules.semantic_comparator import compare_documents


def verify_document(pdf_path, qr_image_path):
    if not os.path.isfile(pdf_path):
        raise FileNotFoundError("PDF file not found.")

    if not os.path.isfile(qr_image_path):
        raise FileNotFoundError("QR image not found.")

    # 1. Calculate uploaded document hash
    uploaded_hash = calculate_hash(pdf_path)

    # 2. Read QR code
    document_id = read_qr(qr_image_path)

    if not document_id:
        return {
            "status": "INVALID",
            "message": "QR code could not be detected."
        }

    # 3. Retrieve original document record
    original = get_document_by_id(document_id)

    if not original:
        return {
            "status": "INVALID",
            "message": "Document record not found."
        }

    # 4. Reconstruct signed payload
    payload = create_verification_payload(
        original["document_id"],
        original["original_filename"],
        original["file_hash"]
    )

    # 5. Verify digital signature
    signature_valid = verify_signature(
        payload,
        original["digital_signature"]
    )

    if not signature_valid:
        return {
            "status": "INVALID",
            "message": "Digital signature verification failed."
        }

    # 6. Compare file hashes
    hash_matches = uploaded_hash == original["file_hash"]

    if hash_matches:
        return {
            "status": "AUTHENTIC",
            "message": "Document is authentic.",
            "document_id": document_id,
            "signature_valid": True,
            "hash_matches": True
        }

    # 7. Extract submitted document text
    submitted_text = extract_text(pdf_path)

    if not submitted_text:
        submitted_text = extract_text_ocr(pdf_path)

    if not submitted_text:
        return {
            "status": "INCONCLUSIVE",
            "message": "Could not extract text for comparison.",
            "document_id": document_id,
            "signature_valid": True,
            "hash_matches": False
        }

    # 8. Perform semantic comparison
    semantic_result = compare_documents(
        original["extracted_text"],
        submitted_text
    )

    # 9. Determine overall result
    semantic_status = semantic_result.get("overall_status")

    if semantic_status == "MISMATCH":
        status = "ALTERED"
        message = "Substantive document differences were detected."

    elif semantic_status == "MATCH":
        status = "CONTENT_MATCH_FILE_CHANGED"
        message = "Document content appears to match, but the file itself has changed."

    else:
        status = "INCONCLUSIVE"
        message = "Could not determine whether the document content matches."

    return {
        "status": status,
        "message": message,
        "document_id": document_id,
        "signature_valid": True,
        "hash_matches": False,
        "semantic_analysis": semantic_result
    }