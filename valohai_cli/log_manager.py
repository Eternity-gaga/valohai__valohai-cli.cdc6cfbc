import hashlib
from typing import Optional, Set

from valohai_cli.api import request
from valohai_cli.utils import force_bytes


class LogManager:
    def __init__(self, execution: dict) -> None:
        self.execution: dict = execution
        self.execution_url: str = execution["url"]
        self.events_url: str = f"{self.execution_url}events/"
        self.seen_events: Set[str] = set()

    def update_execution(self) -> dict:
        self.execution = request("get", self.execution_url).json()
        return self.execution

    def fetch_events(self, limit: Optional[int]=None) ->dict:
        """TODO: Implement this function"""
        params = {}
        if limit is not None:
            params['limit'] = limit
        response = request("get", self.events_url, params=params)
        return response.json()
