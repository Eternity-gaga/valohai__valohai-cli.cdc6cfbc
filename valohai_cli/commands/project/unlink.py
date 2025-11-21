import click

from valohai_cli.consts import yes_option
from valohai_cli.ctx import get_project
from valohai_cli.messages import success, warn
from valohai_cli.settings import settings
from valohai_cli.utils import get_project_directory


@click.command()
@yes_option
def unlink(yes: bool) ->None:
    """
    Unlink a linked Valohai project.
    """
    project = get_project()
    if not project:
        warn('No project is currently linked.')
        return

    project_dir = get_project_directory()
    if not yes:
        click.confirm(
            f'Unlink project {project.name} from {project_dir}?',
            abort=True,
        )

    settings.unlink_project(project_dir)
    settings.save()
    success(f'Unlinked project {project.name} from {project_dir}')
