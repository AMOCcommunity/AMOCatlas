"""Old public names: each warns and gives the object that replaced it."""

import importlib
import subprocess
import sys

import pandas as pd
import pytest
import xarray as xr

from amocatlas import _deprecated
from amocatlas.report import ReportUtils


@pytest.mark.parametrize(("old", "new"), _deprecated.RENAMED.items())
def test_old_name_warns_and_returns_the_new_object(old, new):
    old_module, _, old_name = old.rpartition(".")
    new_module, _, new_name = new.rpartition(".")
    with pytest.warns(DeprecationWarning, match=_deprecated.REMOVED_IN):
        found = getattr(importlib.import_module(old_module), old_name)
    assert found is getattr(importlib.import_module(new_module), new_name)


def test_unknown_name_raises_attribute_error():
    from amocatlas import standardise

    with pytest.raises(AttributeError, match="standardise_rapid"):
        _ = standardise.standardise_rapid


def test_old_temporal_coverage_warns_and_gives_the_same_result():
    ds = xr.Dataset(coords={"TIME": pd.date_range("2020-01-01", periods=5, freq="D")})
    with pytest.warns(DeprecationWarning, match=_deprecated.REMOVED_IN):
        old = ReportUtils.analyze_temporal_coverage(ds)
    assert old == ReportUtils.temporal_coverage(ds)


def test_import_alone_does_not_warn():
    code = "import amocatlas; from amocatlas import standardise"
    subprocess.run(
        [sys.executable, "-W", "error:amocatlas:DeprecationWarning", "-c", code],
        check=True,
    )
