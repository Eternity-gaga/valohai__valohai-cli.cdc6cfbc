import sys
from typing import Sequence

import click

from valohai_cli.api import request
from valohai_cli.ctx import get_project
from valohai_cli.exceptions import APIError
from valohai_cli.messages import progress, success, warn
from valohai_cli.models.project import Project
from valohai_cli.range import IntegerRange


@click.argument("counters", required=False, nargs=-1)
@click.option("--purge-outputs/--no-purge-outputs", help="purge outputs of the executions too")
@click.command()
def delete(counters: Sequence[str], purge_outputs: bool = False) -> None:
    """
    Delete one or more executions, optionally purging their outputs as well.
    """
    project = get_project(require=True)
    assert project

    n = 0
    for counter in sorted(IntegerRange.parse(counters).as_set()):
        if delete_execution(project, counter, purge_outputs):
            n += 1
    if n:
        success(f"Deleted {n} executions.")
    else:
        warn("Nothing was deleted.")
        sys.exit(1)


def delete_execution(project: Project, counter: int, purge_outputs: bool=False
    ) ->bool:
    """TODO: Implement this function"""
    try:
        progress(f'Deleting execution #{counter} (purge_outputs={purge_outputs})')
        request(
            method='delete',
            url=f'/api/v0/executions/{counter}/',
            params={
                'project': project.id,
                'purge_outputs': 'true' if purge_outputs else 'false',
            }
        )
        return True
    except APIError as ae:
        if ae.response.status_code == 404:
            warn(f'Execution #{counter} not found')
        else:
            warn(f'Error deleting execution #{counter}: {ae}')
        return False
