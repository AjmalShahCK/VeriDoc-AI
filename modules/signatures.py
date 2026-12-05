
import os
import base64

from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.exceptions import InvalidSignature


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEY_DIR = os.path.join(BASE_DIR, "keys")

PRIVATE_KEY_PATH = os.path.join(KEY_DIR, "private_key.pem")
PUBLIC_KEY_PATH = os.path.join(KEY_DIR, "public_key.pem")


def generate_keys():
    os.makedirs(KEY_DIR, exist_ok=True)

    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048
    )

    public_key = private_key.public_key()

    with open(PRIVATE_KEY_PATH, "wb") as file:
        file.write(
            private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption()
            )
        )

    with open(PUBLIC_KEY_PATH, "wb") as file:
        file.write(
            public_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )
        )


def load_private_key():
    key_data = os.getenv("RSA_PRIVATE_KEY_B64")

    if key_data:
        key_bytes = base64.b64decode(key_data, validate=True)
    else:
        with open(PRIVATE_KEY_PATH, "rb") as file:
            key_bytes = file.read()

    return serialization.load_pem_private_key(
        key_bytes,
        password=None
    )


def load_public_key():
    key_data = os.getenv("RSA_PUBLIC_KEY_B64")

    if key_data:
        key_bytes = base64.b64decode(key_data, validate=True)
    else:
        with open(PUBLIC_KEY_PATH, "rb") as file:
            key_bytes = file.read()

    return serialization.load_pem_public_key(key_bytes)


def sign_data(data):
    private_key = load_private_key()

    signature = private_key.sign(
        data,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )

    return base64.b64encode(signature).decode("utf-8")


def verify_signature(data, signature):
    public_key = load_public_key()

    try:
        signature_bytes = base64.b64decode(
            signature,
            validate=True
        )

        public_key.verify(
            signature_bytes,
            data,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )

        return True

    except (InvalidSignature, ValueError):
        return False
