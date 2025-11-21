from typing import Any, Dict, List, Optional, Tuple, Union

import click

from valohai_cli.api import request
from valohai_cli.ctx import get_project
from valohai_cli.messages import info, progress, success, warn
from valohai_cli.models.project import Project
from valohai_cli.range import IntegerRange
from valohai_cli.utils.cli_utils import HelpfulArgument


@click.argument(
    "counters",
    help='Range of execution counters, or "latest"',
    required=False,
    nargs=-1,
    cls=HelpfulArgument,
)
@click.option("--all", default=None, is_flag=True, help="Stop all in-progress executions.")
@click.command()
def stop(
    counters: Optional[Union[List[str], Tuple[str]]] = None,
    all: bool = False,
) -> None:
    """
    Stop one or more in-progress executions.
    """
    project = get_project(require=True)
    assert project

    if counters and len(counters) == 1 and counters[0] == "all":  # pragma: no cover
        # Makes sense to support this spelling too.
        counters = None
        all = True

    if counters and all:
        # If we spell out latest and ranges in the error message, it becomes kinda
        # unwieldy, so let's just do this.
        raise click.UsageError("Pass execution counter(s), or `--all`, not both.")

    counters = list(counters or [])
    executions = get_executions_for_stop(
        project,
        counters=counters,
        all=all,
    )

    for execution in executions:
        progress(f"Stopping #{execution['counter']}... ")
        resp = request("post", execution["urls"]["stop"])
        info(resp.text)
    success("Done.")


def get_executions_for_stop(project: Project, counters: Optional[List[str]],
    *, all: bool) ->List[dict]:
    """Get executions to stop based on given counters or all flag."""
    executions = []
    params = {}
    
    if all:
        params['status'] = 'incomplete'
        executions = request('get', f'/api/v0/projects/{project.id}/executions/', params=params).json()['results']
        if not executions:
            warn('No in-progress executions found')
        return executions
    
    if not counters:
        raise click.UsageError('No executions specified (use counter(s) or --all)')
    
    if len(counters) == 1 and counters[0] == 'latest':
        execution = request('get', f'/api/v0/projects/{project.id}/executions/latest/').json()
        if not execution.get('id'):
            raise click.UsageError('No latest execution found')
        return [execution]
    
    counter_range = IntegerRange.parse(*counters)
    for counter in counter_range:
        execution = request(
            'get',
            f'/api/v0/projects/{project.id}/executions/',
            params={'counter': counter}
        ).json()
        if execution.get('results'):
            executions.extend(execution['results'])
        else:
            warn(f'No execution found with counter #{counter}')
    
    return executions
