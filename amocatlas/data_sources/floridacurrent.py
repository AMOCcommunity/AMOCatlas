"""Florida Current cable transport reader for AMOCatlas.

Reads the daily volume transport of the Florida Current from 1982 to the present,
distributed by NOAA's Western Boundary Time Series project. The transports are estimated
from the voltage on a submarine cable between Florida and Grand Bahama Island. On some
days without cable data since 2013, and from November 2023 to the end of 2025, NOAA gives
the transport from bottom pressure on both sides of the strait, with quality flag 3.

NOAA publishes one text file per year, plus a file for the current year that is updated
daily. The files are joined into one dataset.
"""

import ftplib
import re
import shutil
from pathlib import Path

import pandas as pd
import xarray as xr

from amocatlas import logger, utilities
from amocatlas.logger import log_info
from amocatlas.reader_utils import ReaderUtils
from amocatlas.utilities import apply_defaults

log = logger.log

DATASOURCE_ID = "floridacurrent"

FLORIDACURRENT_DEFAULT_SOURCE = "ftp://ftp.aoml.noaa.gov/phod/pub/cable/"
# One name for the joined record; the yearly files on the server are found by pattern.
FLORIDACURRENT_DEFAULT_FILES = ["FC_cable_transport"]

FLORIDACURRENT_METADATA = {
    "project": "Western Boundary Time Series",
    "weblink": "https://www.aoml.noaa.gov/phod/floridacurrent/data_access.php",
    "comment": "Dataset accessed and processed via http://github.com/AMOCcommunity/amocatlas",
}

FLORIDACURRENT_FILE_METADATA = {
    "FC_cable_transport": {
        "data_product": "Daily volume transport of the Florida Current",
    }
}

# FC_cable_transport_1998.dat, FC_cable_transport_2008_v3.dat, fc_cable_transport_2026.txt
YEARLY_FILE_PATTERN = re.compile(
    r"fc_cable_transport_(?P<year>\d{4})(_v(?P<version>\d+))?\.(?P<suffix>dat|txt)",
    re.IGNORECASE,
)


def select_yearly_files(file_names: list[str]) -> dict[int, list[str]]:
    """Select the files to read for each year from a list of names.

    Parameters
    ----------
    file_names : list of str
        File names in the NOAA folder or in a local copy of it. Other names are ignored.

    Returns
    -------
    dict of int to list of str
        For each year, in order, the ``.dat`` file with the highest version and then the
        daily updated ``.txt`` file, where they exist.

    """
    newest: dict[tuple[int, str], tuple[int, str]] = {}
    for file_name in file_names:
        match = YEARLY_FILE_PATTERN.fullmatch(file_name)
        if match:
            key = (int(match["year"]), match["suffix"].lower())
            candidate = (int(match["version"] or 1), file_name)
            newest[key] = max(newest.get(key, candidate), candidate)

    yearly_files: dict[int, list[str]] = {}
    for (year, _suffix), (_version, file_name) in sorted(newest.items()):
        yearly_files.setdefault(year, []).append(file_name)
    return yearly_files


def read_yearly_file(file_path: Path) -> pd.DataFrame:
    """Read one yearly file of daily transports.

    Parameters
    ----------
    file_path : Path
        Path to the text file.

    Returns
    -------
    pd.DataFrame
        Columns ``transport`` (Sv) and ``flag``, indexed by ``time`` at 12:00 UTC on each
        day. The flag is missing where NOAA gives none, as in the files before 2000.

    """
    df = pd.read_csv(
        file_path,
        sep=r"\s+",
        comment="%",
        names=["year", "month", "day", "transport", "flag"],
    )
    # NOAA averages each day around noon GMT.
    time = pd.to_datetime(df[["year", "month", "day"]]) + pd.Timedelta(hours=12)
    return df[["transport", "flag"]].astype(float).set_index(time.rename("time"))


def join_yearly_files(folder: Path) -> tuple[pd.DataFrame, list[str]]:
    """Join the yearly files in a folder into one record.

    For a year with two files, the ``.dat`` file is used if it reaches 31 December, and
    the daily updated ``.txt`` file otherwise.

    Parameters
    ----------
    folder : Path
        Folder with the NOAA files.

    Returns
    -------
    df : pd.DataFrame
        The joined record, as returned by `read_yearly_file`.
    files_used : list of str
        Names of the files it was read from.

    Raises
    ------
    FileNotFoundError
        If the folder has no Florida Current files.

    """
    yearly_files = select_yearly_files([path.name for path in folder.iterdir()])
    if not yearly_files:
        raise FileNotFoundError(f"No FC_cable_transport files found in {folder}")

    yearly_records = []
    files_used = []
    for year, file_names in yearly_files.items():
        for file_name in file_names:
            df = read_yearly_file(folder / file_name)
            if df.index.max() >= pd.Timestamp(year, 12, 31):
                break
        yearly_records.append(df)
        files_used.append(file_name)
    return pd.concat(yearly_records), files_used


