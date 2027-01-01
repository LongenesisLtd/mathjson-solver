import sys
import os
import pytest

sys.path.append(os.path.join(os.path.dirname(__file__), "../src/"))

from mathjson_solver import extract_variables


@pytest.mark.parametrize(
    "parameters, expression, expected_result",
    [
        ({}, ["Add", 2, 4, 3], set()),
        ({}, ["Sum", 2, "a", 3], set(["a"])),
        ({"a": 5}, ["Sum", 2, "a", 3], set()),
        ({"a": 5, "b": 6}, ["Sum", 2, "a", "c"], set(["c"])),
        ({}, ["Constants", ["c", 1], ["d", ["Add", 2, "a"]], "d"], set(["a"])),
        ({}, ["Constants", ["c", 1], ["b", ["Add", 2, "a"]], "d"], set(["a", "d"])),
        # Now with "ugly" variables that mimic the ones used for deep referencing.
        (
            {},
            ["Add", "[slug1][0][question1]", "y", 4, "[slug1][-3:-1][question1]"],
            set(["[slug1][0][question1]", "y", "[slug1][-3:-1][question1]"]),
        ),
        (
            {},
            ["If", [["Equal", "[uzwuoy][-1][question1]", 200], 200], 1],
            set(["[uzwuoy][-1][question1]"]),
        ),
        (
            {},
            [
                "If",
                [["Equal", "[uzwuoy][-1][question1]", 200], 201],
                [["Equal", "[uzwuoy][-2][question1]", 100], 101],
                1,
            ],
            set(["[uzwuoy][-1][question1]", "[uzwuoy][-2][question1]"]),
        ),
    ],
)
def test_extract_variables(parameters, expression, expected_result):
    assert (
        extract_variables(expression, set(), set([x for x in parameters.keys()]))
        == expected_result
    )


@pytest.mark.parametrize(
    "expression, expected",
    [
        ([], set()),
        (["Add", ["Constants", ["x", 1], "x"], "x"], {"x"}),
        (["Constants", ["x", "x"], ["y", "x"], "y"], {"x"}),
        (["Add", ["Map", "arr", ["Function", ["Add", "y", 1], "y"]], "y"], {"arr", "y"}),
        (["Add", ["Map", "arr", ["Function", ["Add", "_", 1]]], "_1"], {"arr", "_1"}),
        (
            [
                "Reduce",
                "items",
                "total",
                ["Add", "total", "item", "index", "tax"],
                ["Variable", "total"],
                ["Variable", "item"],
                ["Variable", "index"],
            ],
            {"items", "total", "tax"},
        ),
        (
            [
                "TrapezoidalIntegrate",
                ["Multiply", "t", "scale"],
                "start",
                "end",
                "steps",
                ["Variable", "t"],
            ],
            {"scale", "start", "end", "steps"},
        ),
    ],
)
def test_bound_names_are_local(expression, expected):
    assert extract_variables(expression, set(), set()) == expected


def test_caller_sets_are_not_modified():
    variables = {"existing"}
    ignored = {"known"}
    expr = ["Function", ["Add", "param", "known", "other"], "param"]

    assert extract_variables(expr, variables, ignored) == {"existing", "other"}
    assert variables == {"existing"}
    assert ignored == {"known"}


def test_expression_only():
    assert extract_variables(["Add", "a", 1]) == {"a"}
    assert extract_variables([]) == set()
