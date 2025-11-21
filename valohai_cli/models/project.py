import io
import os
from typing import List, Optional, TextIO, Union

import valohai_yaml
from click import BadParameter
from valohai_yaml.objs.config import Config

from valohai_cli.api import request
from valohai_cli.exceptions import APIError, InvalidConfig, NoExecution
from valohai_cli.git import get_file_at_commit


class Project:
    is_remote = False

    def __init__(self, data: dict, directory: str) -> None:
        """Initialize the project with data and directory."""
        self.data = data
        self.directory = directory

    @property
    def id(self) -> str:
        """Get the project ID."""
        return self.data.get('id', '')

    @property
    def name(self) -> str:
        """Get the project name."""
        return self.data.get('name', '')

    def get_config(self, commit_identifier: Optional[str] = None, yaml_path: Optional[str] = None) -> Config:
        """
        Get the `valohai_yaml.Config` object from the current working directory,
        or a given commit.

        :param commit_identifier: Hexadecimal commit identifier; optional.
        :param yaml_path: Override of the project's `yaml_path`; optional.
        :return: valohai_yaml.Config
        """
        if commit_identifier:
            commit = self.load_full_commit(commit_identifier)
            config_data = commit.get('config', {})
            if not config_data:
                raise InvalidConfig("Commit has no config data")
            return self._parse_config(io.StringIO(config_data), f'commit {commit_identifier}')
        
        config_filename = self.get_config_filename(yaml_path)
        try:
            with open(config_filename, 'r') as infp:
                return self._parse_config(infp, config_filename)
        except IOError as err:
            raise InvalidConfig(f"Could not read {config_filename}: {err}")

    def _parse_config(self, config_fp: TextIO, filename: str = '<config file>') -> Config:
        """Parse the configuration file."""
        try:
            return valohai_yaml.parse(config_fp)
        except Exception as err:
            raise InvalidConfig(f"Could not parse {filename}: {err}")

    def get_config_filename(self, yaml_path: Optional[str] = None) -> str:
        """Get the config file path."""
        return os.path.join(self.directory, yaml_path or self.get_yaml_path())

    def get_yaml_path(self) -> str:
        """Get the YAML path from project data."""
        return self.data.get('yaml_path', 'valohai.yaml')

    def get_execution_from_counter(self, counter: Union[int, str], params: Optional[dict] = None) -> dict:
        """Get execution details by counter."""
        params = params or {}
        params['counter'] = counter
        try:
            return request('get', f'/api/v0/projects/{self.id}/executions/', params=params).json()['results'][0]
        except (APIError, IndexError):
            raise NoExecution(f"No execution with counter {counter}")

    def load_commit_list(self) -> List[dict]:
        """
        Get a list of non-adhoc commits, newest first.
        """
        response = request('get', f'/api/v0/projects/{self.id}/commits/', params={'adhoc': 'false'})
        return response.json().get('results', [])

    def resolve_commits(self, commit_identifier: Optional[str] = None) -> List[dict]:
        """
        Resolve a commit identifier to a list of matching commit dicts.
        """
        commits = self.load_commit_list()
        if not commits:
            raise IndexError("No commits found")
        
        if not commit_identifier:
            return [commits[0]]
            
        matching = [c for c in commits if c['identifier'] == commit_identifier]
        if matching:
            return matching
            
        matching = [c for c in commits if c['identifier'].startswith(commit_identifier)]
        if matching:
            return matching
            
        raise KeyError(f"No commit matching {commit_identifier}")

    def load_full_commit(self, identifier: Optional[str] = None) -> dict:
        """
        Load the commit object including config data.
        """
        url = f'/api/v0/projects/{self.id}/commits/'
        if identifier:
            url = f'{url}{identifier}/'
        return request('get', url).json()

    def refresh_details(self) -> None:
        """
        Refresh the project details from the API.
        """
        self.data = request('get', f'/api/v0/projects/{self.id}/').json()

    def __str__(self) -> str:
        """String representation of the project."""
        return f'{self.name} ({self.id})'
