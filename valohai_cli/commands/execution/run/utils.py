from valohai_yaml.objs.config import Config

from valohai_cli.utils.matching import match_from_list_with_error


def match_step(config: Config, step: str) ->str:
    """TODO: Implement this function"""
    step_names = list(config.steps.keys())
    return match_from_list_with_error(step_names, step, "step")
