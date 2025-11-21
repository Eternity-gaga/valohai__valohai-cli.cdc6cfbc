from typing import Any, Callable, List, Optional

import click
from click import prompt
from click.core import Context

from valohai_cli.api import request
from valohai_cli.consts import yes_option
from valohai_cli.ctx import get_project, set_project_link
from valohai_cli.exceptions import APIError, APINotFoundError
from valohai_cli.messages import info, success, warn
from valohai_cli.utils import compact_dict, get_project_directory

OWNER_HELP = (
    "The owner for the project. Either the name of an organization you belong to, "
    "or an organization and team, e.g. `myorg:team`."
)


def create_project(directory: str, name: str, description: str='', owner:
    Optional[str]=None, link: bool=True, yes: bool=False) ->None:
    """
    Internal API for creating a project.
    """
    data = compact_dict({
        'name': name,
        'description': description,
        'owner': owner,
    })
    
    try:
        project = request('post', '/api/v0/projects/', json=data).json()
        success(f'Created project {project["name"]} (ID: {project["id"]})')
    except APIError as ae:
        raise click.ClickException(f'Project creation failed: {ae}')
    
    if link:
        if not yes:
            click.confirm(f'Link current directory to project {project["name"]}?', abort=True)
        set_project_link(directory, project['id'])
        info(f'Linked {directory} to project {project["name"]}')
    elif get_project(directory):
        warn('Project already linked in this directory, not changing the link')


def prompt_for_owner(
    *,
    command_prompt: str,
    value_proc: Optional[Callable[[Any], Any]] = None,
) -> Optional[str]:
    try:
        options: List[str] = request("get", "/api/v0/projects/ownership_options/").json()
    except APINotFoundError:  # Endpoint not there, ah well!
        return None
    except APIError as ae:
        warn(f"Unable to retrieve ownership options: {ae}")
        return None
    if not options:
        return None
    if len(options) == 1:
        return options[0]
    print("Who should own this project? The options available to you are:")
    for option in options:
        print(f" * {option}")
    return str(
        prompt(
            command_prompt,
            default=options[0],
            type=click.Choice(options),
            show_choices=False,
            value_proc=value_proc,
        ),
    )


class OwnerOptionsOption(click.Option):
    def prompt_for_value(self, ctx: Context) -> Optional[str]:
        return prompt_for_owner(
            command_prompt=self.prompt or "Owner",
            value_proc=lambda x: self.process_value(ctx, x),
        )


@click.command()
@click.option(
    "--name",
    "-n",
    prompt="Project name",
    required=True,
    help="The name for the project.",
)
@click.option(
    "--description",
    "-d",
    default="",
    required=False,
    help="The description for the project.",
)
@click.option(
    "--owner",
    "-o",
    prompt="Owner",
    required=False,
    help=OWNER_HELP,
    cls=OwnerOptionsOption,
)
@click.option(
    "--link/--no-link",
    "-l",
    default=True,
    help="Link the directory to the newly created project? Default yes.",
)
@yes_option
def create(name: str, description: str, link: bool, owner: Optional[str], yes: bool) -> None:
    """Create a new project and optionally link it to the directory."""
    create_project(
        directory=get_project_directory(),
        name=name,
        description=description,
        link=link,
        owner=owner,
        yes=yes,
    )
