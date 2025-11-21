import time

import click

from valohai_cli.consts import complete_execution_statuses, stream_styles
from valohai_cli.ctx import get_project
from valohai_cli.log_manager import LogManager
from valohai_cli.messages import warn
from valohai_cli.utils import clean_log_line
from valohai_cli.utils.cli_utils import counter_argument


@click.command()
@counter_argument
@click.option("--status/--no-status", default=True, help="Show status messages")
@click.option("--stderr/--no-stderr", default=True, help="Show stderr messages")
@click.option("--stdout/--no-stdout", default=True, help="Show stdout messages")
@click.option("--stream/--no-stream", default=False, help="Watch and wait for new messages?")
@click.option("--all/--no-all", default=False, help="Get all messages? This may take a while.")
def logs(counter: str, status: bool, stderr: bool, stdout: bool, stream: bool, all: bool) -> None:
    """
    Show or stream execution event log.
    """
    project = get_project(require=True)
    assert project
    execution = project.get_execution_from_counter(counter=counter)
    accepted_streams = {
        v
        for v in [
            "status" if status else None,
            "stderr" if stderr else None,
            "stdout" if stdout else None,
        ]
        if v
    }
    lm = LogManager(execution)
    limit = 0 if all else None
