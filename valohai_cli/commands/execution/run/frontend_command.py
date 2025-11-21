import contextlib
from typing import Any, List, Optional

import click

from valohai_cli.ctx import get_project
from valohai_cli.messages import info
from valohai_cli.utils import parse_environment_variable_strings
from valohai_cli.utils.commits import create_or_resolve_commit

from .dynamic_run_command import RunCommand
from .utils import match_step

run_epilog = (
    "More detailed help (e.g. how to define parameters and inputs) is available when you have "
    "defined which step to run. For instance, if you have a step called Extract, "
    'try running "vh exec run Extract --help".'
)


EMPTY_DICT_PLACEHOLDER = object()


@click.command(
    context_settings={"ignore_unknown_options": True},
    add_help_option=False,
    epilog=run_epilog,
)
@click.argument("step_name", required=False, metavar="STEP-NAME")
@click.option(
    "--commit",
    "-c",
    default=None,
    metavar="SHA",
    help="The commit to use. Defaults to the current HEAD.",
)
@click.option(
    "--environment",
    "-e",
    default=None,
    help='The environment UUID or slug to use (see "vh env")',
)
@click.option(
    "--image",
    "-i",
    default=None,
    help="Override the Docker image specified in the step.",
)
@click.option(
    "--title",
    "-t",
    default=None,
    help="Title of the execution.",
)
@click.option(
    "--watch",
    "-w",
    is_flag=True,
    help='Start "exec watch"ing the execution after it starts.',
)
@click.option(
    "--open-browser",
    is_flag=True,
    help="Open default web browser to execution page after it starts.",
)
@click.option(
    "--var",
    "-v",
    "environment_variables",
    multiple=True,
    help="Add environment variable (NAME=VALUE). May be repeated.",
)
@click.option(
    "--tag",
    "tags",
    multiple=True,
    help="Tag the execution. May be repeated.",
)
@click.option(
    "--sync",
    "-s",
    "download_directory",
    type=click.Path(file_okay=False),
    help="Download execution outputs to DIRECTORY.",
    default=None,
)
@click.option(
    "--adhoc",
    "-a",
    is_flag=True,
    help="Upload the current state of the working directory, then run it as an ad-hoc execution.",
)
@click.option(
    "--git-packaging/--no-git-packaging",
    "-g/-G",
    default=True,
    is_flag=True,
    help="When creating ad-hoc tasks, whether to allow using Git for packaging directory contents.",
)
@click.option(
    "--validate-adhoc/--no-validate-adhoc",
    help="Enable or disable validation of adhoc packaged code, on by default",
    default=True,
)
@click.option(
    "--yaml",
    default=None,
    help="The path to the configuration YAML (valohai.yaml) file to use.",
)
@click.option("--debug-port", type=int)
@click.option("--debug-key-file", type=click.Path(file_okay=True, readable=True, writable=False))
@click.option(
    "--ssh",
    is_flag=True,
    help="Start ssh remote connection for debugging the execution after it starts.",
)
@click.option(
    "--autorestart/--no-autorestart",
    help="Enable Automatic Restart on Spot Instance Interruption",
)
@click.option(
    "--priority",
    type=int,
    default=None,
    help="Priority for the job; higher values mean higher priority.",
)
@click.option(
    "--k8s-cpu-min",
    help="Kubernetes only. CPU resouce request",
    type=float,
)
@click.option(
    "--k8s-memory-min",
    help="Kubernetes only. Memory resource request. Unit is binary megabytes (Mi)",
    type=int,
)
@click.option(
    "--k8s-cpu-max",
    help="Kubernetes only. CPU resouce request",
    type=float,
)
@click.option(
    "--k8s-memory-max",
    help="Kubernetes only. Memory resource request. Unit is binary megabytes (Mi)",
    type=int,
)
@click.option(
    "--k8s-device",
    "k8s_devices",
    multiple=True,
    help="Kubernetes only. Custom device claim. Format: NAME=VALUE. May be repeated for multiple limits.",
)
@click.option(
    "--k8s-device-none",
    is_flag=True,
    help="Kubernetes only. Request no device claims, not even if there is a default",
)
@click.option(
    "--k8s-preset",
    default=None,
    help="Kubernetes only. Custom runtime config preset UUID",
)
@click.argument(
    "args",
    nargs=-1,
    type=click.UNPROCESSED,
    metavar="STEP-OPTIONS...",
)
@click.pass_context
def run(ctx: click.Context, *, adhoc: bool, git_packaging: bool=True, args:
    List[str], commit: Optional[str], yaml: Optional[str],
    download_directory: Optional[str], environment: Optional[str],
    environment_variables: List[str], image: Optional[str], step_name:
    Optional[str], tags: List[str], title: Optional[str], validate_adhoc:
    bool, watch: bool, open_browser: bool, debug_port: int, debug_key_file:
    Optional[str], autorestart: bool, priority: Optional[int], k8s_cpu_min:
    Optional[float], k8s_memory_min: Optional[int], k8s_cpu_max: Optional[
    float], k8s_memory_max: Optional[int], k8s_devices: List[str],
    k8s_device_none: bool, k8s_preset: Optional[str], ssh: bool=False) ->Any:
    """
    Start an execution of a step.
    """
    project = get_project(require=True)
    env_vars = parse_environment_variable_strings(environment_variables)
    
    k8s_dict = {}
    if any([k8s_cpu_min, k8s_memory_min, k8s_cpu_max, k8s_memory_max, k8s_devices, k8s_preset]):
        k8s_dict = {
            'cpu_min': k8s_cpu_min,
            'memory_min': k8s_memory_min,
            'cpu_max': k8s_cpu_max,
            'memory_max': k8s_memory_max,
            'devices': dict(device.split('=', 1) for device in k8s_devices) if k8s_devices else EMPTY_DICT_PLACEHOLDER,
            'preset': k8s_preset,
            'device_none': k8s_device_none or None,
        }
        k8s_dict = recursive_compact_kubernetes_dict(k8s_dict)
    
    commit_obj = create_or_resolve_commit(
        project=project,
        commit_identifier=commit,
        adhoc=adhoc,
        yaml_path=yaml,
        git_packaging=git_packaging,
        validate=validate_adhoc,
    )
    
    if not step_name:
        print_step_list(ctx, commit)
        ctx.fail('Please specify which step to run')
    
    step = match_step(project, step_name, commit_obj)
    
    command = RunCommand(
        project=project,
        step=step,
        commit=commit_obj,
        environment=environment,
        image=image,
        title=title,
        tags=tags,
        env_vars=env_vars,
        download_directory=download_directory,
        watch=watch,
        open_browser=open_browser,
        debug_port=debug_port,
        debug_key_file=debug_key_file,
        ssh=ssh,
        autorestart=autorestart,
        priority=priority,
        kubernetes=k8s_dict or None,
        extra_args=args,
    )
    
    info(f'Starting execution of step {step.name}')
    return command.execute()


def print_step_list(ctx: click.Context, commit: Optional[str]) -> None:
    with contextlib.suppress(Exception):  # If we fail to extract the step list, it's not that big of a deal.
        config = get_project(require=True).get_config(commit_identifier=commit)
        if config.steps:
            click.secho("\nThese steps are available in the selected commit:\n", color=ctx.color, bold=True)
            for step in sorted(config.steps):
                click.echo(f"   * {step}", color=ctx.color)


def recursive_compact_kubernetes_dict(dct: dict) -> dict:
    ret = {}
    for key, value in dct.items():
        if isinstance(value, dict):
            value = recursive_compact_kubernetes_dict(value)
        if key and value not in [None, {}]:
            if value is EMPTY_DICT_PLACEHOLDER:
                value = {}
            ret[key] = value
    return ret
