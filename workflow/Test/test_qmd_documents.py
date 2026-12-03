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


@pytest.mark.parametrize(
    "qmd_path",
    QMD_FILES,
    ids=lambda path: str(path.relative_to(ROOT)),
)
def test_qmd_imports_are_available(qmd_path):
    failures = []
    for chunk_number, chunk in enumerate(read_python_chunks(qmd_path), start=1):
        filename = f"{qmd_path.relative_to(ROOT)} Python chunk {chunk_number}"
        for node in ast.walk(ast.parse(chunk, filename=filename)):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                statement = ast.Module(body=[node], type_ignores=[])
                try:
                    exec(compile(statement, filename, "exec"), {})
                except ImportError as error:
                    failures.append(f"{filename}: {ast.unparse(node)} ({error})")

    assert not failures, "\n".join(failures)


def test_q1_percentage_helpers_handle_zero_denominators():
    import pandas as pd

    from qmd_test_utils import load_qmd_symbols

    helpers = load_qmd_symbols(
        ROOT / "Question 1" / "Q1.qmd",
        {"percentage_of", "percentage_growth"},
        {},
    )
    baseline = pd.Series([10, 0, 5])
    observed = pd.Series([15, 2, 0])

    share = helpers["percentage_of"](observed, baseline)
    growth = helpers["percentage_growth"](baseline, observed)

    pd.testing.assert_series_equal(share, pd.Series([150.0, float("nan"), 0.0]))
    pd.testing.assert_series_equal(growth, pd.Series([50.0, float("nan"), -100.0]))
