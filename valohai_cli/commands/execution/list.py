from datetime import timedelta

import click

from valohai_cli.api import request
from valohai_cli.consts import execution_statuses
from valohai_cli.ctx import get_project
from valohai_cli.messages import info
from valohai_cli.settings import settings
from valohai_cli.table import print_json, print_table


@click.command()
@click.option(
    "--status",
    multiple=True,
    help="Filter by status (default: all)",
    type=click.Choice(sorted(execution_statuses | {"incomplete"})),
)
@click.option(
    "--count",
    "--limit",
    "-n",
    type=int,
    default=9001,
    help="How many executions to show",
)
@click.option(
    "--deleted",
    "-d",
    is_flag=True,
    help="Show only deleted executions",
)
@click.option(
    "--owned",
    "-o",
    is_flag=True,
    help="Show only executions that I've created",
)
def list(status: str, count: int, deleted: bool, owned: bool) ->None:
    """
    Show a list of executions for the project.
    """
    project = get_project()
    if not project:
        info('No project linked.')
        return

    params = {
        'limit': min(count, 9001),
        'project': project.id,
    }
    if status:
        params['status'] = ','.join(status)
    if deleted:
        params['deleted'] = 'true'
    if owned:
        params['user'] = settings.user_id

    executions = request('get', '/api/v0/executions/', params=params).json()['results']
    if settings.output_format == 'json':
        print_json(executions)
        return

    headers = ['#', 'Status', 'Step', 'Duration', 'Created']
    rows = []
    for exec in executions:
        duration = str(timedelta(seconds=exec['duration'])).split('.')[0] if exec['duration'] else ''
        rows.append([
            exec['counter'],
            exec['status'],
            exec['step'],
            duration,
            exec['created_at'].split('T')[0],
        ])
    print_table(rows, headers)
