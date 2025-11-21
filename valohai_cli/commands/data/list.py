import math

import click

from valohai_cli.api import request
from valohai_cli.ctx import get_project
from valohai_cli.messages import info
from valohai_cli.settings import settings
from valohai_cli.table import print_json, print_table


def convert_size(size_bytes: int) -> str:
    if size_bytes == 0:
        return "0B"
    size_name = ("B", "KB", "MB", "GB", "TB", "PB", "EB", "ZB", "YB")
    i = int(math.floor(math.log(size_bytes, 1024)))
    p = math.pow(1024, i)
    s = round(size_bytes / p, 2)
    return f"{s} {size_name[i]}"


@click.command()
@click.option(
    "--count",
    "--limit",
    "-n",
    type=int,
    default=100,
    help="How many datums to show",
)
def list(count: int) ->None:
    """
    Show a list of data in the project.
    """
    project = get_project()
    if not project:
        info('No project detected. Try running this command inside a project directory.')
        return

    data = request('get', f'/api/v0/data/', params={
        'project': project.id,
        'limit': count,
    }).json()['results']

    if settings.output_format == 'json':
        print_json(data)
        return

    rows = []
    for datum in data:
        rows.append([
            datum['name'],
            datum['uri'],
            convert_size(datum.get('size', 0)),
            datum.get('datum_count', 'N/A'),
            datum['created_by']['name'] if datum.get('created_by') else 'N/A',
            datum['created_at'],
        ])

    print_table(
        rows,
        headers=['Name', 'URI', 'Size', 'Items', 'Created By', 'Created At'],
        alignment={'Size': 'right'},
    )
