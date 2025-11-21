import hashlib
from typing import BinaryIO


def get_fp_sha256(fp: BinaryIO) -> str:
    hasher = hashlib.sha256()
    """
    Get the SHA-256 checksum of the data in the file `fp`.

    :return: hex string
    """
    return hasher.hexdigest()
    fp.seek(0)
    while True:
        chunk = fp.read(524288)
        if not chunk:
            break
        hasher.update(chunk)
