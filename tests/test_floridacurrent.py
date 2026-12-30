"""Tests for the Florida Current cable transport reader (NOAA AOML).

The fast tests read five of NOAA's files, unchanged, from ``tests/data/floridacurrent``.
The slow test downloads the whole record.
"""

import shutil
from pathlib import Path

import numpy as np
import pytest

from amocatlas import read
from amocatlas.data_sources import floridacurrent
from amocatlas.utilities import validate_array_yaml

NOAA_FILES = Path(__file__).parent / "data" / "floridacurrent"


@pytest.fixture()
def noaa_server(monkeypatch, tmp_path):
    """Serve a folder of NOAA files in place of the FTP server."""
    server = tmp_path / "server"
    shutil.copytree(NOAA_FILES, server)

    def copy_file(url, folder):
        Path(folder).mkdir(parents=True, exist_ok=True)
        shutil.copy(server / Path(url).name, folder)

    monkeypatch.setattr(
        floridacurrent.utilities,
        "list_ftp_folder",
        lambda _url: [path.name for path in server.iterdir()],
    )
    monkeypatch.setattr(floridacurrent.utilities, "download_file", copy_file)
    return server


def test_floridacurrent_metadata_valid():
    validate_array_yaml("floridacurrent")


def test_transport_and_flag_as_in_the_files():
    ds = read.floridacurrent(source=NOAA_FILES)

    assert set(ds.data_vars) == {"TRANS_FC", "TRANS_FC_FLAG"}
    assert ds["TRANS_FC"].attrs["units"] == "sverdrup"
    assert ds.indexes["TIME"].is_unique
    assert ds.indexes["TIME"].is_monotonic_increasing

    # No flag before 2000, and none on the first 152 days of 2000.
    assert ds["TRANS_FC"].sel(TIME="1998-01-01T12:00") == 29.4
    assert ds["TRANS_FC_FLAG"].sel(TIME="1998").isnull().all()
    assert ds["TRANS_FC_FLAG"].sel(TIME="2000").isnull().sum() == 152
    # Transport from pressure differences is kept, with flag 3.
    pressure_day = ds.sel(TIME="2023-12-31T12:00")
    assert pressure_day["TRANS_FC"] == 30.9
    assert pressure_day["TRANS_FC_FLAG"] == 3
    # Days without data are missing in the transport.
    assert ds["TRANS_FC"].where(ds["TRANS_FC_FLAG"] == 2).isnull().all()


def test_current_year_from_daily_updated_file():
    """The yearly file for 2026 stops on 13 January without values."""
    ds = read.floridacurrent(source=NOAA_FILES)

    assert ds.sizes["TIME"] == 365 + 366 + 365 + 358
    assert ds["TIME"].values[-1] == np.datetime64("2026-12-24T12:00")
    assert ds["TRANS_FC"].values[-1] == 36.9
    assert "fc_cable_transport_2026.txt" in ds.attrs["source_files"]
    assert "FC_cable_transport_2026_v3.dat" not in ds.attrs["source_files"]


def test_complete_yearly_file_replaces_daily_updated_file(tmp_path):
    shutil.copy(NOAA_FILES / "FC_cable_transport_2023_v3.dat", tmp_path)
    shutil.copy(
        NOAA_FILES / "fc_cable_transport_2026.txt",
        tmp_path / "fc_cable_transport_2023.txt",
    )
    _df, files_used = floridacurrent.join_yearly_files(tmp_path)
    assert files_used == ["FC_cable_transport_2023_v3.dat"]


def test_new_year_file_without_values_yet(tmp_path):
    shutil.copy(NOAA_FILES / "FC_cable_transport_2023_v3.dat", tmp_path)
    lines = (NOAA_FILES / "fc_cable_transport_2026.txt").read_text().splitlines()
    header = [line for line in lines if line.startswith("%")]
    (tmp_path / "fc_cable_transport_2024.txt").write_text("\n".join(header) + "\n")

    ds = read.floridacurrent(source=tmp_path)
    assert ds["TIME"].values[-1] == np.datetime64("2023-12-31T12:00")


def test_newest_version_is_selected():
    file_names = [
        "FC_cable_transport_2008_v3.dat",
        "FC_cable_transport_2008_v10.dat",
        "FC_cable_transport_2008.dat",
        "FC_cable_transport_1998.dat",
        "FC_cable_transport_1998.dat.provenance.json",
        "raw_transport_data",
    ]
    assert floridacurrent.select_yearly_files(file_names) == {
        1998: ["FC_cable_transport_1998.dat"],
        2008: ["FC_cable_transport_2008_v10.dat"],
    }


def test_redownload_updates_the_record(noaa_server, tmp_path):
    first = read.floridacurrent(data_dir=tmp_path)
    running_file = noaa_server / "fc_cable_transport_2026.txt"
    with running_file.open("a") as f:
        f.write("     2026    12      25        35.0       0 \n")

    cached = read.floridacurrent(data_dir=tmp_path)
    updated = read.floridacurrent(data_dir=tmp_path, redownload=True)
    assert cached.sizes["TIME"] == first.sizes["TIME"]
    assert updated.sizes["TIME"] == first.sizes["TIME"] + 1
    assert updated["TRANS_FC"].values[-1] == 35.0


def test_failed_download_keeps_the_earlier_copy(noaa_server, tmp_path, monkeypatch):
    first = read.floridacurrent(data_dir=tmp_path)

    def fail(url, folder):
        raise ConnectionResetError("connection lost")

    monkeypatch.setattr(floridacurrent.utilities, "download_file", fail)
    with pytest.raises(FileNotFoundError, match="connection lost"):
        read.floridacurrent(data_dir=tmp_path, redownload=True)
    cached = read.floridacurrent(data_dir=tmp_path)
    assert cached.sizes["TIME"] == first.sizes["TIME"]


def test_wrong_source_or_file_name(tmp_path):
    with pytest.raises(FileNotFoundError, match="Local folder not found"):
        read.floridacurrent(source=tmp_path / "missing")
    with pytest.raises(FileNotFoundError, match="No FC_cable_transport files"):
        read.floridacurrent(source=tmp_path)
    with pytest.raises(ValueError, match="file_list must be"):
        floridacurrent.read_floridacurrent(None, "FC_cable_transport_1998.dat")


@pytest.mark.slow
def test_download_whole_record(tmp_path):
    ds = read.floridacurrent(data_dir=tmp_path)

    assert ds["TIME"].values[0] == np.datetime64("1982-01-01T12:00")
    assert ds["TIME"].values[-1] >= np.datetime64("2026-12-24T12:00")
    assert ds["TRANS_FC"].sel(TIME="2024").notnull().all()
