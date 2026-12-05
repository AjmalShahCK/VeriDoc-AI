import os
import uuid
import json

from modules.hashing import calculate_hash
from modules.signatures import sign_data
from modules.qr_handler import generate_qr
from modules.text_extractor import extract_text, extract_text_ocr
from models import save_document


#Creating Document ID
def generate_document_id():
    return "VERIDOC-" + str(uuid.uuid4())

#Creating Verification Payload
def create_verification_payload(document_id, filename, file_hash):
    payload = {
        "document_id": document_id,
        "filename": filename,
        "file_hash": file_hash
    }

    return json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":")
    ).encode("utf-8")

#Creating issue_document function
def issue_document(pdf_path, original_filename=None):
    if not os.path.isfile(pdf_path):
        raise FileNotFoundError("PDF file not found.")

    filename = original_filename or os.path.basename(pdf_path)

    # 1. Generate a unique document ID
    document_id = generate_document_id()

    # 2. Calculate SHA-256 hash
    file_hash = calculate_hash(pdf_path)

    # 3. Extract PDF text
    extracted_text = extract_text(pdf_path)

    # 4. Use OCR if normal extraction returns no text
    if not extracted_text:
        extracted_text = extract_text_ocr(pdf_path)

    if not extracted_text:
        raise ValueError("Could not extract text from the PDF.")

    # 5. Create verification payload
    payload = create_verification_payload(
        document_id,
        filename,
        file_hash
    )

    # 6. Digitally sign the payload
    signature = sign_data(payload)

    # 7. Generate QR code
    qr_path = os.path.join(
        "generated",
        f"{document_id}.png"
    )

    os.makedirs("generated", exist_ok=True)

    generate_qr(document_id, qr_path)

    # 8. Save document record in database
    save_document(
        document_id,
        filename,
        file_hash,
        extracted_text,
        signature,
        "RSA-PSS-SHA256"
    )

    return {
        "document_id": document_id,
        "filename": filename,
        "file_hash": file_hash,
        "qr_path": qr_path,
        "message": "Document issued successfully."
    }