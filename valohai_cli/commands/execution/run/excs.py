from typing import Iterable

import click

from valohai_cli.exceptions import APIError
from valohai_cli.utils.api_error_utils import find_error


class ExecutionCreationAPIError(APIError):
    def get_hints(self) ->Iterable[str]:
        """TODO: Implement this function"""
        return [
            "Check that all required parameters are provided and valid",
            "Verify you have sufficient permissions to create executions",
            "Check if you've reached your execution quota limit",
            "Ensure the project and environment you're targeting exist",
            "Validate your input files and parameters match the execution requirements",
        ]
