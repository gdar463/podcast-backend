import base64
import hashlib
import os
import re
import urllib.parse

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.asymmetric.rsa import RSAPrivateKey

from config import config

pss = padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.MAX_LENGTH)


def get_auth_url(rsa_key: RSAPrivateKey) -> str:
    nonce = hashlib.sha256(os.urandom(1024)).hexdigest()
    state = f"nonce={nonce}"
    token = str(
        base64.encodebytes(rsa_key.sign(bytes(state, "UTF-8"), pss, hashes.SHA256())),
        "utf-8",
    )
    state = urllib.parse.quote(f"{state}&token={token}")
    return re.sub(
        r"\s",
        "",
        f"""{config.GOOGLE_AUTH_URL}?
            response_type=code&
            client_id={config.GCLOUD_CLIENT_ID}&
            scope={config.GCLOUD_AUTH_SCOPE}&
            redirect_uri={config.GCLOUD_CLIENT_REDIRECT}&
            state={state}&
            nonce={nonce}&
            hd={config.GCLOUD_AUTH_HD}""",
    )


def verify_state(rsa_key: RSAPrivateKey, state: str) -> bool:
    public_key = rsa_key.public_key()

    state = urllib.parse.unquote(state)
    parts = state.split("&token=")
    signed = parts[0].encode()
    token = base64.decodebytes(parts[1].encode())

    try:
        public_key.verify(token, signed, pss, hashes.SHA256())
    except Exception:
        return False
    return True
