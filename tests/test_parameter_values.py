"""
A parameter value is evaluated as MathJSON, unless it is wrapped in `data`, in
which case it is returned as given.
"""

import os
import sys

import pytest

sys.path.append(os.path.join(os.path.dirname(__file__), "../src/"))

from mathjson_solver import create_solver, data, MathJSONException

SALARY = {"salary": 99999}
TO_STRING = ["Function", ["String", "_"]]


@pytest.mark.parametrize("legacy_v1", [False, True])
@pytest.mark.parametrize(
    "parameters, expression, expected",
    [
        # Text equal to the name of another parameter
        ({"comment": data("salary"), **SALARY}, "comment", "salary"),
        (
            {"comment": data("salary"), **SALARY},
            ["String", "Comment: ", "comment"],
            "Comment: salary",
        ),
        ({"comment": data("salary"), **SALARY}, ["Equal", "comment", 99999], False),
        ({"a": data("a")}, "a", "a"),
        ({"a": "b", "b": data("a")}, "a", "a"),
        # Text equal to a boolean literal
        ({"answer": data("True")}, "answer", "True"),
        ({"answer": data("True")}, ["Type", "answer"], "string"),
        ({"answer": data("False")}, ["ToUpperCase", "answer"], "FALSE"),
        ({"xs": data(["Array", "True", "no"])}, ["First", "xs"], "True"),
        ({"flag": data("True")}, ["Equal", "flag", "True"], False),
        ({"flag": data("True")}, ["Equal", "flag", ["Hold", "True"]], True),
        # A value shaped like an expression
        ({"answer": data(["Multiply", 6, 7])}, "answer", ["Multiply", 6, 7]),
        ({"answer": data(["Divide", 1, 0])}, "answer", ["Divide", 1, 0]),
        ({"answer": data(["Log", 10])}, "answer", ["Log", 10]),
        ({"xs": data(["Hold", "b"])}, ["Type", "xs"], "list"),
        (
            {"xs": data(["Array", 10, ["Sum", 30, 1]])},
            ["AtIndex", "xs", 1],
            ["Sum", 30, 1],
        ),
        ({"xs": data(["Array", 10, ["Sum", 30, 1]])}, ["At", "xs", 2], ["Sum", 30, 1]),
        ({"xs": data([])}, "xs", []),
        ({"choices": data(["Hold", "b"])}, ["In", "Hold", "choices"], True),
        ({"choices": data(["Mode", "Median"])}, ["In", "Median", "choices"], True),
        # Nested inside a data collection, or data nested inside a code one
        ({"xs": data(["Array", "salary"]), **SALARY}, ["First", "xs"], "salary"),
        ({"xs": ["Array", data("salary")], **SALARY}, ["First", "xs"], "salary"),
        ({"xs": data(["Array", data("salary")]), **SALARY}, ["First", "xs"], "salary"),
        (
            {"xs": data(["Array", "salary"]), **SALARY},
            ["Map", "xs", TO_STRING],
            ["Array", "salary"],
        ),
        (
            {"xs": data(["Array", "salary"]), **SALARY},
            ["Reduce", "xs", ["Function", ["String", "_2"], "_1", "_2"], ""],
            "salary",
        ),
        # Reached through another parameter or a local binding
        ({"p": "comment", "comment": data("salary"), **SALARY}, "p", "salary"),
        (
            {"comment": data("salary"), **SALARY},
            ["Constants", ["a", "comment"], ["String", "a"]],
            "salary",
        ),
        (
            {"comment": data("salary"), **SALARY},
            ["Constants", ["a", "comment"], ["Variable", "a"]],
            "salary",
        ),
        (
            {"comment": data("True")},
            ["Constants", ["a", "comment"], ["Type", "a"]],
            "string",
        ),
        # Text computed from data
        (
            {"row": data("salary,True"), **SALARY},
            ["Map", ["StringSplit", "row", ","], TO_STRING],
            ["Array", "salary", "True"],
        ),
        (
            {"a": data("sal"), "b": data("ary"), **SALARY},
            ["Constants", ["x", ["String", "a", "b"]], "x"],
            "salary",
        ),
    ],
)
def test_data_is_not_evaluated(parameters, expression, expected, legacy_v1):
    solver = create_solver(parameters, legacy_v1=legacy_v1)
    assert solver(expression) == expected


