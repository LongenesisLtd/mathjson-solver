import sys
import warnings
from typing import Any as _Any
from collections.abc import Callable, Iterable
from functools import reduce
import math

from ._code import Sym, Expr, Lit, mark, unmark

from ._common import comparison_safe_converter
from ._exceptions import MathJSONExpression, MathJSONException

# def requires_array(func):
#     def inner1(*args, **kwargs):
#         try:
#             if args[0][1][0] == "Array" and len(args[0][1]) > 0:
#                 return func(*args, **kwargs)
#             else:
#                 raise ValueError(f"'{func.__name__}' should receive a list")
#         except TypeError:
#             raise ValueError(f"'{func.__name__}' really should receive a list")

#     return inner1


def translate_v1_mathjson(expr: MathJSONExpression) -> MathJSONExpression:
    """
    Rewrite a MathJSON expression written for mathjson-solver < 2.0.0 so it
    evaluates to the same result on >= 2.0.0.

    The only breaking change introduced in 2.0.0 is "Log": before 2.0.0 it
    always meant natural log (`["Log", x]` == `math.log(x)`); from 2.0.0 on
    it matches CortexJS (`["Log", x]` is log base 10, `["Log", x, b]` is log
    base `b`), and natural log moved to "Ln". Since the pre-2.0.0 "Log" only
    ever took one argument, every legacy `["Log", x]` node has exactly one
    correct translation: `["Ln", x]`. This function walks the expression
    tree and applies that rewrite, leaving everything else untouched, so
    existing expressions don't need to be hand-migrated to keep working
    while still gaining access to functions added in 2.x.
    """
    if isinstance(expr, list):
        if len(expr) == 2 and expr[0] == "Log":
            return ["Ln", translate_v1_mathjson(expr[1])]
        return [translate_v1_mathjson(item) for item in expr]
    return expr


