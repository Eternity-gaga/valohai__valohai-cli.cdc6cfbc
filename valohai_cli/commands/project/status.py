import click

from valohai_cli.api import request
from valohai_cli.ctx import get_project
from valohai_cli.models.project import Project
from valohai_cli.table import print_table


@click.command()
@click.option(
    "--summary/--no-summary",
    default=True,
    help="Show execution summary",
)
@click.option(
    "--incomplete/--no-incomplete",
    default=True,
    help="Show details of incomplete executions",
)
def status(summary: bool, incomplete: bool) -> None:
    """
    Get the general status of the linked project
    """
    project = get_project(require=True)
    project_data = request("get", f"/api/v0/projects/{project.id}/").json()

    click.secho(f"# Project {click.style(project.name, underline=True)}", bold=True)
    if "urls" in project_data:
        click.secho(f"  {project_data['urls']['display']}")
    click.secho("")

    if summary:
        print_execution_summary(project_data)
    if incomplete:
        print_incomplete_executions(project)


def print_incomplete_executions(project: Project) -> None:
    incomplete_executions = (
        request(
            "get",
            "/api/v0/executions/",
            params={
                "project": project.id,
                "status": "incomplete",
                "ordering": "counter",
            },
        )
        .json()
        .get("results", ())
    )
    if not incomplete_executions:
        return

    click.secho(f"## {len(incomplete_executions)} Incomplete Executions\n", bold=True)

    print_table(incomplete_executions, ["counter", "status", "step"], headers=["#", "Status", "Step"])


def print_execution_summary(project_data: dict) ->None:
    """Print execution statistics summary for the project"""
    if not project_data.get('execution_summary'):
        return
    
    summary = project_data['execution_summary']
    click.secho("## Execution Summary\n", bold=True)
    
    # Create a table with the execution status counts
    rows = [
        ("Completed", str(summary.get('completed', 0))),
        ("Failed", str(summary.get('failed', 0))),
        ("Incomplete", str(summary.get('incomplete', 0))),
        ("Total", str(summary.get('total', 0))),
    ]
    
    # Print the table with aligned columns
    for label, count in rows:
        click.echo(f"  {click.style(label + ':', bold=True)} {count}")
    
    click.echo()  # Add an empty line after the summary
