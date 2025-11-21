from typing import Optional

from valohai_yaml.objs.config import Config

from valohai_cli.models.project import Project


class RemoteProject(Project):
    is_remote = True

    def get_config(self, commit_identifier: Optional[str]=None, yaml_path:
        Optional[str]=None) ->Config:
        """TODO: Implement this function"""
        params = {}
        if commit_identifier:
            params['commit'] = commit_identifier
        if yaml_path:
            params['path'] = yaml_path
    
        response = self.api_client.get(
            f'/api/v0/projects/{self.id}/yaml/',
            params=params,
        )
        response.raise_for_status()
        return Config.parse(response.text)

    def get_config_filename(
        self,
        yaml_path: Optional[str] = None,
    ) -> str:  # pragma: no cover  # typing: ignore[override]
        raise NotImplementedError("RemoteProject.get_config_filename() should never get called")
