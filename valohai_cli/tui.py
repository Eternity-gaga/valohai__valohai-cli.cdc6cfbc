import math
import shutil
import time
from typing import Any, Callable, Dict, List, Optional

import click

from valohai_cli.utils import force_text


class LayoutElement:
    style: Dict[str, Any] = {}
    layout: "Layout"

    def draw(self) -> None:
        raise NotImplementedError(f"{self.__class__} must implement draw()")


class Divider(LayoutElement):
    """
    Full-width divider.
    """

    def __init__(self, ch: str = "#", style: Optional[Dict[str, Any]] = None) -> None:
        """
        :param ch: The character (or characters) to fill the line with
        :param style: Click style dictionary
        """
        self.ch = force_text(ch)
        self.style = style or {}

    def draw(self) -> None:
        chs = (self.ch * int(math.ceil(self.layout.width / len(self.ch))))[: self.layout.width]
        click.echo(click.style(chs, **self.style))


class Flex(LayoutElement):
    """
    A columnar layout element.
    """
    aligners: Dict[str, Callable[[str, int], str]] = {'left': lambda
        content, width: content.ljust(width), 'right': lambda content,
        width: content.rjust(width), 'center': lambda content, width:
        content.center(width)}

    def __init__(self, style: Optional[Dict[str, Any]]=None) ->None:
        self.style = style or {}
        self.columns: List[Dict[str, Any]] = []

    def add(self, content: str='', *, flex: int=1, style: Optional[dict]=
        None, align: str='left') ->'Flex':
        """
        Add a content column to the flex.

        :param content: String content
        :param flex: Flex value; if 0, the column will always take as much space as its content needs.
        :param style: Click style dictionary
        :param align: Alignment for the content (left/right/center).
        :return: The Flex, for chaining
        """
        self.columns.append({
            'content': force_text(content),
            'flex': flex,
            'style': style or {},
            'align': align,
        })
        return self

    def draw(self) ->None:
        if not self.columns:
            return

        # Calculate fixed width (flex=0) columns first
        fixed_width = 0
        flex_total = 0
        for col in self.columns:
            if col['flex'] == 0:
                fixed_width += len(col['content'])
            else:
                flex_total += col['flex']

        if flex_total == 0:
            # All columns are fixed width
            total_width = fixed_width
            if total_width > self.layout.width:
                # Truncate fixed-width columns if they exceed terminal width
                for col in self.columns:
                    col['content'] = col['content'][:self.layout.width]
                    self.layout.width = 0
            else:
                self.layout.width -= total_width
        else:
            # Calculate remaining width for flexible columns
            remaining_width = max(0, self.layout.width - fixed_width)
            if remaining_width == 0:
                return  # No space left for flexible columns

            # Distribute remaining width proportionally to flex values
            for col in self.columns:
                if col['flex'] > 0:
                    col_width = int(remaining_width * (col['flex'] / flex_total))
                    col['content'] = col['content'][:col_width]

        # Draw the columns
        parts = []
        for col in self.columns:
            aligner = self.aligners.get(col['align'], self.aligners['left'])
            aligned = aligner(col['content'], len(col['content']))
            styled = click.style(aligned, **{**self.style, **col['style']})
            parts.append(styled)
        click.echo(''.join(parts))


class Layout:
    """
    Row-oriented layout.
    """

    def __init__(self) -> None:
        self.rows: List[LayoutElement] = []
        self.width, self.height = shutil.get_terminal_size()

    def add(self, element: LayoutElement) -> "Layout":
        """
        Add a LayoutElement to the Layout.

        :param element: The layout element to add
        :return: The Layout, for chaining
        """
        assert isinstance(element, LayoutElement)
        element.layout = self
        self.rows.append(element)
        return self

    def draw(self) -> None:
        """
        Draw the Layout onto screen.
        """
        self.width, self.height = shutil.get_terminal_size()
        for element in self.rows:
            element.draw()


def get_spinner_character() -> str:
    return "|/-\\"[int(time.time() * 3) % 4]