from ._arithmetic_constructs import (
    Add,
    Sum,
    Subtract,
    Max,
    Min,
    Average,
    Median,
    Clamp,
    Int,
    Float,
    Floor,
    Ceil,
    Numerator,
    Denominator,
    Rational,
    Product,
)
from ._array_arithmetic_constructs import (
    MultiplyByScalar,
    MultiplyByArray,
    AddScalar,
    SubtractScalar,
    AddArray,
    SubtractArray,
    GenerateRange,
    AtIndex,
    Slice,
    CumulativeProduct,
    CumulativeSum,
    Interp,
    FindIntervalIndex,
    TrapezoidalIntegrate,
)
from ._collection_constructs import (
    Arr,
    Length,
    First,
    Second,
    Third,
    Last,
    Rest,
    Most,
    Reverse,
    Sort,
    IsEmpty,
    Range,
    Join,
    Unique,
    Zip,
    At,
    Take,
    Drop,
    TakeWhile,
    DropWhile,
    Contains,
    IndexOf,
    IndexWhere,
    Find,
    CountIf,
    Position,
    RotateLeft,
    RotateRight,
    MaxBy,
    MinBy,
    ArgMax,
    ArgMin,
    Ordering,
    FlatMap,
    Scan,
    Differences,
    Dedup,
    Insert,
    DeleteAt,
    ReplaceAt,
    Partition,
    Chunk,
    GroupBy,
    ChunkBy,
    Tally,
    Union,
    Intersection,
    SetMinus,
    SymmetricDifference,
    Subset,
    SubsetEqual,
    Superset,
    SupersetEqual,
    NotSubset,
    NotSuperset,
    Any,
    All,
    Interval,
    Open,
    In,
    Not_in,
    Contains_any_of,
    Contains_all_of,
    Contains_none_of,
    HasMatchingSublist,
    Appended,
)
from ._combinatorics_constructs import (
    Fibonacci,
    Multinomial,
    Subfactorial,
    BellNumber,
    PowerSet,
    Permutations,
    Combinations,
    CartesianProduct,
)
from ._comparison_constructs import (
    Not,
    IsDefined,
    IsUndefined,
    Greater,
    GreaterEqual,
    Less,
    LessEqual,
    IdenticallyEqual,
    Congruent,
    BooleanAnd,
    BooleanOr,
)
from ._control_flow_constructs import (
    Constants,
    Switch,
    StrictSwitch,
    Which,
    Variable,
    Function,
)
from ._core_constructs import (
    Head,
    Tail,
    Hold,
    Type,
    IsSame,
)
from ._datetime_constructs import (
    Strptime,
    Strftime,
    Now,
    Today,
    TimeDeltaDays,
    TimeDeltaMinutes,
    TimeDeltaHours,
    TimeDeltaWeeks,
    DateDiffSeconds,
    DateDiffMinutes,
    DateDiffHours,
    DateDiffDays,
    DateDiffYears,
)
from ._functional_constructs import (
    Fold,
    Map,
    StrictMap,
    Filter,
    Reduce,
)
from ._number_theory_constructs import (
    IsPrime,
    FactorInteger,
    PrimeFactors,
    PrimeNu,
    PrimeOmega,
    Radical,
    IsSquareFree,
    Divisors,
    Sigma0,
    Sigma1,
    SigmaMinus1,
    DivisorSigma,
    Totient,
    IsPerfectPower,
    NthPrime,
    NextPrime,
    PrimePi,
    ExtendedGCD,
    ChineseRemainder,
    CarmichaelLambda,
    JacobiSymbol,
    MultiplicativeOrder,
    PrimitiveRoot,
    LucasL,
    BernoulliB,
    ContinuedFraction,
    FromContinuedFraction,
    IntegerDigits,
    DigitCount,
    DigitSum,
    FromDigits,
    IsSquare,
    IsTriangular,
    IsPentagonal,
    IsOctahedral,
    IsCenteredSquare,
    IsPerfect,
    IsAbundant,
    IsHappy,
)
from ._special_function_constructs import (
    Beta,
    Factorial2,
    ErfInv,
    LambertW,
    AGM,
    EllipticK,
    EllipticE,
    Hypergeometric1F1,
    Hypergeometric2F1,
    BesselJ,
    BesselY,
    BesselI,
    BesselK,
    AiryAi,
    AiryBi,
    AiryAiPrime,
    AiryBiPrime,
    Zeta,
    GammaRegularized,
    BetaRegularized,
)
from ._statistics_constructs import (
    Variance,
    StandardDeviation,
    PopulationVariance,
    PopulationStandardDeviation,
    Mode,
    Quartiles,
    InterquartileRange,
    Covariance,
    Correlation,
    Skewness,
    Kurtosis,
    LinearRegression,
    PolynomialFit,
    NormalDistribution,
    BinomialDistribution,
    PoissonDistribution,
    UniformDistribution,
    ExponentialDistribution,
    PDF,
    CDF,
    Quantile,
)
from ._string_constructs import (
    Str,
    String,
    StringJoin,
    Utf8,
    Utf16,
    UnicodeScalars,
    StringFrom,
    Characters,
    StringSplit,
    StringReplace,
    StringCompare,
    IntegerString,
    DigitsFrom,
    NumberFrom,
    StringRepeat,
    PadStart,
    PadEnd,
    RegExp,
    IsMatch,
    StringMatch,
    StringMatchAll,
)
from ._trig_constructs import (
    Sin,
    Arcsin,
    Cos,
    Arccos,
    Tan,
    Arctan,
    Pi,
)


def If(f, c, solver_parameters, s):
    if len(s) < 3:
        raise ValueError("Wrong parameters for 'If'")

    # Detect the CortexJS flat form: ["If", cond, then] or
    # ["If", cond, then, else]. In the Python pair-form below,
    # s[1] is always a [condition, value] pair whose first
    # element (the condition) is itself a MathJSON construct
    # call, e.g. ["Equal", 1, 0]. A CortexJS flat condition is
    # either not a list at all, or is itself such a construct
    # call (its own first element is a *known construct name*).
    # Requiring a known name - rather than any string - keeps a
    # Python-form condition that is a bare parameter reference,
    # e.g. ["If", ["my_flag", "yes"], "no"], from being
    # misdetected as CortexJS form.
    is_cortexjs_form = not isinstance(s[1], list) or (
        bool(s[1]) and isinstance(s[1][0], str) and s[1][0] in constructs
    )

    if is_cortexjs_form:
        if len(s) not in (3, 4):
            raise ValueError("Wrong parameters for 'If'")
        if f(s[1], c):
            return f(s[2], c)
        elif len(s) == 4:
            return f(s[3], c)
        else:
            return None  # CortexJS: Nothing, no else and condition false

    for x in s[1:-1]:
        if len(x) != 2:
            raise ValueError("Wrong if or elif in 'If'")
        try:
            if f(x[0], c):
                try:
                    return f(x[1], c)
                except MathJSONException:
                    # Branch failed, try next condition
                    continue
        except MathJSONException:
            return f(s[-1], c)  # return default value (else)

    return f(s[-1], c)


