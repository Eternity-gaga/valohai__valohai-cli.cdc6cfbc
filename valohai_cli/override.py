import os
from typing import Optional

import click

from valohai_cli.consts import default_app_host
from valohai_cli.messages import info
from valohai_cli.settings import settings


def configure_token_login(host: Optional[str], token: str) ->None:
    """Configure token-based login for the Valohai CLI.
    
    Args:
        host: The Valohai host URL to use (optional, will use default if not provided)
        token: The authentication token to use
    """
    if not host:
        host = default_app_host
    settings.token = token
    settings.host = host


def configure_project_override(project_id: str, mode: Optional[str], directory: Optional[str] = None) -> None:
    if not directory:
        directory = os.getcwd()
    if not mode:
        yaml_filename = os.path.join(directory, "valohai.yaml")
        if os.path.isfile(yaml_filename):
            info(f"{yaml_filename} exists, assuming local project")
            mode = "local"
        else:
            info(f"{yaml_filename} does not exist, assuming remote project")
            mode = "remote"
    if not settings.set_override_project(project_id, directory=directory, mode=mode):
        raise click.Abort()
