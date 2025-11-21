from typing import Optional

from click import NoSuchOption, OptionParser
from click.parser import ParsingState

from .levenshtein import levenshtein


class FriendlyOptionParser(OptionParser):
    """
    A friendlier version of OptionParser that uses Levenshtein distances to figure out
    if the user has just misspelled an option name.
    """

    def _match_long_opt(self, opt: str, explicit_value: Optional[str], state: ParsingState) -> None:
        pass
