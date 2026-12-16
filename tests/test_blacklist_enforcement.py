"""
A blacklisted construct is disabled under each of its names and on each path
that can reach it, and using it is reported to the caller.
"""

import math
import os
import sys

import pytest

sys.path.append(os.path.join(os.path.dirname(__file__), "../src/"))

from mathjson_solver import create_solver, MathJSONException


def assert_disabled(expression, blacklist, **options):
    solver = create_solver({}, blacklist=blacklist, **options)
    with pytest.raises(MathJSONException, match="has been disabled") as info:
        solver(expression)
    assert isinstance(info.value.e, PermissionError)


ARRAY = ["Array", 1, 2, 3]


# --- aliases, in both directions ---
@pytest.mark.parametrize(
    "blacklisted, expression",
    [
        ("Binomial", ["Choose", 5, 2]),
        ("Choose", ["Binomial", 5, 2]),
        ("Log2", ["Lb", 8]),
        ("Lb", ["Log2", 8]),
        ("Log10", ["Lg", 100]),
        ("Lg", ["Log10", 100]),
        ("Array", ["List", 1, 2]),
        ("Average", ["Mean", ARRAY]),
        ("Mean", ["Average", ARRAY]),
        ("Length", ["Count", ARRAY]),
        ("In", ["Element", 1, ARRAY]),
        ("Not_in", ["NotIn", 1, ARRAY]),
        ("NotIn", ["NotElement", 1, ARRAY]),
        ("Contains_any_of", ["ContainsAnyOf", ARRAY, ARRAY]),
        ("Contains_all_of", ["ContainsAllOf", ARRAY, ARRAY]),
        ("Contains_none_of", ["ContainsNoneOf", ARRAY, ARRAY]),
        ("Characters", ["GraphemeClusters", "abc"]),
        ("Appended", ["Append", ARRAY, 4]),
        ("JacobiSymbol", ["LegendreSymbol", 2, 7]),
        ("IsSame", ["Same", 1, 1]),
    ],
)
def test_aliases_are_disabled_together(blacklisted, expression):
    assert_disabled(expression, [blacklisted])


# --- Fold is implemented with Reduce ---
@pytest.mark.parametrize(
    "expression", [["Fold", ["Add"], ARRAY], ["Fold", ["Add"], ARRAY, 10]]
)
def test_fold_respects_reduce(expression):
    assert_disabled(expression, ["Reduce"])


@pytest.mark.parametrize(
    "expression, expected",
    [(["Fold", ["Add"], ARRAY], 6), (["Fold", ["Add"], ARRAY, 10], 16)],
)
def test_fold_still_works(expression, expected):
    assert create_solver({})(expression) == expected


# --- lambdas passed as arguments ---
LAMBDA = ["Function", ["Add", "_", 1]]


@pytest.mark.parametrize(
    "expression",
    [
        ["Map", ARRAY, LAMBDA],
        ["StrictMap", ARRAY, LAMBDA],
        ["Filter", ARRAY, LAMBDA],
        ["Reduce", ARRAY, ["Function", ["Add", "_1", "_2"]]],
        ["CountIf", ARRAY, LAMBDA],
    ],
)
def test_function_arguments_respect_blacklist(expression):
    assert_disabled(expression, ["Function"])


# --- legacy_v1 ---
@pytest.mark.parametrize("blacklisted", ["Log", "Ln"])
def test_legacy_log_is_disabled_by_either_name(blacklisted):
    assert_disabled(["Log", 100], [blacklisted], legacy_v1=True)


def test_legacy_explicit_ln_is_not_disabled_by_log():
    solver = create_solver({}, legacy_v1=True, blacklist=["Log"])
    assert solver(["Ln", 100]) == pytest.approx(math.log(100))


def test_legacy_translation_is_unchanged_in_results():
    solver = create_solver({}, legacy_v1=True, blacklist=["Log"])
    assert solver(["Hold", ["Log", "x"]]) == ["Ln", "x"]


# --- constructs that catch errors must not catch this one ---
BLOCKED = ["PowerSet", ARRAY]


@pytest.mark.parametrize(
    "expression",
    [
        ["Constants", ["x", BLOCKED], "x"],
        ["Constants", ["x", BLOCKED], 1],
        ["Map", ARRAY, ["Function", BLOCKED]],
        ["If", [True, BLOCKED], "fallback"],
        ["If", [["IsEmpty", BLOCKED], "yes"], "fallback"],
        ["Constants", ["x", ["Map", ARRAY, ["Function", BLOCKED]]], "x"],
    ],
)
def test_blacklist_error_is_not_swallowed(expression):
    assert_disabled(expression, ["PowerSet"])


@pytest.mark.parametrize(
    "expression, expected",
    [
        (["Constants", ["x", ["Divide", 1, 0]], 7], 7),
        (["Map", ["Array", 0], ["Function", ["Divide", 1, "_"]]], ["Array", 0]),
        (["If", [True, ["Divide", 1, 0]], "fallback"], "fallback"),
        (["If", [["Divide", 1, 0], "yes"], "fallback"], "fallback"),
    ],
)
def test_other_errors_are_still_handled_as_before(expression, expected):
    solver = create_solver({}, blacklist=["PowerSet"])
    assert solver(expression) == expected
