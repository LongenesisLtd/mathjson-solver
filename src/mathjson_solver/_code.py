"""
How the evaluator tells code from data.

MathJSON writes both with the same JSON types: "salary" can be a reference
to a parameter or the text "salary", and ["Multiply", 6, 7] can be a call or
a list somebody submitted. So whatever is to be evaluated - the expression
handed to the solver, and the value of a parameter that is not wrapped in
`data` - is converted to the `Sym` and `Expr` types below, and only those
are ever looked up or called. Everything else is a value and is returned as
is, including what a construct computes.

Internally it is code that gets marked, so that forgetting a mark fails
safe: the result is a call that does not run, not data that does.
"""


class data:
    """
    Marks a parameter value as data: the solver returns it as given and
    never evaluates it as MathJSON.

        create_solver({"comment": data("salary"), "salary": 1000})("comment")
        # "salary"; without `data` it would be 1000

    Wrap every value that comes from a source which must not be able to
    reference other parameters or call constructs, and every value computed
    from one before passing it back in as a parameter.
    """

    __slots__ = ("value",)

    def __init__(self, value):
        self.value = value

    def __repr__(self):
        return f"data({self.value!r})"


class Sym(str):
    """A string written in the expression: a name to look up, or a literal."""

    __slots__ = ()


class Expr(list):
    """A list written in the expression: a construct call."""

    __slots__ = ()


class Lit(str):
    """
    A MathJSON string literal, {"str": "text"}, in code: it evaluates to the
    text. Unlike a `Sym` it is never a name or the head of a construct call.
    """

    __slots__ = ()


class LegacyLn(Sym):
    """The head "Ln" where the caller wrote "Log" and `legacy_v1` rewrote it."""

    __slots__ = ()


def mark(expr):
    """
    Convert an expression or an unwrapped parameter value into code. Anything
    wrapped in `data`, at any depth, comes out as a plain value instead.
    """
    if isinstance(expr, data):
        return unmark(expr.value)
    if isinstance(expr, dict) and len(expr) == 1 and type(expr.get("str")) is str:
        return Lit(expr["str"])
    if isinstance(expr, list):
        return Expr(mark(x) for x in expr)
    if type(expr) is LegacyLn:
        return expr
    if isinstance(expr, str):
        return Sym(str.__str__(expr))
    return expr


def unmark(value):
    """Convert code (or a value that contains some) into plain data."""
    if isinstance(value, data):
        return unmark(value.value)
    if isinstance(value, list):
        return [unmark(x) for x in value]
    if type(value) in (Sym, Lit, LegacyLn):
        return str.__str__(value)
    return value


def call(head, *args):
    """
    Build a construct call at runtime. A construct that assembles a new
    call and passes it to `f` must build it with this: `f` returns a plain
    list unevaluated.
    """
    return Expr([head, *args])