def download_yearly_files(source: str, folder: Path) -> None:
    """Download the newest version of each yearly file, replacing an earlier copy.

    The files go to a temporary folder first, so that an interrupted download leaves the
    earlier copy as it was.

    Parameters
    ----------
    source : str
        FTP address of the NOAA folder.
    folder : Path
        Local folder for the files.

    Raises
    ------
    FileNotFoundError
        If the server cannot be reached or a file cannot be downloaded.

    """
    part_folder = folder.with_name(folder.name + ".part")
    shutil.rmtree(part_folder, ignore_errors=True)
    try:
        yearly_files = select_yearly_files(utilities.list_ftp_folder(source))
        for file_names in yearly_files.values():
            for file_name in file_names:
                utilities.download_file(
                    f"{source.rstrip('/')}/{file_name}", part_folder
                )
    except ftplib.all_errors as e:
        raise FileNotFoundError(f"Failed to download {source}: {e}") from e
    if not yearly_files:
        raise FileNotFoundError(f"No FC_cable_transport files found in {source}")
    shutil.rmtree(folder, ignore_errors=True)
    part_folder.rename(folder)


@apply_defaults(FLORIDACURRENT_DEFAULT_SOURCE, FLORIDACURRENT_DEFAULT_FILES)
def read_floridacurrent(
    source: str | Path | None,
    file_list: str | list[str],
    transport_only: bool = True,  # noqa: ARG001  # same arguments as the other readers
    data_dir: str | Path | None = None,
    redownload: bool = False,
    track_added_attrs: bool = False,
) -> list[xr.Dataset]:
    """Load the Florida Current cable transports from NOAA or a local folder.

    Parameters
    ----------
    source : str, optional
        FTP address of the NOAA folder, or path to a local folder with its files.
    file_list : str or list of str, optional
        Only ``"FC_cable_transport"``, the name of the joined record.
    transport_only : bool, optional
        Has no effect; the record has transports only.
    data_dir : str, Path or None, optional
        Local data directory. The yearly files are kept in its subfolder
        ``FC_cable_transport``.
    redownload : bool, optional
        If True, download all yearly files again. This updates the record.
    track_added_attrs : bool, optional
        If True, track which attributes were added during metadata enrichment.

    Returns
    -------
    list of xr.Dataset
        List with one dataset: daily ``transport`` (Sv) and NOAA's quality ``flag``.

    Raises
    ------
    ValueError
        If `file_list` names anything else than ``"FC_cable_transport"``.
    FileNotFoundError
        If the files cannot be downloaded or do not exist locally.

    """
    log_info("Starting to read Florida Current dataset")

    if isinstance(file_list, str):
        file_list = [file_list]
    if file_list != FLORIDACURRENT_DEFAULT_FILES:
        raise ValueError(
            f"file_list must be {FLORIDACURRENT_DEFAULT_FILES}, got {file_list}"
        )
    file = file_list[0]

    global_metadata, yaml_file_metadata = ReaderUtils.load_array_metadata_with_fallback(
        DATASOURCE_ID, FLORIDACURRENT_METADATA
    )
    ReaderUtils.print_loading_info(
        file_list, DATASOURCE_ID, FLORIDACURRENT_FILE_METADATA
    )

    if utilities.is_valid_url(source):
        folder = ReaderUtils.setup_data_directory(data_dir) / file
        if redownload or not folder.exists():
            download_yearly_files(source, folder)
    else:
        folder = Path(source)
        if not folder.is_dir():
            raise FileNotFoundError(f"Local folder not found: {folder}")

    df, files_used = join_yearly_files(folder)
    ds = df.to_xarray()
    ds.attrs["source_files"] = ", ".join(files_used)

    result = ReaderUtils.attach_metadata_with_tracking(
        ds,
        file,
        folder,
        global_metadata,
        yaml_file_metadata,
        FLORIDACURRENT_FILE_METADATA,
        DATASOURCE_ID,
        track_added_attrs=track_added_attrs,
    )
    log_info("Read %d Florida Current files", len(files_used))

    if track_added_attrs:
        ds, attr_changes = result
        return [ds], [attr_changes]
    return [result]
