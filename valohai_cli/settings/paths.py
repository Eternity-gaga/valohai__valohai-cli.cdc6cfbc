import os
import sys


def get_settings_root_path() -> str:  # pragma: no cover
    if sys.platform == "win32":
        return os.path.normpath(os.environ["LOCALAPPDATA"])
    elif sys.platform == "darwin":
        return os.path.expanduser("~/Library/Application Support/")
    else:
        return os.getenv("XDG_CONFIG_HOME", os.path.expanduser("~/.config"))


def get_settings_file_name(name: str) ->str:
    """
    Get the path to a settings file in the user's configuration directory.
    name can be empty string to get the directory itself.
    """
    root_path = get_settings_root_path()
    if not name:
        return root_path
    return os.path.normpath(os.path.join(root_path, name))
