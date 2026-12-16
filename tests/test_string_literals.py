"""
MathJSON string literals: {"str": "text"} is the text itself, never a name.
https://cortexjs.io/math-json/#strings
"""

import os
import sys

import pytest

sys.path.append(os.path.join(os.path.dirname(__file__), "../src/"))

from mathjson_solver import create_solver, data, extract_variables


def lit(text):
    return {"str": text}


PARAMS = {"status": "gold", "active": False, "salary": 99999}


@pytest.mark.parametrize("legacy_v1", [False, True])
@pytest.mark.parametrize(
    "expression, expected",
    [
        (lit("status"), "status"),
        (lit(""), ""),
        (lit("unbound"), "unbound"),
        (lit("True"), "True"),
        (lit("False"), "False"),
        (["Type", lit("True")], "string"),
        (
            ["String", "Your ", lit("status"), " is: ", lit("active")],
            "Your status is: active",
        ),
        (["ToUpperCase", lit("status")], "STATUS"),
        (["Array", lit("status"), "status"], ["Array", "status", "status"]),
        (["First", ["Array", lit("status")]], "status"),
        (["In", lit("status"), ["Array", lit("status")]], True),
        (["Equal", "status", lit("gold")], True),
        (["If", ["Equal", "status", lit("gold")], lit("salary"), 0], "salary"),
        (["Constants", ["a", lit("status")], "a"], "status"),
        (
            ["Constants", ["status", "salary"], ["String", lit("status")]],
            "status",
        ),
        (["Map", ["Array", 1], ["Function", lit("status")]], ["Array", "status"]),
        (["Hold", lit("status")], "status"),
        (["IsDefined", lit("status")], False),
        (["IsDefined", "status"], True),
        # Text in head position is not a construct call
        ([lit("Add"), 1, 2], ["Add", 1, 2]),
    ],
)
def test_string_literals(expression, expected, legacy_v1):
    result = create_solver(PARAMS, legacy_v1=legacy_v1)(expression)
    assert result == expected
    assert type(result) is type(expected)


@pytest.mark.parametrize(
    "expression",
    [
        ["StrictMap", ["Array", 1], [lit("Add"), 1]],
        ["StrictMap", ["Array", 1], [lit("Function"), ["Add", "_", 1]]],
    ],
)
def test_string_literal_is_not_callable(expression):
    with pytest.raises(Exception, match="string literal"):
        create_solver({})(expression)


def test_unwrapped_parameter_value_can_be_a_literal():
    assert create_solver({"x": lit("status"), **PARAMS})("x") == "status"


def test_data_is_not_read_as_a_literal():
    assert create_solver({"x": data(lit("status"))})("x") == lit("status")


@pytest.mark.parametrize(
    "value", [{"str": "a", "other": 1}, {"str": 1}, {"other": "a"}, {}]
)
def test_other_dicts_are_unchanged(value):
    assert create_solver({})(value) == value


def test_literal_is_not_a_free_variable():
    expression = ["String", lit("status"), "name"]
    assert extract_variables(expression, set(), set()) == {"name"}
