"""
Date/time constructs.
"""

import datetime
from ._common import (
    _try_parse_datetime,
)


def Strptime(f, c, solver_parameters, s):
    datetime_str = f(s[1], c)
    parameters = f(s[2], c)
    return datetime.datetime.strptime(datetime_str, parameters).isoformat()


def Strftime(f, c, solver_parameters, s):
    dt = _try_parse_datetime(f(s[1], c))
    if not isinstance(dt, (datetime.datetime, datetime.date)):
        raise ValueError(f"Strftime: could not parse input as datetime: {dt!r}")
    parameters = f(s[2], c)
    return dt.strftime(parameters)


def Now(f, c, solver_parameters, s):
    return datetime.datetime.now().isoformat()


def Today(f, c, solver_parameters, s):
    return datetime.date.today().isoformat()


def TimeDeltaDays(f, c, solver_parameters, s):
    return datetime.timedelta(days=f(s[1], c))


def TimeDeltaMinutes(f, c, solver_parameters, s):
    return datetime.timedelta(minutes=f(s[1], c))


def TimeDeltaHours(f, c, solver_parameters, s):
    return datetime.timedelta(hours=f(s[1], c))


def TimeDeltaWeeks(f, c, solver_parameters, s):
    return datetime.timedelta(weeks=f(s[1], c))


def _to_datetime(value, name):
    dt = _try_parse_datetime(value)
    if isinstance(dt, datetime.datetime):
        return dt
    if isinstance(dt, datetime.date):
        return datetime.datetime(dt.year, dt.month, dt.day)
    raise ValueError(f"{name}: could not parse input as datetime: {value!r}")


def _datediff_seconds(f, c, s, name):
    start = _to_datetime(f(s[1], c), name)
    end = _to_datetime(f(s[2], c), name)
    try:
        return (end - start).total_seconds()
    except TypeError:
        raise ValueError(
            f"{name}: cannot mix timezone-aware and timezone-naive datetimes"
        )


def _whole_if_integral(x):
    return int(x) if float(x).is_integer() else x


def DateDiffSeconds(f, c, solver_parameters, s):
    return _whole_if_integral(_datediff_seconds(f, c, s, "DateDiffSeconds"))


def DateDiffMinutes(f, c, solver_parameters, s):
    return _whole_if_integral(_datediff_seconds(f, c, s, "DateDiffMinutes") / 60)


def DateDiffHours(f, c, solver_parameters, s):
    return _whole_if_integral(_datediff_seconds(f, c, s, "DateDiffHours") / 3600)


def DateDiffDays(f, c, solver_parameters, s):
    return _whole_if_integral(_datediff_seconds(f, c, s, "DateDiffDays") / 86400)


def DateDiffYears(f, c, solver_parameters, s):
    """Number of complete calendar years from s[1] to s[2] (negative if reversed)."""
    start = _to_datetime(f(s[1], c), "DateDiffYears")
    end = _to_datetime(f(s[2], c), "DateDiffYears")
    if (start.tzinfo is None) != (end.tzinfo is None):
        raise ValueError(
            "DateDiffYears: cannot mix timezone-aware and timezone-naive datetimes"
        )
    sign = 1
    if end < start:
        start, end = end, start
        sign = -1

    def anniversary_key(dt):
        return (dt.month, dt.day, dt.hour, dt.minute, dt.second, dt.microsecond)

    years = end.year - start.year
    if anniversary_key(end) < anniversary_key(start):
        years -= 1
    return sign * years
