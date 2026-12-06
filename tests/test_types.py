# -*- coding: utf-8 -*-
import os

import pytest

import click

pathlib = pytest.importorskip("pathlib")


def _invoke(runner, path_type_kwargs, args):
    seen = []

    @click.command()
    @click.argument("p", type=click.Path(**path_type_kwargs))
    def cli(p):
        seen.append(p)

    result = runner.invoke(cli, args)
    assert result.exception is None, result.output
    return seen[0]


def test_path_type_pathlib_missing_file(runner):
    with runner.isolated_filesystem():
        rv = _invoke(runner, {"path_type": pathlib.Path}, ["missing.txt"])
        assert isinstance(rv, pathlib.Path)
        assert rv == pathlib.Path("missing.txt")


def test_path_type_pathlib_checks(runner):
    with runner.isolated_filesystem():
        with open("a.txt", "w") as f:
            f.write("x")

        rv = _invoke(
            runner,
            {
                "path_type": pathlib.Path,
                "exists": True,
                "dir_okay": False,
                "readable": True,
                "writable": True,
            },
            ["a.txt"],
        )
        assert isinstance(rv, pathlib.Path)
        assert rv == pathlib.Path("a.txt")

        os.mkdir("d")
        rv = _invoke(
            runner,
            {"path_type": pathlib.Path, "exists": True, "file_okay": False},
            ["d"],
        )
        assert isinstance(rv, pathlib.Path)
        assert rv == pathlib.Path("d")


def test_path_type_pathlib_failed_check(runner):
    @click.command()
    @click.argument("p", type=click.Path(exists=True, path_type=pathlib.Path))
    def cli(p):
        pass

    with runner.isolated_filesystem():
        result = runner.invoke(cli, ["missing.txt"])
        assert result.exit_code == 2
        assert "does not exist" in result.output


def test_path_type_pathlib_resolve_path(runner):
    with runner.isolated_filesystem():
        with open("a.txt", "w") as f:
            f.write("x")

        rv = _invoke(
            runner,
            {"path_type": pathlib.Path, "exists": True, "resolve_path": True},
            ["a.txt"],
        )
        assert isinstance(rv, pathlib.Path)
        assert rv.is_absolute()
        assert rv == pathlib.Path(os.path.realpath("a.txt"))


def test_path_type_pathlib_allow_dash(runner):
    rv = _invoke(runner, {"path_type": pathlib.Path, "allow_dash": True}, ["-"])
    assert rv == pathlib.Path("-")


def test_path_type_pathlib_from_bytes():
    rv = click.Path(path_type=pathlib.Path).convert(b"some/file.txt", None, None)
    assert isinstance(rv, pathlib.Path)
    assert rv == pathlib.Path("some/file.txt")


def test_path_type_pathlib_idempotent():
    value = pathlib.Path("some/file.txt")
    rv = click.Path(path_type=pathlib.Path).convert(value, None, None)
    assert rv == value


@pytest.mark.parametrize(
    ("path_type", "value", "expect"),
    [
        (None, "a.txt", "a.txt"),
        (None, b"a.txt", b"a.txt"),
        (str, "a.txt", "a.txt"),
        (bytes, b"a.txt", b"a.txt"),
        (bytes, u"a.txt", b"a.txt"),
        (type(u""), b"a.txt", u"a.txt"),
    ],
)
def test_path_type_str_bytes_unchanged(path_type, value, expect):
    rv = click.Path(path_type=path_type).convert(value, None, None)
    assert rv == expect
    assert type(rv) is type(expect)


def test_path_default_returns_str(runner):
    with runner.isolated_filesystem():
        rv = _invoke(runner, {}, ["missing.txt"])
        assert type(rv) is str
        assert rv == "missing.txt"
