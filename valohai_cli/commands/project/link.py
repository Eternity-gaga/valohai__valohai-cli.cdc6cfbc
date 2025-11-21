import contextlib
from typing import Any, List, Optional, Sequence

import click

from valohai_cli.api import request
from valohai_cli.commands.project.create import create_project, prompt_for_owner
from valohai_cli.consts import yes_option
from valohai_cli.ctx import get_project, set_project_link
from valohai_cli.messages import warn
from valohai_cli.utils import get_project_directory
from valohai_cli.utils.cli_utils import prompt_from_list


class NewProjectInstead(Exception):
    pass


def filter_projects(projects: Sequence[dict], spec: str) -> List[dict]:
    spec = str(spec).lower()
    return [
        project for project in projects if project["id"].lower() == spec or project["name"].lower() == spec
    ]


def choose_project(dir: str, spec: Optional[str]=None) ->Optional[dict]:
    """
    Choose a project, possibly interactively.

    :param dir: Directory (only used for prompts)
    :param spec: An optional search string
    :return: project object or None
    """
    projects = request('get', '/api/v0/projects/').json()['results']
    
    if spec:
        matching_projects = filter_projects(projects, spec)
        if not matching_projects:
            warn(f'No projects matching "{spec}"')
            return None
        if len(matching_projects) == 1:
            return matching_projects[0]
        projects = matching_projects
    
    if not projects:
        warn('No projects available')
        return None
    
    options = [
        {'value': project, 'label': f"{project['name']} (ID: {project['id']})"}
        for project in projects
    ]
    options.append({
        'value': None,
        'label': 'Create a new project instead',
    })
    
    try:
        project = prompt_from_list(
            options,
            f"Select project to link with {click.style(dir, bold=True)}",
            default=0,
        )
    except (click.Abort, EOFError):
        return None
    
    if not project:
        raise NewProjectInstead()
    
    return project


@click.command()
@click.argument("project", default=None, required=False)
@yes_option
def link(project: Optional[str], yes: bool) -> Any:
    """
    Link a directory with a Valohai project.
    """
    dir = get_project_directory()
    current_project = get_project(dir)
    if current_project and not yes:
        click.confirm(
            (
                f"{click.style(current_project.directory, bold=True)} is already linked to "
                f"project {click.style(current_project.name, bold=True)}; continue?"
            ),
            abort=True,
        )
    try:
        project_obj = choose_project(dir, spec=project)
        if not project_obj:
            return 1
        set_project_link(dir, project_obj, inform=True)
    except NewProjectInstead:
        name = click.prompt("Name the new project")
        owner = prompt_for_owner(command_prompt="Owner")
        if name:
            create_project(dir, name, yes=yes, owner=owner)
