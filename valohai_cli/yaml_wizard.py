import codecs
import os
from typing import List

import click
import requests
import yaml

from valohai_cli.messages import error, success, warn
from valohai_cli.utils import find_scripts
from valohai_cli.utils.cli_utils import prompt_from_list

YAML_SKELLINGTON = """---

- step:
    name: Execute {command}
    image: {image}
    command: {command}
    #inputs:
    #  - name: example-input
    #    default: https://example.com/
    #parameters:
    # - name: example
    #   description: Example parameter
    #   type: integer
    #   default: 300
"""


def get_image_suggestions() -> List[dict]:
    try:
        resp = requests.get("https://raw.githubusercontent.com/valohai/images/master/images.v2.yaml")
        resp.raise_for_status()
        images = [
            {
                "name": image,
                "description": info["description"],
            }
            for image, info in yaml.safe_load(resp.content).items()
            if info.get("isRecommended")
        ]
        images.sort(key=lambda i: str(i.get("name")).lower())
        return images
    except Exception as exc:
        warn(f"Could not load online image suggestions: {exc}")
        return []


def yaml_wizard(directory: str) -> None:
    while True:
        command = choose_command(directory)
        image = choose_image()
        yaml = YAML_SKELLINGTON.format(
            image=image,
            command=command,
        )
        click.secho("Here's a preview of the Valohai.yaml file I'm going to create.", fg="cyan")
        print(yaml)
        yaml_path = os.path.join(directory, "valohai.yaml")
        if not click.confirm(f"Write this to {click.style(yaml_path, bold=True)}?"):  # pragma: no cover
            click.echo("Okay, let's try again...")
            continue
        with codecs.open(yaml_path, "w", "UTF-8") as out_fp:
            out_fp.write(yaml)
            success(f"All done! Wrote {yaml_path}.")
            break


def choose_image() -> str:
    image_suggestions = get_image_suggestions()
    click.echo(
        "Now let's pick a Docker image to use with your code.\n"
        + (
            "Here are some recommended choices, but feel free to type in one of "
            "your own from the ones available at https://hub.docker.com/"
            if image_suggestions
            else ""
        ),
    )
    while True:
        image = prompt_from_list(
            image_suggestions,
            (
                "Choose a number or enter a Docker image name."
                if image_suggestions
                else "Enter a Docker image name."
            ),
            nonlist_validator=lambda s: s.strip(),
        )
        image_name = str(image["name"]) if isinstance(image, dict) else str(image)
        if click.confirm(f"Is {click.style(image_name, bold=True)} correct?"):
            break
    success(f"Great! Using {image_name}.")
    return image_name


def choose_command(directory: str) ->str:
    """Prompt the user to select a command from available scripts in the directory."""
    scripts = find_scripts(directory)
    if not scripts:
        error("No executable scripts found in this directory.")
        raise click.Abort()
    
    click.echo("First, let's pick which command to execute.")
    while True:
        command = prompt_from_list(
            scripts,
            "Choose a number or enter a command to execute.",
            nonlist_validator=lambda s: s.strip(),
        )
        command_str = str(command)
        if click.confirm(f"Is {click.style(command_str, bold=True)} correct?"):
            break
    success(f"Great! Using command: {command_str}")
    return command_str
