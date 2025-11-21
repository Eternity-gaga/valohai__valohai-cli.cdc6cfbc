from typing import Literal, Optional, Union, overload

import click

from valohai_cli.exceptions import NoProject
from valohai_cli.messages import success
from valohai_cli.models.project import Project
from valohai_cli.models.remote_project import RemoteProject
from valohai_cli.settings import settings
from valohai_cli.utils import get_project_directory

ProjectOrRemoteProject = Union[RemoteProject, Project]


@overload
def get_project(dir: Optional[str] = None, require: Literal[True] = True) -> ProjectOrRemoteProject: ...


@overload
def get_project(
    dir: Optional[str] = None,
    require: Literal[False] = False,
) -> Optional[ProjectOrRemoteProject]: ...


def get_project(dir: Optional[str]=None, require: bool=False) ->Optional[
    ProjectOrRemoteProject]:
    """
    Get the Valohai project object for a directory context.

    The directory tree is walked upwards to find an actual linked directory.

    :param dir: Directory (defaults to cwd)
    :param require: Raise an exception if no project is found
    :return: Project object, or None.
    """
    project_dir = get_project_directory(dir)
    if not project_dir:
        if require:
            raise NoProject()
        return None
    
    project_data = settings.get_project_link(project_dir)
    if not project_data:
        if require:
            raise NoProject()
        return None
    
    if 'id' in project_data:
        return RemoteProject(project_data)
    return Project(project_data)


def set_project_link(dir: str, project: dict, inform: bool = False) -> None:
    settings.set_project_link(dir, project)
    if inform:
        success(f'Linked {click.style(dir, bold=True)} to {click.style(project["name"], bold=True)}.')
