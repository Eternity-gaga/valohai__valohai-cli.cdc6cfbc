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


def yaml_wizard(directory: str) ->None:
    """TODO: Implement this function"""
    image = choose_image()
    command = choose_command(directory)
    yaml_content = YAML_SKELLINGTON.format(
        command=command,
        image=image,
    )
    yaml_path = os.path.join(directory, 'valohai.yaml')
    with codecs.open(yaml_path, 'w', encoding='utf-8') as out_f:
        out_f.write(yaml_content)
    success(f"Created {click.style(yaml_path, bold=True)}")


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


def choose_command(directory: str) -> str:
    scripts = sorted(find_scripts(directory))
    while True:
        if scripts:
            click.echo(
                "We found these script files in this directory.\n"
                "If any of them is the script file you'd like to use for Valohai, type its number.\n"
                "Otherwise, you can just type the command to run.",
            )
            command = prompt_from_list(
                [{"name": f"{interpreter} {script}"} for (interpreter, script) in scripts],
                "Choose a number or enter a command.",
                nonlist_validator=lambda s: s.strip(),
            )
            if isinstance(command, dict):
                command = command["name"]
        else:  # pragma: no cover
            command = click.prompt(
                "We couldn't find script files in this directory.\n"
                "Please enter the command you'd like to run in the Valohai platform.\n",
            )
        if not command:  # pragma: no cover
            error("Please try again.")
            continue
        if click.confirm(f"Is {click.style(command, bold=True)} correct?"):
            break
    success(f"Got it! Using {command} as the command.")
    return str(command)
