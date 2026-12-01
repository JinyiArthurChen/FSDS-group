import ast
from pathlib import Path

import pytest

from qmd_test_utils import discover_qmd_files, read_front_matter, read_python_chunks


ROOT = Path(__file__).resolve().parents[2]
QMD_FILES = discover_qmd_files(ROOT)


@pytest.mark.parametrize(
    "qmd_path",
    QMD_FILES,
    ids=lambda path: str(path.relative_to(ROOT)),
)
def test_qmd_front_matter_is_valid_yaml(qmd_path):
    assert isinstance(read_front_matter(qmd_path), dict)


@pytest.mark.parametrize(
    "qmd_path",
    QMD_FILES,
    ids=lambda path: str(path.relative_to(ROOT)),
)
def test_python_chunks_parse(qmd_path):
    for chunk_number, chunk in enumerate(read_python_chunks(qmd_path), start=1):
        ast.parse(chunk, filename=f"{qmd_path} Python chunk {chunk_number}")
