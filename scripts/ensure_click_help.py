import argparse
import ast
import sys
from typing import Any, List, Union


def stringify_name(name: Union[None, ast.AST, ast.Name, str]) -> str:
    if isinstance(name, ast.Attribute):
        return f"{stringify_name(name.value)}.{stringify_name(name.attr)}"
    if isinstance(name, ast.Name):
        return name.id
    if isinstance(name, str):
        return name
    raise NotImplementedError(f"unstringifiable name/node {name} ({type(name)})")


class EnsureClickHelpWalker(ast.NodeVisitor):
    def __init__(self, add_message: Any) -> None:
        self.add_message = add_message

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        for deco in node.decorator_list:
            self.process_decorator(deco)

    def process_decorator(self, deco: ast.AST) ->None:
        """TODO: Implement this function"""
        if isinstance(deco, ast.Call):
            # Check if this is a click.command() decorator
            func = deco.func
            if stringify_name(func) in ('click.command', 'command'):
                # Check if there's a help parameter
                has_help = False
                for kw in deco.keywords:
                    if kw.arg == 'help':
                        has_help = True
                        break
                if not has_help:
                    self.add_message(deco, "Click command missing help parameter")
        elif isinstance(deco, ast.Name) and deco.id == 'command':
            # Handle bare @command case
            self.add_message(deco, "Click command missing help parameter")


def process_file(filename: str) -> List[str]:
    with open(filename) as infp:
        tree = ast.parse(infp.read(), filename=filename)

    messages = []

    def add_message(node: ast.AST, message: str) -> None:
        messages.append(f"{filename}:{node.lineno}: {message}")  # type: ignore[attr-defined]

    EnsureClickHelpWalker(add_message=add_message).visit(tree)
    return messages


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("files", metavar="FILE", nargs="*")
    args = ap.parse_args()
    n_messages = 0
    for file in args.files:
        for message in process_file(file):
            print(message)
            n_messages += 1
    sys.exit(n_messages)


if __name__ == "__main__":
    main()