@pytest.mark.parametrize(
    "parameters, expression, expected",
    [
        ({"a": "salary", **SALARY}, "a", 99999),
        ({"a": "b", "b": "c", "c": 1}, "a", 1),
        ({"a": "a"}, "a", "a"),
        ({"a": "True"}, "a", True),
        ({"a": "False"}, ["IsTrue", "a"], False),
        ({"a": ["Add", 1, 2]}, "a", 3),
        ({"a": []}, "a", None),
        ({"xs": ["Array", "salary"], **SALARY}, ["First", "xs"], 99999),
        ({"xs": ["Array", 10, ["Sum", 30, 1]]}, ["AtIndex", "xs", 1], 31),
    ],
)
def test_unwrapped_parameters_are_evaluated(parameters, expression, expected):
    assert create_solver(parameters)(expression) == expected


@pytest.mark.parametrize(
    "parameters, expression, expected",
    [
        (
            {"row": "salary,y", **SALARY},
            ["Map", ["StringSplit", "row", ","], TO_STRING],
            ["Array", "salary", "y"],
        ),
        (SALARY, ["Constants", ["a", ["String", "sal", "ary"]], "a"], "salary"),
    ],
)
def test_computed_values_are_not_evaluated_again(parameters, expression, expected):
    assert create_solver(parameters)(expression) == expected


@pytest.mark.parametrize("wrap", [data, lambda value: ["Array", data(value)]])
def test_result_does_not_alias_parameter_value(wrap):
    value = ["Array", 1, ["Array", 2]]
    result = create_solver({"xs": wrap(value)})("xs")
    inner = result if wrap is data else result[1]
    inner[2].append(3)
    assert value == ["Array", 1, ["Array", 2]]


def test_expression_is_not_modified():
    expression = ["Map", "xs", ["Function", ["Add", "_", 1]]]
    create_solver({"xs": ["Array", 1]})(expression)
    assert expression == ["Map", "xs", ["Function", ["Add", "_", 1]]]
    assert type(expression) is list and type(expression[0]) is str


def _assert_plain(value):
    assert type(value).__module__ != "mathjson_solver._code", repr(value)
    if isinstance(value, list):
        for item in value:
            _assert_plain(item)


@pytest.mark.parametrize(
    "expression",
    [
        "unbound",
        ["Unknown", "a", ["Add", 1, 2]],
        ["Head", ["Add", 1, 2]],
        ["Tail", ["Add", "a", ["Add", 1, 2]]],
        ["Hold", "a"],
        ["Hold", ["Add", "a", ["Add", 1, 2]]],
        ["Function", ["Add", "_", 1]],
        ["Interval", 0, ["Open", 1]],
        ["NormalDistribution", 0, 1],
        ["Array", "a", ["Interval", 0, 1]],
        ["Constants", ["x", ["Interval", 0, 1]], "x"],
    ],
)
def test_results_contain_only_plain_types(expression):
    _assert_plain(create_solver({})(expression))


@pytest.mark.parametrize(
    "expression, expected",
    [
        (["Type", ["Interval", 0, 1]], "list"),
        (["Type", ["Hold", "a"]], "string"),
        (["Type", ["Hold", ["Add", 1, 2]]], "list"),
        (["IdenticallyEqual", ["Head", ["Add", 1]], ["String", "Add"]], True),
    ],
)
def test_unevaluated_parts_of_the_formula_keep_their_type(expression, expected):
    assert create_solver({})(expression) == expected


def test_exception_carries_plain_expression():
    with pytest.raises(MathJSONException) as info:
        create_solver({})(["Divide", 1, ["Subtract", 1, 1]])
    _assert_plain(info.value.expr)
    assert str(info.value) == (
        "Problem in Divide. ['Divide', 1, ['Subtract', 1, 1]]. division by zero"
    )
