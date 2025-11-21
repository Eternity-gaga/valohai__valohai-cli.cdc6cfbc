from typing import Any, Dict, List, Optional
from uuid import UUID

import click
import valohai_yaml
from click.core import Option
from valohai_yaml.objs import File

from valohai_cli.api import request
from valohai_cli.commands.execution.run.dynamic_run_command import (
    generate_sanitized_options,
)
from valohai_cli.messages import error, success
from valohai_cli.models.project import Project
from valohai_cli.utils import (
    humanize_identifier,
    parse_environment_variable_strings,
    sanitize_option_name,
)

DATUM_URI_PREFIX = "datum://"


class CreationCommand(click.Command):
    """
    A dynamically-generated subcommand that has Click options for files for deployments.
    """

    def __init__(self, project: Project, deployment: Dict[str, Any],
        endpoint_names: List[str], commit: str, version_name: str,
        inherit_env_vars: bool=True, environment_variables: Optional[Dict[
        str, str]]=None) ->None:
        self.project = project
        self.deployment = deployment
        self.endpoint_names = endpoint_names
        self.commit = commit
        self.version_name = version_name
        self.inherit_env_vars = inherit_env_vars
        self.environment_variables = environment_variables or {}

        params = []
        for endpoint_name in endpoint_names:
            for file in deployment.get('files', []):
                if file.get('endpoint') == endpoint_name:
                    params.append(self.convert_file_to_option(endpoint_name, file))

        super().__init__(
            name=humanize_identifier(deployment['name']),
            params=params,
            callback=self.execute,
            help=f"Create a new version of the {deployment['name']} deployment",
        )

    def convert_file_to_option(self, endpoint_name: str, file: File) ->Option:
        name = file['name']
        option_name = f'--{sanitize_option_name(name)}'
        help_text = f"File for {endpoint_name} endpoint: {name}"
        if file.get('optional'):
            help_text += " (optional)"
        return click.Option(
            [option_name],
            required=not file.get('optional'),
            help=help_text,
        )

    def execute(self, **kwargs: Any) ->None:
        files = []
        for endpoint_name in self.endpoint_names:
            for file in self.deployment.get('files', []):
                if file.get('endpoint') == endpoint_name:
                    name = file['name']
                    option_name = sanitize_option_name(name)
                    if option_name in kwargs:
                        files.append({
                            'name': name,
                            'endpoint': endpoint_name,
                            'uri': kwargs[option_name],
                        })

        payload = {
            'commit': self.commit,
            'version_name': self.version_name,
            'files': files,
            'inherit_environment_variables': self.inherit_env_vars,
            'environment_variables': self.environment_variables,
        }

        response = request(
            method='post',
            url=f'/api/v0/deployments/{self.deployment["id"]}/versions/',
            data=payload,
        ).json()

        if 'id' in response:
            success(f"Created deployment version {response['id']}")
        else:
            error("Failed to create deployment version")
