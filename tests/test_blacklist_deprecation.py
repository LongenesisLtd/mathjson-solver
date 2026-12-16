import os
import sys
import warnings

import pytest

sys.path.append(os.path.join(os.path.dirname(__file__), "../src/"))

from mathjson_solver import create_solver


@pytest.mark.parametrize("blacklist", [["PowerSet"], []])
def test_passing_blacklist_warns_at_the_call_site(blacklist):
    with pytest.warns(DeprecationWarning, match="'blacklist' is deprecated") as record:
        create_solver({}, blacklist=blacklist)
    assert record[0].filename == __file__


@pytest.mark.parametrize("options", [{}, {"blacklist": None}, {"legacy_v1": True}])
def test_no_warning_without_blacklist(options):
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert create_solver({}, **options)(["Add", 1, 2]) == 3


def test_blacklist_still_works_while_deprecated():
    with pytest.warns(DeprecationWarning):
        solver = create_solver({}, blacklist=["Add"])
    with pytest.raises(Exception, match="has been disabled"):
        solver(["Add", 1, 2])
