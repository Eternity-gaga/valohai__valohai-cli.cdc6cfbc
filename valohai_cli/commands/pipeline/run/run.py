import contextlib
from typing import Any, Dict, List, Optional, Union

import click
from click import Context
from valohai_yaml.objs import Config, Pipeline
from valohai_yaml.pipelines.conversion import PipelineConverter

from valohai_cli.api import request
from valohai_cli.commands.pipeline.run.utils import match_pipeline
from valohai_cli.ctx import get_project
from valohai_cli.messages import success
from valohai_cli.utils.commits import create_or_resolve_commit


@click.command(
    context_settings={"ignore_unknown_options": True},
    add_help_option=False,
)
@click.argument(
    "name",
    required=False,
    metavar="PIPELINE-NAME",
)
@click.option(
    "--commit",
    "-c",
    default=None,
    metavar="SHA",
    help="The commit to use. Defaults to the current HEAD.",
)
@click.option(
    "--title",
    "-c",
    default=None,
    help="The optional title of the pipeline run.",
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
    help="When creating ad-hoc pipelines, whether to allow using Git for packaging directory contents.",
)
@click.option(
    "--yaml",
    default=None,
    help="The path to the configuration YAML file (valohai.yaml) file to use.",
)
@click.option(
    "--tag",
    "tags",
    multiple=True,
    help="Tag the pipeline. May be repeated.",
)
@click.argument(
    "args",
    nargs=-1,
    type=click.UNPROCESSED,
    metavar="PIPELINE-OPTIONS...",
)
@click.pass_context
def run(
    ctx: Context,
    *,
    name: Optional[str],
    commit: Optional[str],
    title: Optional[str],
    adhoc: bool,
    git_packaging: bool = True,
    yaml: Optional[str],
    tags: List[str],
    args: List[str],
) -> None:
    """
    Start a pipeline run.
    """
    # Having to explicitly compare to `--help` is slightly weird, but it's because of the nested command thing.
    if name == "--help" or not name:
        click.echo(ctx.get_help(), color=ctx.color)
        print_pipeline_list(ctx, commit)
        ctx.exit()
        return

    project = get_project(require=True)
    assert project

    if yaml and not adhoc:
        raise click.UsageError("--yaml is only valid with --adhoc")

    commit = create_or_resolve_commit(
        project,
        commit=commit,
        adhoc=adhoc,
        yaml_path=yaml,
        allow_git_packaging=git_packaging,
    )
    config = project.get_config(commit_identifier=commit if project.is_remote else None, yaml_path=yaml)

    matched_pipeline = match_pipeline(config, name)
    pipeline = config.pipelines[matched_pipeline]

    start_pipeline(config, pipeline, project.id, commit, tags, args, title)


def process_args(args: List[str]) ->Dict[str, Union[str, list]]:
    """Convert command line arguments into a dictionary of parameters.
    
    Args:
        args: List of command line arguments (e.g., ['--param1', 'value1', '--param2=value2'])
    
    Returns:
        Dictionary where keys are parameter names and values are either strings or lists of strings.
    """
    result = {}
    i = 0
    while i < len(args):
        arg = args[i]
        if arg.startswith('--'):
            if '=' in arg:
                # Handle --param=value format
                key, value = arg[2:].split('=', 1)
                if key in result:
                    if isinstance(result[key], list):
                        result[key].append(value)
                    else:
                        result[key] = [result[key], value]
                else:
                    result[key] = value
                i += 1
            else:
                # Handle --param value format
                key = arg[2:]
                if i + 1 < len(args) and not args[i+1].startswith('--'):
                    value = args[i+1]
                    if key in result:
                        if isinstance(result[key], list):
                            result[key].append(value)
                        else:
                            result[key] = [result[key], value]
                    else:
                        result[key] = value
                    i += 2
                else:
                    # Parameter with no value (treat as flag)
                    result[key] = ''
                    i += 1
        else:
            i += 1
    return result


def print_pipeline_list(ctx: Context, commit: Optional[str]) -> None:
    with contextlib.suppress(
        Exception,
    ):  # If we fail to extract the pipeline list, it's not that big of a deal.
        project = get_project(require=True)
        assert project
        config = project.get_config(commit_identifier=commit)
        if config.pipelines:
            click.secho(
                "\nThese pipelines are available in the selected commit:\n",
                color=ctx.color,
                bold=True,
            )
            for pipeline_name in sorted(config.pipelines):
                click.echo(f"   * {pipeline_name}", color=ctx.color)


def start_pipeline(
    config: Config,
    pipeline: Pipeline,
    project_id: str,
    commit: str,
    tags: List[str],
    args: List[str],
    title: Optional[str] = None,
) -> None:
    args_dict: Dict[str, Union[str, list]]
    args_dict = process_args(args) if args else {}

    converter = PipelineConverter(config=config, commit_identifier=commit, parameter_arguments=args_dict)
    converted_pipeline = converter.convert_pipeline(pipeline)

    unused_args = [k for k in args_dict if k not in converted_pipeline["parameters"]]
    if unused_args:
        if not converted_pipeline["parameters"]:
            raise click.UsageError(
                f"Pipeline does not have any parameters, but parameters were given: {unused_args}",
            )
        raise click.UsageError(f"Unknown pipeline parameters: {unused_args}")

    payload: Dict[str, Any] = {
        "project": project_id,
        "title": title or pipeline.name,
        "tags": tags,
        **converted_pipeline,
    }
    resp = request(
        method="post",
        url="/api/v0/pipelines/",
        json=payload,
    ).json()

    success(f"Pipeline ={resp.get('counter')} queued. See {resp.get('urls').get('display')}")
