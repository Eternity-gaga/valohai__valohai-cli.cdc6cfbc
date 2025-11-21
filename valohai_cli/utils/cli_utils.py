from typing import (
    Any,
    Callable,
    Iterable,
    List,
    Optional,
    Sequence,
    Tuple,
    TypeVar,
    Union,
)

import click

from valohai_cli.help_texts import EXECUTION_COUNTER_HELP

FuncT = TypeVar("FuncT", bound=Callable[..., Any])


def _default_name_formatter(option: Any) -> str:
    if isinstance(option, dict) and "name" in option:
        return str(option["name"])
    return str(option)


def prompt_from_list(options: Sequence[dict], prompt: str,
    nonlist_validator: Optional[Callable[[str], Optional[Any]]]=None,
    name_formatter: Callable[[dict], str]=_default_name_formatter) ->Union[
    Any, dict]:
    """Prompt user to select from a list of options or enter a custom value.
    
    Args:
        options: Sequence of option dictionaries
        prompt: The prompt text to display
        nonlist_validator: Optional validator for custom input
        name_formatter: Function to format option names
    
    Returns:
        Either the selected option dict or validated custom input
    """
    if not options:
        raise ValueError("No options provided")
    
    # Display the prompt and options
    click.echo(prompt)
    for i, option in enumerate(options, 1):
        click.echo(f"{i}. {name_formatter(option)}")
    
    while True:
        # Get user input
        value = click.prompt("Enter your choice (number or value)", type=str)
        
        # Try to parse as a number first
        try:
            num = int(value)
            if 1 <= num <= len(options):
                return options[num - 1]
            click.echo(f"Please enter a number between 1 and {len(options)}")
        except ValueError:
            # Not a number - check if we have a validator
            if nonlist_validator:
                validated = nonlist_validator(value)
                if validated is not None:
                    return validated
                click.echo("Invalid input, please try again")
            else:
                click.echo("Please enter a valid number from the list")


class HelpfulArgument(click.Argument):
    def __init__(self, param_decls: List[str], help: Optional[str] = None, **kwargs: Any) -> None:
        self.help = help
        super().__init__(param_decls, **kwargs)

    def get_help_record(self, ctx: click.Context) -> Optional[Tuple[str, str]]:  # noqa: ARG002
        if self.name and self.help:
            return (self.name, self.help)
        return None


def counter_argument(fn: FuncT) -> FuncT:
    # Extra gymnastics needed because `click.arguments` mutates the kwargs here
    arg = click.argument("counter", help=EXECUTION_COUNTER_HELP, cls=HelpfulArgument)
    return arg(fn)


def join_with_style(items: Iterable[Any], separator: str = ", ", **style_kwargs: Any) -> str:
    return separator.join(click.style(str(item), **style_kwargs) for item in items)
