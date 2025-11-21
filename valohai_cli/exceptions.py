from pprint import pformat
from typing import Any, Iterable, Optional, Union

import click
from click import ClickException
from requests.models import Response


class CLIException(ClickException):
    kind: str = "Error"
    color: str = "red"

    def __init__(self, message: str, kind: Optional[str] = None) -> None:
        super().__init__(message)
        self.kind = str(kind or self.kind)

    def show(self, file: Optional[Any] = None) -> None:
        formatted_message = self.format_message()
        if formatted_message and "\n" in formatted_message:
            # If there are newlines in the message, we'll format things a little differently.
            # Namely, the entire message is on a separate line, and to avoid "color fatigue",
            # it's not all red.
            click.secho(f"{self.kind}:", file=file, err=True, fg=self.color)
            click.secho(formatted_message, file=file, err=True)
        else:
            text = f"{self.kind}: {formatted_message}"
            click.secho(text, file=file, err=True, fg=self.color)

        hints = list(self.get_hints())
        if hints:
            click.secho("\nHint:", bold=True, err=True)
            for hint in hints:
                click.echo(f"* {hint}", err=True)

    def get_hints(self) -> Iterable[str]:
        return []


class APIError(CLIException):
    kind = 'API Error'

    def __init__(self, response: Response) -> None:
        """Initialize with a requests Response object"""
        self.response = response
        try:
            message = self.format_message()
        except Exception:
            message = f"HTTP {response.status_code}: {response.reason}"
        super().__init__(message)

    @property
    def error_json(self) -> Union[None, dict, list]:
        """Try to parse the response body as JSON"""
        try:
            return self.response.json()
        except ValueError:
            return None

    @property
    def code(self) -> Optional[Any]:
        """
        Attempt to retrieve a top-level error code from the response.
        Returns None if no code can be found.
        """
        error_data = self.error_json
        if isinstance(error_data, dict):
            return error_data.get('code') or error_data.get('error_code')
        return None

    def format_message(self) -> str:
        """Format the error message from the response"""
        error_data = self.error_json
        status = f"HTTP {self.response.status_code}"
        
        if error_data is None:
            return f"{status}: {self.response.reason or 'Unknown error'}"
            
        if isinstance(error_data, dict):
            message = error_data.get('message') or error_data.get('error') or str(error_data)
        else:
            message = str(error_data)
            
        return f"{status}: {message}"


class APINotFoundError(APIError):
    kind = "Not Found"


class ConfigurationError(CLIException, RuntimeError):
    kind = "Configuration Error"


class NotLoggedIn(ConfigurationError):
    pass


class NoProject(CLIException):
    color = "yellow"


class NoExecution(CLIException):
    color = "yellow"


class InvalidConfig(CLIException):
    pass


class PackageTooLarge(CLIException):
    pass


class APIConnectionError(CLIException):
    pass


class NoGitRepo(CLIException):
    color = "yellow"

    def __init__(self, directory: str) -> None:
        self.directory = directory
        super().__init__(f"{directory} is not a Git repository")


class NoCommit(ValueError, CLIException):
    color = "yellow"

    def __init__(self, directory: str) -> None:
        self.directory = directory
        super().__init__(f"{directory} has no commits")
