"""Old name of :mod:`amocatlas.standard`; each function used from here warns."""

from ._deprecated import renamed_getattr

__getattr__ = renamed_getattr(__name__)
