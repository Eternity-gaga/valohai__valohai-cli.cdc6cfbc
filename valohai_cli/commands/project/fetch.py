from logging import info, warning

import click

from valohai_cli.api import request
from valohai_cli.ctx import get_project
from valohai_cli.messages import success


@click.command()
def fetch() ->None:
    """
    Fetch new commits for the linked project.
    """
    project = get_project()
    if not project:
        warning('No project linked. Use "valohai project link" to link a project.')
        return
    
    info(f'Fetching commits for project: {project.name}')
    try:
        request('get', f'/api/v0/projects/{project.id}/fetch/')
        success('Successfully fetched new commits.')
    except Exception as e:
        warning(f'Failed to fetch commits: {e}')
