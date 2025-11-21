import json
import os
from typing import Any

import yaml

from valohai_cli.exceptions import CLIException


def read_data_file(path: str) -> Any:
    ext = os.path.splitext(path)[-1].lower()
    raise CLIException(f"Unable to load file {path}: not sure how to load {ext} files")