constructs = {
    "Sum": Sum,
    "Add": Add,
    "Subtract": Subtract,
    "Constants": Constants,
    "Switch": Switch,
    "StrictSwitch": StrictSwitch,
    "If": If,
    "Multiply": lambda f, c, solver_parameters, s: reduce(
        lambda a, b: float(a) * float(b), [f(x, c) for x in s[1:]]
    ),
    "Divide": lambda f, c, solver_parameters, s: f(s[1], c) / f(s[2], c),
    "Negate": lambda f, c, solver_parameters, s: -f(s[1], c),
    "Power": lambda f, c, solver_parameters, s: pow(f(s[1], c), f(s[2], c)),
    "Root": lambda f, c, solver_parameters, s: pow(f(s[1], c), 1.0 / f(s[2], c)),
    "Sqrt": lambda f, c, solver_parameters, s: pow(f(s[1], c), 1.0 / 2),
    "Square": lambda f, c, solver_parameters, s: pow(f(s[1], c), 2),
    "Exp": lambda f, c, solver_parameters, s: math.exp(f(s[1], c)),
    # CortexJS-compatible: ["Log", x] is log base 10; ["Log", x, b] is
    # log base b. Use "Ln" for natural log. (BREAKING as of 2.0.0 -
    # "Log" previously meant natural log.)
    "Log": lambda f, c, solver_parameters, s: (
        math.log10(f(s[1], c)) if len(s) == 2 else math.log(f(s[1], c), f(s[2], c))
    ),
    "Log2": lambda f, c, solver_parameters, s: math.log2(f(s[1], c)),
    "Log10": lambda f, c, solver_parameters, s: math.log10(f(s[1], c)),
    "Ln": lambda f, c, solver_parameters, s: math.log(f(s[1], c)),
    "Lb": lambda f, c, solver_parameters, s: math.log2(
        f(s[1], c)
    ),  # CortexJS name for Log2
    "Lg": lambda f, c, solver_parameters, s: math.log10(
        f(s[1], c)
    ),  # CortexJS name for Log10
    "LogOnePlus": lambda f, c, solver_parameters, s: math.log1p(f(s[1], c)),
    # "Equal": lambda s: f"{f(s[1], c)}" == f"{f(s[2], c)}",
    "Equal": lambda f, c, solver_parameters, s: comparison_safe_converter(f(s[1], c))
    == comparison_safe_converter(f(s[2], c)),
    "IsTrue": lambda f, c, solver_parameters, s: bool(f(s[1], c)),
    "IsFalse": lambda f, c, solver_parameters, s: not bool(f(s[1], c)),
    "StrictEqual": lambda f, c, solver_parameters, s: f(s[1], c) == f(s[2], c),
    "IdenticallyEqual": IdenticallyEqual,
    "Congruent": Congruent,
    # "Greater": lambda s: f(s[1], c) > f(s[2], c),
    "Greater": Greater,
    # "GreaterEqual": lambda s: f(s[1], c) >= f(s[2], c),
    "GreaterEqual": GreaterEqual,
    # "Less": lambda s: f(s[1], c) < f(s[2], c),
    "Less": Less,
    # "LessEqual": lambda s: f(s[1], c) <= f(s[2], c),
    "LessEqual": LessEqual,
    # "NotEqual": lambda s: f(s[1], c) != f(s[2], c),
    "NotEqual": lambda f, c, solver_parameters, s: comparison_safe_converter(f(s[1], c))
    != comparison_safe_converter(f(s[2], c)),
    "And": BooleanAnd,
    "Or": BooleanOr,
    "Abs": lambda f, c, solver_parameters, s: abs(f(s[1], c)),
    "Round": lambda f, c, solver_parameters, s: (
        round(f(s[1], c), f(s[2], c)) if len(s) == 3 else int(round(f(s[1], c)))
    ),
    "Max": Max,
    "Min": Min,
    "Average": Average,
    "Mean": Average,  # CortexJS name for Average
    "Median": Median,
    "Length": Length,
    "Count": Length,  # CortexJS name for Length
    "Any": Any,
    "All": All,
    "Array": Arr,
    "List": lambda f, c, solver_parameters, s: ["Array"]
    + [f(x, c) for x in s[1:]],  # CortexJS name for Array
    "In": In,
    "Not_in": Not_in,
    "Element": In,  # CortexJS name for In - array, string, or Interval membership
    "NotElement": Not_in,  # CortexJS name for Not_in
    "Contains_any_of": Contains_any_of,
    "Contains_all_of": Contains_all_of,
    "Contains_none_of": Contains_none_of,
    "NotIn": Not_in,
    "ContainsAnyOf": Contains_any_of,
    "ContainsAllOf": Contains_all_of,
    "ContainsNoneOf": Contains_none_of,
    "Int": Int,
    "Float": Float,
    "Floor": Floor,
    "Ceil": Ceil,
    "Str": Str,
    # --- Strings ---
    "String": String,
    "StringJoin": StringJoin,
    "ToUpperCase": lambda f, c, solver_parameters, s: f(s[1], c).upper(),
    "ToLowerCase": lambda f, c, solver_parameters, s: f(s[1], c).lower(),
    "CaseFold": lambda f, c, solver_parameters, s: f(s[1], c).casefold(),
    "Trim": lambda f, c, solver_parameters, s: f(s[1], c).strip(),
    "TrimStart": lambda f, c, solver_parameters, s: f(s[1], c).lstrip(),
    "TrimEnd": lambda f, c, solver_parameters, s: f(s[1], c).rstrip(),
    "StringSplit": StringSplit,
    "StringReplace": StringReplace,
    "StringCompare": StringCompare,
    "StringRepeat": StringRepeat,
    "PadStart": PadStart,
    "PadEnd": PadEnd,
    "Characters": Characters,
    "GraphemeClusters": Characters,  # CortexJS synonym for Characters
    "Utf8": Utf8,
    "Utf16": Utf16,
    "UnicodeScalars": UnicodeScalars,
    "StringFrom": StringFrom,
    "IntegerString": IntegerString,
    "DigitsFrom": DigitsFrom,
    "NumberFrom": NumberFrom,
    "RegExp": RegExp,
    "IsMatch": IsMatch,
    "StringMatch": StringMatch,
    "StringMatchAll": StringMatchAll,
    "Not": Not,
    # "IsDefined": lambda s: s[1] in c,
    "IsDefined": IsDefined,
    "IsUndefined": IsUndefined,
    "Map": Map,
    "StrictMap": StrictMap,
    "Filter": Filter,
    "HasMatchingSublist": HasMatchingSublist,
    "Strptime": Strptime,
    "Strftime": Strftime,
    "Today": Today,
    "Now": Now,
    "TimeDeltaWeeks": TimeDeltaWeeks,
    "TimeDeltaHours": TimeDeltaHours,
    "TimeDeltaMinutes": TimeDeltaMinutes,
    "TimeDeltaDays": TimeDeltaDays,
    "DateDiffSeconds": DateDiffSeconds,
    "DateDiffMinutes": DateDiffMinutes,
    "DateDiffHours": DateDiffHours,
    "DateDiffDays": DateDiffDays,
    "DateDiffYears": DateDiffYears,
    "Function": Function,
    "Variable": Variable,
    "MultiplyByScalar": MultiplyByScalar,
    "MultiplyByArray": MultiplyByArray,
    "AddScalar": AddScalar,
    "SubtractScalar": SubtractScalar,
    "AddArray": AddArray,
    "SubtractArray": SubtractArray,
    "GenerateRange": GenerateRange,
    "AtIndex": AtIndex,
    "Slice": Slice,
    "CumulativeProduct": CumulativeProduct,
    "CumulativeSum": CumulativeSum,
    "Interp": Interp,
    "FindIntervalIndex": FindIntervalIndex,
    "TrapezoidalIntegrate": TrapezoidalIntegrate,
    "Reduce": Reduce,
    "Product": Product,
    "Appended": Appended,
    "Sin": Sin,
    "Cos": Cos,
    "Tan": Tan,
    "Arcsin": Arcsin,
    "Arccos": Arccos,
    "Arctan": Arctan,
    "Arctan2": lambda f, c, solver_parameters, s: math.atan2(f(s[1], c), f(s[2], c)),
    "Pi": Pi,
    "Which": Which,  # CortexJS multi-branch conditional (not Switch - see Which's docstring)
    # --- Trigonometric: reciprocal, hyperbolic, area-hyperbolic ---
    "Cot": lambda f, c, solver_parameters, s: 1 / math.tan(f(s[1], c)),
    "Sec": lambda f, c, solver_parameters, s: 1 / math.cos(f(s[1], c)),
    "Csc": lambda f, c, solver_parameters, s: 1 / math.sin(f(s[1], c)),
    "Arccot": lambda f, c, solver_parameters, s: math.atan(1 / f(s[1], c)),
    "Arcsec": lambda f, c, solver_parameters, s: math.acos(1 / f(s[1], c)),
    "Arccsc": lambda f, c, solver_parameters, s: math.asin(1 / f(s[1], c)),
    "Sinh": lambda f, c, solver_parameters, s: math.sinh(f(s[1], c)),
    "Cosh": lambda f, c, solver_parameters, s: math.cosh(f(s[1], c)),
    "Tanh": lambda f, c, solver_parameters, s: math.tanh(f(s[1], c)),
    "Coth": lambda f, c, solver_parameters, s: 1 / math.tanh(f(s[1], c)),
    "Sech": lambda f, c, solver_parameters, s: 1 / math.cosh(f(s[1], c)),
    "Csch": lambda f, c, solver_parameters, s: 1 / math.sinh(f(s[1], c)),
    "Arsinh": lambda f, c, solver_parameters, s: math.asinh(f(s[1], c)),
    "Arcosh": lambda f, c, solver_parameters, s: math.acosh(f(s[1], c)),
    "Artanh": lambda f, c, solver_parameters, s: math.atanh(f(s[1], c)),
    "Arcoth": lambda f, c, solver_parameters, s: math.atanh(1 / f(s[1], c)),
    "Arsech": lambda f, c, solver_parameters, s: math.acosh(1 / f(s[1], c)),
    "Arcsch": lambda f, c, solver_parameters, s: math.asinh(1 / f(s[1], c)),
    "Hypot": lambda f, c, solver_parameters, s: math.hypot(f(s[1], c), f(s[2], c)),
    "Sinc": lambda f, c, solver_parameters, s: (
        1.0 if f(s[1], c) == 0 else math.sin(f(s[1], c)) / f(s[1], c)
    ),
    # --- Constants ---
    "Degrees": lambda f, c, solver_parameters, s: math.pi / 180,
    "ExponentialE": lambda f, c, solver_parameters, s: math.e,
    "GoldenRatio": lambda f, c, solver_parameters, s: (1 + math.sqrt(5)) / 2,
    "MachineEpsilon": lambda f, c, solver_parameters, s: sys.float_info.epsilon,
    "CatalanConstant": lambda f, c, solver_parameters, s: 0.915965594177219015054603514932384110774,
    "EulerGamma": lambda f, c, solver_parameters, s: 0.5772156649015328606065120900824024310421,
    "Rational": Rational,
    "Numerator": Numerator,
    "Denominator": Denominator,
    # --- Number theory / special functions ---
    "Chop": lambda f, c, solver_parameters, s: (
        0 if abs(f(s[1], c)) < 1e-10 else f(s[1], c)
    ),
    "Mod": lambda f, c, solver_parameters, s: f(s[1], c) % f(s[2], c),
    "Clamp": Clamp,
    "GCD": lambda f, c, solver_parameters, s: math.gcd(
        int(f(s[1], c)), int(f(s[2], c))
    ),
    "LCM": lambda f, c, solver_parameters, s: math.lcm(
        int(f(s[1], c)), int(f(s[2], c))
    ),
    "Factorial": lambda f, c, solver_parameters, s: math.factorial(int(f(s[1], c))),
    "Binomial": lambda f, c, solver_parameters, s: math.comb(
        int(f(s[1], c)), int(f(s[2], c))
    ),
    "IsPrime": IsPrime,
    "Erf": lambda f, c, solver_parameters, s: math.erf(f(s[1], c)),
    "Erfc": lambda f, c, solver_parameters, s: math.erfc(f(s[1], c)),
    # --- Number theory ---
    "PowerMod": lambda f, c, solver_parameters, s: pow(
        int(f(s[1], c)), int(f(s[2], c)), int(f(s[3], c))
    ),
    "ModularInverse": lambda f, c, solver_parameters, s: pow(
        int(f(s[1], c)), -1, int(f(s[2], c))
    ),
    "IntegerSqrt": lambda f, c, solver_parameters, s: math.isqrt(int(f(s[1], c))),
    "FactorInteger": FactorInteger,
    "PrimeFactors": PrimeFactors,
    "PrimeNu": PrimeNu,
    "PrimeOmega": PrimeOmega,
    "Radical": Radical,
    "IsSquareFree": IsSquareFree,
    "Divisors": Divisors,
    "Sigma0": Sigma0,
    "Sigma1": Sigma1,
    "SigmaMinus1": SigmaMinus1,
    "DivisorSigma": DivisorSigma,
    "Divides": lambda f, c, solver_parameters, s: f(s[2], c) % f(s[1], c) == 0,
    "Totient": Totient,
    "IsPerfectPower": IsPerfectPower,
    "NthPrime": NthPrime,
    "NextPrime": NextPrime,
    "PrimePi": PrimePi,
    "ExtendedGCD": ExtendedGCD,
    "ChineseRemainder": ChineseRemainder,
    "CarmichaelLambda": CarmichaelLambda,
    "JacobiSymbol": JacobiSymbol,
    "LegendreSymbol": JacobiSymbol,  # same algorithm when n is prime
    "MultiplicativeOrder": MultiplicativeOrder,
    "PrimitiveRoot": PrimitiveRoot,
    "LucasL": LucasL,
    "CatalanNumber": lambda f, c, solver_parameters, s: math.comb(
        2 * int(f(s[1], c)), int(f(s[1], c))
    )
    // (int(f(s[1], c)) + 1),
    "BernoulliB": BernoulliB,
    "ContinuedFraction": ContinuedFraction,
    "FromContinuedFraction": FromContinuedFraction,
    "IntegerDigits": IntegerDigits,
    "DigitCount": DigitCount,
    "DigitSum": DigitSum,
    "FromDigits": FromDigits,
    "IsSquare": IsSquare,
    "IsTriangular": IsTriangular,
    "IsPentagonal": IsPentagonal,
    "IsOctahedral": IsOctahedral,
    "IsCenteredSquare": IsCenteredSquare,
    "IsPerfect": IsPerfect,
    "IsAbundant": IsAbundant,
    "IsHappy": IsHappy,
    # --- Special functions ---
    "Gamma": lambda f, c, solver_parameters, s: math.gamma(f(s[1], c)),
    "GammaLn": lambda f, c, solver_parameters, s: math.lgamma(f(s[1], c)),
    "Beta": Beta,
    "Factorial2": Factorial2,
    "ErfInv": ErfInv,
    "LambertW": LambertW,
    "AGM": AGM,
    "EllipticK": EllipticK,
    "EllipticE": EllipticE,
    "Hypergeometric1F1": Hypergeometric1F1,
    "Hypergeometric2F1": Hypergeometric2F1,
    "BesselJ": BesselJ,
    "BesselY": BesselY,
    "BesselI": BesselI,
    "BesselK": BesselK,
    "AiryAi": AiryAi,
    "AiryBi": AiryBi,
    "AiryAiPrime": AiryAiPrime,
    "AiryBiPrime": AiryBiPrime,
    "Zeta": Zeta,
    "GammaRegularized": GammaRegularized,
    "BetaRegularized": BetaRegularized,
    # --- Combinatorics (trivial subset) ---
    "Choose": lambda f, c, solver_parameters, s: math.comb(
        int(f(s[1], c)), int(f(s[2], c))
    ),
    "Fibonacci": Fibonacci,
    "Multinomial": Multinomial,
    "Subfactorial": Subfactorial,
    "BellNumber": BellNumber,
    "PowerSet": PowerSet,
    "Permutations": Permutations,
    "Combinations": Combinations,
    "CartesianProduct": CartesianProduct,
    # --- Core: structural introspection ---
    "Head": Head,
    "Tail": Tail,
    "Hold": Hold,
    "Identity": lambda f, c, solver_parameters, s: f(s[1], c),
    "Type": Type,
    "IsSame": IsSame,
    "Same": IsSame,  # see IsSame's docstring for the distinction CortexJS draws
    # --- Boolean logic ---
    "Xor": lambda f, c, solver_parameters, s: bool(f(s[1], c)) ^ bool(f(s[2], c)),
    "Nand": lambda f, c, solver_parameters, s: not all(f(x, c) for x in s[1:]),
    "Nor": lambda f, c, solver_parameters, s: not any(f(x, c) for x in s[1:]),
    "Implies": lambda f, c, solver_parameters, s: (not f(s[1], c)) or bool(f(s[2], c)),
    "Equivalent": lambda f, c, solver_parameters, s: bool(f(s[1], c))
    == bool(f(s[2], c)),
    # --- Statistics ---
    "Variance": Variance,
    "StandardDeviation": StandardDeviation,
    "PopulationVariance": PopulationVariance,
    "PopulationStandardDeviation": PopulationStandardDeviation,
    "Mode": Mode,
    "Quartiles": Quartiles,
    "InterquartileRange": InterquartileRange,
    "Covariance": Covariance,
    "Correlation": Correlation,
    "Skewness": Skewness,
    "Kurtosis": Kurtosis,
    "LinearRegression": LinearRegression,
    "PolynomialFit": PolynomialFit,
    "NormalDistribution": NormalDistribution,
    "BinomialDistribution": BinomialDistribution,
    "PoissonDistribution": PoissonDistribution,
    "UniformDistribution": UniformDistribution,
    "ExponentialDistribution": ExponentialDistribution,
    "PDF": PDF,
    "CDF": CDF,
    "Quantile": Quantile,
    # --- Collections ---
    "First": First,
    "Second": Second,
    "Third": Third,
    "Last": Last,
    "Rest": Rest,
    "Most": Most,
    "Reverse": Reverse,
    "Sort": Sort,
    "IsEmpty": IsEmpty,
    "Range": Range,
    "Join": Join,
    "Unique": Unique,
    "Zip": Zip,
    "At": At,
    "Take": Take,
    "Drop": Drop,
    "TakeWhile": TakeWhile,
    "DropWhile": DropWhile,
    "Contains": Contains,
    "IndexOf": IndexOf,
    "IndexWhere": IndexWhere,
    "Find": Find,
    "CountIf": CountIf,
    "Position": Position,
    "RotateLeft": RotateLeft,
    "RotateRight": RotateRight,
    "MaxBy": MaxBy,
    "MinBy": MinBy,
    "ArgMax": ArgMax,
    "ArgMin": ArgMin,
    "Ordering": Ordering,
    "FlatMap": FlatMap,
    "Scan": Scan,
    "Differences": Differences,
    "Fold": Fold,
    "Dedup": Dedup,
    "Append": Appended,  # CortexJS name for Appended
    "Insert": Insert,
    "DeleteAt": DeleteAt,
    "ReplaceAt": ReplaceAt,
    "Partition": Partition,
    "Chunk": Chunk,
    "GroupBy": GroupBy,
    "ChunkBy": ChunkBy,
    "Tally": Tally,
    # --- Set algebra (over Array - no dedicated Set type) ---
    "Union": Union,
    "Intersection": Intersection,
    "SetMinus": SetMinus,
    "SymmetricDifference": SymmetricDifference,
    "Subset": Subset,
    "SubsetEqual": SubsetEqual,
    "Superset": Superset,
    "SupersetEqual": SupersetEqual,
    "NotSubset": NotSubset,
    "NotSuperset": NotSuperset,
    "Interval": Interval,
    "Open": Open,
}


