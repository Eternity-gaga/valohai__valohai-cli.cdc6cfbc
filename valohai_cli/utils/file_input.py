import json
import os
from typing import Any

import yaml

from valohai_cli.exceptions import CLIException


def read_data_file(path: str) -> Any:
    """TODO: Implement this function"""
    if not os.path.isfile(path):
        raise CLIException(f'File does not exist: {path}')
    
    with open(path, 'r') as f:
        content = f.read()
    
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        try:
            return yaml.safe_load(content)
        except yaml.YAMLError:
            raise CLIException(f'File is neither valid JSON nor YAML: {path}')
