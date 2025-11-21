import re
from typing import Any, Callable, Iterable, Optional, Pattern, Union

StringOrPattern = Union[str, Pattern]


def _match_string(s: Optional[str], pattern: StringOrPattern) -> bool:
    if s is None:
        return False
    if isinstance(pattern, re.Pattern):
        return bool(pattern.match(s))
    return s == pattern


def match_error(response_data: dict, *, code: Optional[StringOrPattern]=
    None, message: Optional[StringOrPattern]=None, matcher: Optional[
    Callable]=None) ->Optional[dict]:
    """TODO: Implement this function"""
    if matcher is not None and matcher(response_data):
        return response_data
    
    response_code = response_data.get('code')
    response_message = response_data.get('message')
    
    code_matches = code is None or _match_string(response_code, code)
    message_matches = message is None or _match_string(response_message, message)
    
    if code_matches and message_matches:
        return response_data
    
    return None


def find_error(
    response_data: Any,
    *,
    code: Optional[StringOrPattern] = None,
    message: Optional[StringOrPattern] = None,
    matcher: Optional[Callable] = None,
) -> Optional[Any]:
    if response_data is None:
        # Error not found in response
        return False

    iterable: Optional[Iterable[Any]] = None
    if isinstance(response_data, str):
        return match_error(
            {"message": response_data, "code": None},
            code=code,
            message=message,
            matcher=matcher,
        )

    if isinstance(response_data, dict):
        if "code" in response_data and "message" in response_data:  # Smells like the actual error object
            return match_error(response_data, code=code, message=message, matcher=matcher)
        iterable = response_data.values()
    elif isinstance(response_data, list):
        iterable = response_data

    if iterable is not None:
        for value in iterable:
            rv = find_error(value, code=code, message=message, matcher=matcher)
            if rv:
                return rv
    else:
        raise TypeError(f"Can not find_error in {response_data!r}")
    return None
