import click

from valohai_cli.api import request
from valohai_cli.ctx import get_project
from valohai_cli.utils import open_browser


@click.command()
def open() ->None:
    """
    Open the project's view in a web browser.
    """
    project = get_project()
    if not project:
        click.echo('No project found', err=True)
        return
    url = project.get('url')  # Assuming the project dict has a 'url' field
    if not url:
        click.echo('No URL available for project', err=True)
        return
    open_browser(url)
