import click

from valohai_cli.api import request
from valohai_cli.ctx import get_project
from valohai_cli.git import get_current_commit
from valohai_cli.table import print_table


@click.command()
def commits() ->None:
    """
    List the commits for the linked project.
    """
    project = get_project()
    if not project:
        raise click.UsageError('No project linked. Link a project first.')
    
    commits = request('get', f'/api/v0/projects/{project.id}/commits/').json()['results']
    if not commits:
        click.echo('No commits found for this project.')
        return
    
    print_table(
        commits,
        columns=['identifier', 'message', 'created'],
        headers=['Commit', 'Message', 'Created'],
    )
