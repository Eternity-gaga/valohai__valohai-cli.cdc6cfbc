import datetime
import time
from typing import Dict, List, Optional

import click
from click import get_current_context
from requests import RequestException

from valohai_cli.consts import stream_styles
from valohai_cli.ctx import get_project
from valohai_cli.exceptions import APIError
from valohai_cli.log_manager import LogManager
from valohai_cli.tui import Divider, Flex, Layout
from valohai_cli.utils import clean_log_line
from valohai_cli.utils.cli_utils import counter_argument


class WatchTUI:
    status_styles: Dict[str, dict] = {'started': {'fg': 'blue', 'bold': 
        True}, 'crashed': {'fg': 'white', 'bg': 'red'}, 'stopped': {'fg':
        'red'}, 'complete': {'fg': 'green', 'bold': True}}

    def __init__(self, execution: dict) -> None:
        """Initialize the TUI with execution data."""
        self.execution = execution
        self.log_manager = LogManager()
        self.log_manager.start_tailing(execution['logs']['tail_url'])

    def refresh(self) -> None:
        """Refresh execution data and logs."""
        try:
            self.execution = get_project().get_execution(self.execution['id'])
            self.log_manager.refresh()
        except (APIError, RequestException):
            pass
        self.draw()

    def draw(self) -> None:
        """Draw the TUI layout."""
        layout = Layout()
        layout.add(self.get_header_flex(self.execution))
        layout.add(Divider())
        layout.add(self.get_stat_flex(self.execution))
        layout.add(Divider())
        layout.add(self.log_manager.get_flex())
        layout.render()

    def get_stat_flex(self, execution: dict) -> Flex:
        """Create a Flex component for execution statistics."""
        flex = Flex()
        status = execution.get('status', 'unknown')
        style = self.status_styles.get(status, {})
        flex.add(f"Status: ", {'bold': True})
        flex.add(f"{status}", style)
        flex.add(f" | Duration: {execution.get('duration', '')}")
        flex.add(f" | Created: {execution.get('created', '')}")
        return flex

    def get_header_flex(self, execution: dict) -> Flex:
        """Create a Flex component for the header."""
        flex = Flex()
        flex.add(f"Execution #{execution.get('counter', '')}", {'bold': True})
        flex.add(f" | {execution.get('step', '')}")
        if execution.get('commit'):
            flex.add(f" | {execution['commit']['identifier'][:8]}")
        return flex


@click.command()
@counter_argument
def watch(counter: str) -> None:
    """
    Watch execution progress in a console UI.
    """
    execution = get_project(require=True).get_execution_from_counter(counter=counter)
    tui = WatchTUI(execution)
    try:
        while True:
            tui.refresh()
            time.sleep(1)
    except KeyboardInterrupt:
        get_current_context().exit()
