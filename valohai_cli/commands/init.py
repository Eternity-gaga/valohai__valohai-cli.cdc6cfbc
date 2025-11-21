import os
import shutil
import sys
from typing import Optional

import click

from valohai_cli.api import get_host_and_token
from valohai_cli.commands.project.create import create
from valohai_cli.commands.project.link import link
from valohai_cli.ctx import get_project
from valohai_cli.exceptions import NotLoggedIn
from valohai_cli.messages import error, warn
from valohai_cli.models.project import Project
from valohai_cli.utils import get_project_directory
from valohai_cli.yaml_wizard import yaml_wizard

DONE_TEXT = """
All done! You can now create an ad-hoc execution with
  $ {command}
to see that everything works as it should.
For better repeatability, we recommend that your code
is in a Git repository; you can link the repository
to the project in the Valohai webapp.

Happy (machine) learning!
"""


@click.command()
def init() ->None:
    """
    Interactively initialize a Valohai project.
    """
    try:
        get_host_and_token()
    except NotLoggedIn:
        error('You need to be logged in to initialize a project. Use `vh login` first.')
        sys.exit(1)

    cwd = os.getcwd()
    project = get_project(cwd)
    if project:
        click.echo(f'This directory is already linked to project: {project.name}')
        if click.confirm('Would you like to create a new valohai.yaml anyway?', default=False):
            yaml_wizard(cwd)
        return

    project = link_or_create_prompt(cwd)
    if not project:
        return

    yaml_path = os.path.join(cwd, 'valohai.yaml')
    if os.path.exists(yaml_path):
        if not click.confirm('A valohai.yaml already exists. Would you like to overwrite it?', default=False):
            return

    yaml_wizard(cwd)
    click.echo(DONE_TEXT.format(command='vh exec run'))


def link_or_create_prompt(cwd: str) -> Optional[Project]:
    while True:
        response = (
            click.prompt(
                "Do you want to link this directory to a pre-existing project, or create a new one? [l/c]\n"
                "If you'd prefer to do neither at this point, respond [n].",
            )
            .lower()
            .strip()
        )
        if response.startswith("l"):
            link.main(prog_name="vh-link", args=[], standalone_mode=False)
        elif response.startswith("c"):
            create.main(prog_name="vh-create", args=[], standalone_mode=False)
        elif response.startswith("n"):
            click.echo(
                "Okay, skipping linking or creating a project for the time being.\n"
                "You can do that later with `vh project link` or `vh project create`.",
            )
            return None
        else:
            warn("Sorry, I couldn't understand that.")
            continue
        project = get_project(cwd)
        if not project:
            error("Oops, looks like something went wrong.")
            sys.exit(2)
        return project
