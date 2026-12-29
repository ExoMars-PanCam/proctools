from pathlib import Path
from typing import Union

import numpy as np
from pds4_tools.reader.general_objects import StructureList
from pds4_tools.reader.table_objects import TableStructure


class MultiData:
    """Access the data of a PDS4 structure by its formatted identifier.

    Each lookup returns ``structures[fmt.format(key)].data``. Use the default
    format to look up a structure by its full identifier.

    Example:
        Given a PDS4 ``StructureList`` named ``structures`` containing flat frames
        named ``DATA_00``, ``DATA_01``, and so on, read a frame by number::

            from proctools.products.adapters import MultiData

            frames = MultiData(structures, fmt="DATA_{:02d}")
            frame = frames[3]  # Equivalent to structures["DATA_03"].data
    """

    def __init__(self, structures: StructureList, fmt: str = "{}"):
        self.sl = structures
        self.fmt = fmt

    def __getitem__(self, struct):
        return self.sl[self.fmt.format(struct)].data


class KeyTable:
    """Select rows from a PDS4 table by the value of a field.

    Index the adapter with a value of the same type as the key field.
    The result is the matching row selection, including all columns.

    Example:
        Given a PDS4 ``StructureList`` named ``structures`` with a ``TABLE`` whose
        ``filter`` column contains the string ``"RED"``, select the red filter data::

            from proctools.products.adapters import KeyTable

            by_filter = KeyTable(structures["TABLE"], key_field="filter")
            rows = by_filter["RED"]
    """

    def __init__(self, table: TableStructure, key_field: str):
        self.ts = table
        self.key_field = key_field

    def __getitem__(self, key: Union[int, str]):
        # This is using numpy, which looks a bit odd on first glance,
        # since it's filtering dict-like objects. This approach
        # is much faster than a list comprehension for large
        # arrays, and only a little slower for small ones.
        match = self.ts[np.where(self.ts[self.key_field] == key)]
        if not match:
            table_id = (
                self.ts.meta_data["local_identifier"]
                if self.ts.meta_data is not None
                else "<UNKNOWN>"
            )
            filename = (
                Path(self.ts.parent_filename).name
                if self.ts.parent_filename is not None
                else "<UNKNOWN>"
            )
            lid = getattr(
                self.ts.full_label.find(".//pds:logical_identifier"),
                "text",
                "<UNKNOWN>",
            )
            raise KeyError(
                f"key '{key}' not found in"
                f" field '{self.key_field}' of"
                f" table '{table_id}' in"
                f" file '{filename}' of"
                f" product '{lid}'"
            )
        return match
