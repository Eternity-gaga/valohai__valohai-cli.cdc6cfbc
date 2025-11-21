import hashlib
from typing import BinaryIO


def get_fp_sha256(fp: BinaryIO) ->str:
    """
    Get the SHA-256 checksum of the data in the file `fp`.

    :return: hex string
    """
    sha256_hash = hashlib.sha256()
    # Read the file in chunks to handle large files
    for chunk in iter(lambda: fp.read(4096), b''):
        sha256_hash.update(chunk)
    return sha256_hash.hexdigest()
