import sys
from typing import Optional

import click
import requests

import valohai_cli
from valohai_cli.messages import warn


@click.command()
def update_check() ->None:
    """
    Check if there's a newer version of Valohai-CLI available.
    """
    try:
        pypi_info = get_pypi_info()
        latest_version = pypi_info['info']['version']
        current_version = valohai_cli.__version__
        
        status = determine_upgrade_status(current_version, latest_version)
        
        if status == "upgrade":
            warn(f"A newer version of Valohai-CLI is available ({latest_version}). You have {current_version}.")
            warn(f"Upgrade with: pip install --upgrade valohai-cli")
        elif status == "current":
            click.echo(f"You have the latest version of Valohai-CLI ({current_version}).")
        elif status == "delorean":
            click.echo(f"You have a development version of Valohai-CLI ({current_version}). Latest stable is {latest_version}.")
        else:
            warn("Could not determine version status.")
            
    except requests.exceptions.RequestException as e:
        warn(f"Failed to check for updates: {e}")
    except Exception as e:
        warn(f"An unexpected error occurred while checking for updates: {e}")


def determine_upgrade_status(current_version: str, latest_version: str) -> Optional[str]:
    try:
        from distutils.version import LooseVersion

        parsed_current_version = LooseVersion(current_version)
        parsed_latest_version = LooseVersion(latest_version)
        if parsed_latest_version > parsed_current_version:
            return "upgrade"
        elif parsed_latest_version < parsed_current_version:
            return "delorean"
        elif parsed_latest_version == parsed_current_version:
            return "current"
    except Exception as exc:
        warn(f"Unable to determine whether the version is older or newer ({exc})")
    return None


def get_pypi_info() -> dict:
    resp = requests.get("https://pypi.org/pypi/valohai-cli/json")
    resp.raise_for_status()
    return dict(resp.json())
