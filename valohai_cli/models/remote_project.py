from typing import Optional

from valohai_yaml.objs.config import Config

from valohai_cli.models.project import Project


class RemoteProject(Project):
    is_remote = True

    def get_config(self, commit_identifier: Optional[str]=None, yaml_path:
        Optional[str]=None) ->Config:
        """Fetch configuration from the remote project.
        
        Args:
            commit_identifier: Optional commit identifier to get specific version
            yaml_path: Optional path to the config file
        Returns:
            Config: The loaded configuration object
        """
        config_filename = self.get_config_filename(yaml_path)
        if commit_identifier:
            return self.api.get_config(commit_identifier, config_filename)
        return self.api.get_config(config_filename)

    def get_config_filename(self, yaml_path: Optional[str]=None) ->str:
        """Get the configuration filename.
        
        Args:
            yaml_path: Optional custom path to the config file
        Returns:
            str: The configuration filename
        """
        return yaml_path or 'valohai.yaml'
