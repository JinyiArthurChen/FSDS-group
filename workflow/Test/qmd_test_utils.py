import ast
import re
from pathlib import Path

import yaml


PYTHON_CHUNK_PATTERN = re.compile(
    r"```\{python\}\s*\n(.*?)\n```",
    flags=re.DOTALL,
)


def discover_qmd_files(root):
    ignored_directories = {".git", ".quarto", "_site"}
    return sorted(
        path
        for path in Path(root).rglob("*.qmd")
        if not ignored_directories.intersection(path.parts)
    )


def read_front_matter(path):
    text = Path(path).read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise ValueError(f"{path} has no YAML front matter")
    _, front_matter, _ = text.split("---", 2)
    return yaml.safe_load(front_matter)


def read_python_chunks(path):
    text = Path(path).read_text(encoding="utf-8")
    return PYTHON_CHUNK_PATTERN.findall(text)


def load_qmd_symbols(path, names, namespace):
    selected_nodes = []
    found_names = set()

    for chunk in read_python_chunks(path):
        for node in ast.parse(chunk, filename=str(path)).body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if node.name in names:
                    selected_nodes.append(node)
                    found_names.add(node.name)
            elif isinstance(node, (ast.Assign, ast.AnnAssign)):
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                assigned_names = {
                    target.id for target in targets if isinstance(target, ast.Name)
                }
                if assigned_names & names:
                    selected_nodes.append(node)
                    found_names.update(assigned_names & names)

    missing_names = names - found_names
    if missing_names:
        raise ValueError(f"{path} is missing Python symbols: {sorted(missing_names)}")

    module = ast.Module(body=selected_nodes, type_ignores=[])
    exec(compile(module, str(path), "exec"), namespace)
    return namespace
