import click

from valohai_cli.api import request
from valohai_cli.ctx import get_project
from valohai_cli.messages import info
from valohai_cli.settings import settings
from valohai_cli.table import print_json, print_table


@click.command()
@click.option(
    "--count",
    "--limit",
    "-n",
    type=int,
    default=100,
    help="How many aliases to show",
)
def list(count: int) ->None:
    """
    Show a list of data aliases in the project.
    """
    project = get_project()
    if not project:
        info('No project selected.')
        return
    params = {'limit': count}
    aliases = request('get', f'/api/v0/projects/{project.id}/aliases/', params=params).json()
    if settings.output_format == 'json':
        print_json(aliases)
        return
    print_table(
        aliases['results'],
        columns=['name', 'description', 'created'],
        headers=['Name', 'Description', 'Created'],
    )