def create_mathjson_solver(
    solver_parameters: dict[str, _Any],
    legacy_v1: bool = False,
    blacklist: Iterable[str] | None = None,
) -> Callable[[MathJSONExpression], _Any]:
    """
    Returns a function that evaluates a MathJSON expression.

    A value in `solver_parameters` is evaluated as MathJSON when it is
    referenced, unless it is wrapped in `mathjson_solver.data`, in which case
    it is returned as given. The result of evaluating either is a value and
    is not evaluated again.

    `blacklist` is deprecated and will be removed in 3.0.0. It is an
    iterable of construct names that this solver instance refuses to
    evaluate, checked against the name as written only. It is not a
    sandbox and doesn't make untrusted expressions safe. Applications
    that want to restrict which constructs are used should check
    expressions before passing them to the solver (see the README).
    """
    if blacklist is not None:
        warnings.warn(
            "'blacklist' is deprecated and will be removed in mathjson-solver 3.0.0. "
            "Check expressions before passing them to the solver instead.",
            DeprecationWarning,
            stacklevel=2,
        )
    blacklist = frozenset(blacklist) if blacklist else frozenset()

    def f(s, *args):
        # Only code is evaluated - see _code.py. Anything else is already
        # a value.
        if not isinstance(s, (Sym, Expr)):
            return str.__str__(s) if type(s) is Lit else s
        # CortexJS represents the boolean literals as the bare symbols
        # "True" and "False" (as opposed to native JSON `true`/`false`,
        # which already arrive here as Python bool, and so are returned by
        # the check above). Resolve them to
        # actual booleans unconditionally, the same way numeric literals
        # are resolved above, so they can't be shadowed by a same-named
        # solver parameter or local variable.
        if s == "True" or s == "False":
            return s == "True"
        # `c` is passed through by reference, not copied, here or at any
        # of the call sites below - almost every construct only reads
        # it. The few constructs that introduce new bindings (Constants,
        # Reduce's legacy accumulator form, TrapezoidalIntegrate) are
        # responsible for making their own `c = dict(c)` copy before
        # writing into it, the same way `_apply_fn` already does for
        # `Function` - so a written binding is visible to whatever that
        # construct evaluates internally, but never leaks back into the
        # caller's scope once the construct returns.
        c = args[0] if args else {}
        if isinstance(s, list):
            if not s:
                # Empty equation given - []
                return None
            if type(s[0]) is not Lit and s[0] in constructs:
                if s[0] in blacklist:
                    raise MathJSONException(
                        PermissionError(
                            f"'{s[0]}' has been disabled in this solver instance."
                        ),
                        unmark(s),
                        mathjson_construct=str(s[0]),
                    )
                try:
                    return constructs[s[0]](f, c, solver_parameters, s)

                # except RecursionError:
                #     return s[0]
                # except Exception as e:
                except TypeError as e:
                    raise MathJSONException(
                        e, unmark(s), mathjson_construct=str(s[0])
                    ) from e
                except ValueError as e:
                    raise MathJSONException(
                        e, unmark(s), mathjson_construct=str(s[0])
                    ) from e
                except IndexError as e:
                    raise MathJSONException(
                        e, unmark(s), mathjson_construct=str(s[0])
                    ) from e
                except ZeroDivisionError as e:
                    raise MathJSONException(
                        e, unmark(s), mathjson_construct=str(s[0])
                    ) from e
            else:
                # raise MathJSONException(
                #     NotImplementedError(f"'{s[0]}' is not supported"), s
                # )
                return unmark(s)
        elif s in c:
            # Local scope (Constants, Reduce accumulator/current/index,
            # Function parameters, ...) shadows top-level solver parameters
            # of the same name, matching normal lexical scoping.
            return c[s]
        elif s in solver_parameters:
            value = solver_parameters[s]
            try:
                return f(mark(value), c)
            except RecursionError:
                return unmark(value)
        else:
            # raise KeyError(f"Parameter '{s}' is not defined")
            return str.__str__(s)

    def solve(s, *args):
        if legacy_v1:
            s = translate_v1_mathjson(s)
        return unmark(f(mark(s), *args))

    return solve


