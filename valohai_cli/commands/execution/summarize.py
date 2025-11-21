from typing import Dict, List, Sequence

import click

from valohai_cli.ctx import get_project
from valohai_cli.models.project import Project
from valohai_cli.range import IntegerRange
from valohai_cli.table import print_table
from valohai_cli.utils import subset_keys


def download_execution_data(project: Project, counters: Sequence[str]) -> Dict[str, dict]:
    executions = {}
    with click.progressbar(
        IntegerRange.parse(counters).as_set(),
        label="fetching information",
    ) as counter_iter:
        for counter in counter_iter:
            execution = project.get_execution_from_counter(
                counter=counter,
                params={
                    "exclude": "metadata,events,tags",
                },
            )
            executions[execution["id"]] = execution
    return executions


@click.command()
@click.argument("counters", required=True, nargs=-1)
def summarize(counters: List[str]) ->None:
    """
    Summarize execution metadata.

    Use the global `--table-format` switch to output JSON/TSV/CSV/...
    """
    project = get_project()
    executions = download_execution_data(project, counters)
    
    if not executions:
        click.echo("No executions found", err=True)
        return
    
    # Prepare table data
    table_data = []
    for execution in executions.values():
        table_data.append({
            'Counter': execution.get('counter'),
            'ID': execution.get('id'),
            'Status': execution.get('status'),
            'Step': execution.get('step'),
            'Created': execution.get('created'),
        })
    
    print_table(table_data)
