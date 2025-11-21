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


def create_project(
    directory: str,
    name: str,
    description: str = "",
    owner: Optional[str] = None,
    link: bool = True,
    yes: bool = False,
) -> None:
    """
    Internal API for creating a project.
    """
    project_data = request(
        "post",
        "/api/v0/projects/",
        data=compact_dict({
            "name": name,
            "description": description,
            "owner": owner,
        }),
    ).json()
    long_name = f"{project_data['owner']['username']}/{project_data['name']}"
    success(f"Project {long_name} created.")
    if link:
        current_project = get_project(directory)
        if current_project and not yes:  # noqa: SIM102
            if not click.confirm(
                f"The directory is already linked to {current_project.name}. Override that?",
            ):
                return
        set_project_link(directory, project_data, inform=True)
    else:
        info("Links left alone.")


def prompt_for_owner(*, command_prompt: str, value_proc: Optional[Callable[
    [Any], Any]]=None) ->Optional[str]:
    """Prompt for project owner with optional value processing.
    
    Args:
        command_prompt: The prompt text to display to the user
        value_proc: Optional function to process the input value
    
    Returns:
        The processed owner string or None if no input
    """
    value = click.prompt(command_prompt, default="", show_default=False)
    if not value.strip():
        return None
    if value_proc:
        try:
            return value_proc(value)
        except Exception:
            warn(f"Invalid owner value: {value}")
            return None
    return value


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
