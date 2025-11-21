from typing import List, Union

import click

Formattable = Union[dict, list, str]


class ErrorFormatter:
    indent = '  '
    generic_dict_keys = ['non_field_errors', 'detail', 'error']

    def __init__(self) -> None:
        """Initialize the error formatter with an empty buffer"""
        self.buffer: List[str] = []

    def write(self, prefix: str, line: str) -> None:
        """Write a formatted line to the buffer with optional prefix"""
        if prefix:
            self.buffer.append(f"{prefix}: {line}")
        else:
            self.buffer.append(line)

    def format(self, data: Formattable, indent: int = 0, prefix: str = '') -> None:
        """Format the input data based on its type"""
        current_indent = self.indent * indent
        if isinstance(data, dict):
            self._format_dict(data, prefix)
        elif isinstance(data, list):
            for item in data:
                self.format(item, indent, prefix)
        else:
            self.write(current_indent + prefix, str(data))

    def _format_dict(self, data: dict, prefix: str = '') -> None:
        """Format dictionary data, handling special error keys"""
        for key, value in data.items():
            if key in self.generic_dict_keys:
                self.format(value, 0, prefix)
            else:
                new_prefix = f"{prefix}.{key}" if prefix else key
                self.format(value, 0, new_prefix)


def format_error_data(data: Formattable) -> str:
    ef = ErrorFormatter()
    ef.format(data)
    return "\n".join(ef.buffer)