def extract_variables(
    s: MathJSONExpression,
    li: set[str] | None = None,
    ignore_list: set[str] | None = None,
) -> set[str]:
    """Return free variable names, excluding bindings local to each expression.

    The optional initial result and ignored names are copied, so callers can
    reuse either set across independent expressions.
    """
    result = set(li or ())

    def variable_names(bindings: list[MathJSONExpression]) -> set[str]:
        return {
            binding[1]
            for binding in bindings
            if isinstance(binding, list)
            and len(binding) == 2
            and binding[0] == "Variable"
            and isinstance(binding[1], str)
        }

    def visit(expr: MathJSONExpression, bound: set[str]) -> None:
        if isinstance(expr, str):
            if (
                expr not in bound
                and expr not in constructs
                and expr not in ("True", "False")
            ):
                result.add(expr)
            return
        if not isinstance(expr, list) or not expr:
            return
        head = expr[0]
        # Unknown constructs and these structural operations treat their
        # arguments as data rather than evaluating them.
        if not isinstance(head, str) or head not in constructs:
            return
        if head in ("Head", "Tail", "Hold", "IsSame", "Same"):
            return
        if head == "Constants":
            local = bound.copy()
            for binding in expr[1:-1]:
                if isinstance(binding, list) and len(binding) == 2:
                    # The initializer sees earlier bindings but not this one.
                    visit(binding[1], local)
                    if isinstance(binding[0], str):
                        local.add(binding[0])
            visit(expr[-1], local)
        elif head == "Function":
            params = {p for p in expr[2:] if isinstance(p, str)}
            if not params:
                params = {"_", *(f"_{i}" for i in range(1, 10))}
            if len(expr) > 1:
                visit(expr[1], bound | params)
        elif head == "Reduce" and len(expr) == 7:
            # Only the body of the legacy form binds accumulator, item and index.
            visit(expr[1], bound)
            visit(expr[2], bound)
            visit(expr[3], bound | variable_names(expr[4:]))
        elif head == "TrapezoidalIntegrate" and len(expr) == 6:
            for arg in expr[2:5]:
                visit(arg, bound)
            visit(expr[1], bound | variable_names(expr[5:]))
        elif head == "If" and len(expr) > 1 and isinstance(expr[1], list) and not (
            expr[1] and isinstance(expr[1][0], str) and expr[1][0] in constructs
        ):
            # Python pair form. The CortexJS flat form uses ordinary recursion.
            for pair in expr[1:-1]:
                if isinstance(pair, list):
                    for part in pair:
                        visit(part, bound)
            visit(expr[-1], bound)
        else:
            for arg in expr[1:]:
                visit(arg, bound)

    visit(s, set(ignore_list or ()))
    return result
