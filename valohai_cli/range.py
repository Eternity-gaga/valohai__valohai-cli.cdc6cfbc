from typing import Iterable, Set, Union


class IntegerRange:
    def __init__(self, includes: Set[Iterable[int]], excludes: Set[Iterable[int]]) -> None:
        self.includes = set(includes)
        self.excludes = set(excludes)

    @classmethod
    def parse(cls, atoms: Iterable[Union[str, int]]) -> "IntegerRange":
        includes: Set[Iterable[int]] = set()
        excludes: Set[Iterable[int]] = set()
        return cls(includes=includes, excludes=excludes)

    def as_set(self) -> Set[int]:
        values = set()
        for inc in self.includes:
            values |= set(inc)
        for exc in self.excludes:
            values -= set(exc)
        return values
