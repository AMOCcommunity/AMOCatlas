"""Old public names kept until :data:`REMOVED_IN`, in one table; each warns when used."""

import importlib
import warnings
from collections.abc import Callable
from typing import Any

#: The release that removes every name in :data:`RENAMED`.
REMOVED_IN = "0.8.0"

#: Old dotted name -> the dotted name to use instead.
RENAMED: dict[str, str] = {
    "amocatlas.standardise.standardise_data": "amocatlas.standard.to_standard",
    "amocatlas.standardise.standardize_time_coordinate": "amocatlas.standard.to_standard_time",
    "amocatlas.standardise.standardize_longitude_coordinate": "amocatlas.standard.to_standard_longitude",
    "amocatlas.standardise.standardize_latitude_coordinate": "amocatlas.standard.to_standard_latitude",
    "amocatlas.standardise.standardize_depth_coordinate": "amocatlas.standard.to_standard_depth",
    "amocatlas.standardise.standardize_sigma0_coordinate": "amocatlas.standard.to_standard_sigma0",
    "amocatlas.standardise.standardize_units": "amocatlas.utilities.to_standard_units",
    "amocatlas.standardise.normalize_and_add_vocabulary": "amocatlas.standard.to_vocabulary_terms",
    "amocatlas.standardise.clean_metadata": "amocatlas.standard.clean_metadata",
    "amocatlas.standardise.get_dynamic_version": "amocatlas.standard.get_dynamic_version",
    "amocatlas.standardise.merge_metadata_aliases": "amocatlas.standard.merge_metadata_aliases",
    "amocatlas.standardise.reorder_metadata": "amocatlas.standard.reorder_metadata",
    "amocatlas.standardise.resolve_metadata_conflict": "amocatlas.standard.resolve_metadata_conflict",
    "amocatlas.utilities.standardize_dataset_units": "amocatlas.utilities.to_standard_units",
    "amocatlas.utilities.apply_unit_standardization_after_metadata": "amocatlas.utilities.to_standard_units",
    "amocatlas.utilities.normalize_whitespace": "amocatlas.utilities.collapse_whitespace",
    "amocatlas.utilities.sanitize_variable_name": "amocatlas.utilities.canonical_variable_name",
    "amocatlas.defaults.PLATFORM_NORMALIZATIONS": "amocatlas.defaults.PLATFORM_VOCABULARIES",
    "amocatlas.read.SUPPORTED_STANDARDIZATION": "amocatlas.read.STANDARD_DATASOURCES",
    "amocatlas.report.analyze_dataset": "amocatlas.report.dataset_report",
    "amocatlas.report.analyze_standardized_dataset": "amocatlas.report.standard_dataset_report",
    "amocatlas.report.StandardizedDatasetReport": "amocatlas.report.StandardDatasetReport",
    "amocatlas.vocabulary.inventory.summarize": "amocatlas.vocabulary.inventory.inventory_text",
}


def renamed_getattr(module_name: str) -> Callable[[str], Any]:
    """Return a module ``__getattr__`` that serves the old names of one module.

    Parameters
    ----------
    module_name : str
        Dotted name of the module that held the old names (its ``__name__``).

    Returns
    -------
    Callable[[str], Any]
        Function that looks an old name up in :data:`RENAMED`, warns, and returns
        the object now used. It raises ``AttributeError`` for any other name.

    """

    def __getattr__(name: str) -> Any:  # noqa: ANN401  # any public object of the module
        old = f"{module_name}.{name}"
        if old not in RENAMED:
            raise AttributeError(f"module {module_name!r} has no attribute {name!r}")
        new_module, _, new_name = RENAMED[old].rpartition(".")
        warnings.warn(
            f"{old} is deprecated and is removed in {REMOVED_IN}; use {RENAMED[old]}.",
            DeprecationWarning,
            stacklevel=2,
        )
        return getattr(importlib.import_module(new_module), new_name)

    return __getattr__
