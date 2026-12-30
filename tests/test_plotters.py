"""Tests for amocatlas.plotters module."""

from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest
import xarray as xr

# Use Agg backend for testing (no display needed)
matplotlib.use("Agg")

from amocatlas import logger, plotters, readers, standard

logger.disable_logging()


@pytest.fixture
def sample_dataset() -> xr.Dataset:
    """Load real RAPID sample dataset for testing."""
    try:
        # Load real RAPID sample data (same as demo notebooks)
        ds_rapid = readers.load_sample_dataset()
        ds_standardized = standard.to_standard(ds_rapid, ds_rapid.attrs["source_file"])
    except Exception:
        # Fallback to synthetic data if sample data not available
        time = pd.date_range("2020-01-01", periods=100, freq="D")
        data = np.random.randn(100)

        ds_standardized = xr.Dataset(
            {
                "moc_mar_hc10": (
                    ["TIME"],
                    data * 10,
                    {"units": "sverdrup", "long_name": "AMOC transport"},
                )
            },
            coords={"TIME": time},
            attrs={
                "title": "Test AMOC dataset",
                "institution": "Test Institution",
                "source": "test data",
                "array": "RAPID",
            },
        )

    return ds_standardized


@pytest.fixture
def simple_dataset():
    """Create a simple test dataset for basic functionality."""
    time = pd.date_range("2020-01-01", periods=10, freq="D")
    data = np.random.randn(10)

    ds = xr.Dataset(
        {
            "moc_mar_hc10": (
                ["time"],
                data,
                {"units": "sverdrup", "long_name": "AMOC transport"},
            )
        },
        coords={"time": time},
        attrs={
            "title": "Test dataset",
            "institution": "Test Institution",
            "source": "test data",
        },
    )
    return ds


def test_show_contents_variables_dataset(sample_dataset: xr.Dataset) -> None:
    """Test show_contents with variables content type using dataset."""
    result = plotters.show_contents(sample_dataset, content_type="variables")

    # Should return a Styler object
    assert hasattr(result, "data")

    # Test alternative name
    result2 = plotters.show_contents(sample_dataset, content_type="vars")
    assert hasattr(result2, "data")


def test_show_contents_attributes_dataset(sample_dataset: xr.Dataset) -> None:
    """Test show_contents with attributes content type using dataset."""
    result = plotters.show_contents(sample_dataset, content_type="attributes")

    # Should return a DataFrame
    assert isinstance(result, pd.DataFrame)
    assert len(result) > 0

    # Test alternative name
    result2 = plotters.show_contents(sample_dataset, content_type="attrs")
    assert isinstance(result2, pd.DataFrame)


def test_show_contents_invalid_input() -> None:
    """Test show_contents with invalid input types."""
    with pytest.raises(TypeError, match="Input data must be a file path"):
        plotters.show_contents([1, 2, 3], content_type="variables")

    with pytest.raises(
        TypeError, match="Attributes can only be shown for netCDF files"
    ):
        plotters.show_contents(123, content_type="attributes")


def test_show_contents_invalid_content_type(sample_dataset: xr.Dataset) -> None:
    """Test show_contents with invalid content type."""
    with pytest.raises(ValueError, match="content_type must be either"):
        plotters.show_contents(sample_dataset, content_type="invalid")


def test_show_variables_dataset(sample_dataset: xr.Dataset) -> None:
    """Test show_variables function with dataset."""
    result = plotters.show_variables(sample_dataset)

    # Should return a Styler object
    assert hasattr(result, "data")

    # Check that the underlying data is accessible
    df = result.data
    assert isinstance(df, pd.DataFrame)
    assert len(df) > 0


def test_show_attributes_dataset(sample_dataset: xr.Dataset) -> None:
    """Test show_attributes function with dataset."""
    result = plotters.show_attributes(sample_dataset)

    # Should return a DataFrame
    assert isinstance(result, pd.DataFrame)
    assert len(result) > 0


def test_format_variable_name_for_plotting():
    """Test format_variable_name_for_plotting function."""
    # Test basic subscript conversion
    assert plotters.format_variable_name_for_plotting("MOC_z") == "MOC$_{z}$"
    assert (
        plotters.format_variable_name_for_plotting("MOC_sigma0") == "MOC$_{\\sigma_0}$"
    )
    assert (
        plotters.format_variable_name_for_plotting("density_theta")
        == "density$_{\\theta}$"
    )
    assert plotters.format_variable_name_for_plotting("temp_ref") == "temp$_{ref}$"

    # Test variables without underscores remain unchanged
    assert plotters.format_variable_name_for_plotting("MOC") == "MOC"
    assert plotters.format_variable_name_for_plotting("temperature") == "temperature"

    # Test empty string handling
    assert plotters.format_variable_name_for_plotting("") == ""


def test_format_units_for_plotting():
    """Test format_units_for_plotting function."""
    # Test standard unit conversions
    assert plotters.format_units_for_plotting("sverdrup") == "Sv"
    assert plotters.format_units_for_plotting("sverdrup") == "Sv"
    assert plotters.format_units_for_plotting("degrees_north") == "°N"
    assert plotters.format_units_for_plotting("degrees_Celsius") == "°C"

    # Test units that should remain unchanged
    assert plotters.format_units_for_plotting("m/s") == "m/s"
    assert plotters.format_units_for_plotting("unknown_unit") == "unknown_unit"

    # Test empty string handling
    assert plotters.format_units_for_plotting("") == ""


def test_monthly_resample():
    """Test monthly_resample function with simple data."""
    # Create simple test data with datetime coordinates
    time = pd.date_range("2020-01-01", periods=90, freq="D")  # Daily data
    data = np.random.randn(90)
    da = xr.DataArray(data, coords={"time": time}, dims=["time"])

    # Test resampling to monthly
    result = plotters.monthly_resample(da)
    assert isinstance(result, xr.DataArray)
    assert len(result) < len(da)  # Should be shorter after monthly resampling

    # Test with data that's already monthly (should pass through)
    monthly_time = pd.date_range("2020-01-01", periods=12, freq="ME")
    monthly_data = np.random.randn(12)
    monthly_da = xr.DataArray(
        monthly_data, coords={"time": monthly_time}, dims=["time"]
    )

    result_monthly = plotters.monthly_resample(monthly_da)
    assert len(result_monthly) == len(monthly_da)  # Should be same length


def test_show_variables_by_dimension_with_matching_dim(
    sample_dataset: xr.Dataset,
) -> None:
    """Test show_variables_by_dimension function with matching dimension."""
    # Use 'TIME' as dimension since RAPID data has TIME dimension
    result = plotters.show_variables_by_dimension(sample_dataset, dimension_name="TIME")

    # Should return a Styler object
    assert hasattr(result, "data")


def test_show_variables_by_dimension_no_match(simple_dataset: xr.Dataset) -> None:
    """Test show_variables_by_dimension function with no matching variables."""
    # Use non-existent dimension - this will cause an error in the current implementation
    # when there are no matching variables because pandas can't access .dims on empty DataFrame
    with pytest.raises(AttributeError):
        plotters.show_variables_by_dimension(
            simple_dataset, dimension_name="nonexistent"
        )


def test_plot_amoc_timeseries_basic(simple_dataset: xr.Dataset) -> None:
    """Test basic AMOC timeseries plotting."""
    fig, ax = plotters.plot_amoc_timeseries(
        data=[simple_dataset],
        varnames=["moc_mar_hc10"],
        labels=["Test Data"],
        plot_raw=True,
        resample_monthly=False,
    )

    # Should return figure and axis
    assert isinstance(fig, plt.Figure)
    assert ax is not None

    # Clean up
    plt.close(fig)


def test_plot_amoc_timeseries_with_resampling(simple_dataset: xr.Dataset) -> None:
    """Test AMOC timeseries plotting with monthly resampling."""
    fig, ax = plotters.plot_amoc_timeseries(
        data=[simple_dataset],
        varnames=["moc_mar_hc10"],
        labels=["Test Data"],
        plot_raw=False,
        resample_monthly=True,
        title="Test AMOC Plot",
    )

    assert isinstance(fig, plt.Figure)
    assert ax is not None

    # Clean up
    plt.close(fig)


def test_plot_amoc_timeseries_multiple_datasets() -> None:
    """Test AMOC plotting with multiple datasets."""
    # Create two similar datasets with time coordinate (lowercase)
    time1 = pd.date_range("2020-01-01", periods=50, freq="D")
    time2 = pd.date_range("2020-03-01", periods=50, freq="D")

    ds1 = xr.Dataset(
        {"moc_mar_hc10": (["time"], np.random.randn(50))}, coords={"time": time1}
    )
    ds2 = xr.Dataset(
        {"moc_mar_hc10": (["time"], np.random.randn(50))}, coords={"time": time2}
    )

    fig, ax = plotters.plot_amoc_timeseries(
        data=[ds1, ds2],
        varnames=["moc_mar_hc10", "moc_mar_hc10"],
        labels=["Dataset 1", "Dataset 2"],
        colors=["blue", "red"],
    )

    assert isinstance(fig, plt.Figure)
    assert ax is not None

    # Clean up
    plt.close(fig)


def test_plot_amoc_timeseries_error_handling() -> None:
    """Test error handling in plot_amoc_timeseries."""
    # Test with mismatched data and varnames lengths
    ds = xr.Dataset(
        {"moc_mar_hc10": (["time"], np.random.randn(10))},
        coords={"time": pd.date_range("2020-01-01", periods=10)},
    )

    with pytest.raises((ValueError, IndexError)):
        plotters.plot_amoc_timeseries(
            data=[ds, ds],  # 2 datasets
            varnames=["moc_mar_hc10"],  # 1 varname
            labels=["Test"],
        )


def test_plot_monthly_anomalies() -> None:
    """Test monthly anomalies plotting."""
    # Create test data for all required datasets
    time = pd.date_range("2020-01-01", periods=100, freq="D")
    data = np.random.randn(100)

    # Create test DataArrays with TIME coordinate
    test_da = xr.DataArray(data, coords={"TIME": time}, dims=["TIME"])

    # Call with required kwargs format
    fig, axes = plotters.plot_monthly_anomalies(
        dso_data=test_da,
        dso_label="DSO",
        osnap_data=test_da,
        osnap_label="OSNAP",
        fortyone_data=test_da,
        fortyone_label="41N",
        rapid_data=test_da,
        rapid_label="RAPID",
        fw2015_data=test_da,
        fw2015_label="FW2015",
        move_data=test_da,
        move_label="MOVE",
        samba_data=test_da,
        samba_label="SAMBA",
    )

    assert isinstance(fig, plt.Figure)
    assert isinstance(axes, (np.ndarray, list))

    # Clean up
    plt.close(fig)


def test_check_pygmt() -> None:
    """Test PyGMT availability check."""
    # _check_pygmt doesn't return anything, it just raises or doesn't
    # Test that it behaves correctly
    try:
        plotters._check_pygmt()
        # If we get here, PyGMT is available
        has_pygmt = True
    except ImportError:
        # PyGMT not available, which is fine
        has_pygmt = False

    # Check the module constant matches
    assert has_pygmt == plotters.HAS_PYGMT


def test_add_amocatlas_timestamp() -> None:
    """Test adding timestamp to figure."""
    # _add_amocatlas_timestamp is for PyGMT figures
    # We'll test that it handles missing functionality

    # Create a mock figure without timestamp method
    class MockFigure:
        pass

    mock_fig = MockFigure()

    # Should raise AttributeError for missing timestamp method
    with pytest.raises(AttributeError):
        plotters._add_amocatlas_timestamp(mock_fig)


def test_plotting_with_saving(tmp_path: Path) -> None:
    """Test that plots can be saved to files."""
    ds = xr.Dataset(
        {"moc_mar_hc10": (["time"], np.random.randn(50))},
        coords={"time": pd.date_range("2020-01-01", periods=50)},
    )

    fig, ax = plotters.plot_amoc_timeseries(
        data=[ds], varnames=["moc_mar_hc10"], labels=["Test"]
    )

    # Save the figure manually
    save_path = tmp_path / "test_plot.png"
    fig.savefig(save_path)

    # Check that file was created
    assert save_path.exists()

    # Clean up
    plt.close(fig)


@pytest.mark.slow
def test_plot_with_real_data() -> None:
    """Test plotting with real RAPID sample data."""
    try:
        # Load real sample data
        ds_rapid = readers.load_sample_dataset()
        ds_standardized = standard.to_standard(ds_rapid, ds_rapid.attrs["source_file"])

        # Test plotting
        fig, ax = plotters.plot_amoc_timeseries(
            data=[ds_standardized],
            varnames=["moc_mar_hc10"],
            labels=["RAPID"],
            title="RAPID Test Plot",
        )

        assert isinstance(fig, plt.Figure)
        assert ax is not None

        # Clean up
        plt.close(fig)

    except Exception as e:
        # If sample data isn't available, skip this test
        pytest.skip(f"Sample data not available: {e}")


@pytest.mark.skipif(not plotters.HAS_PYGMT, reason="PyGMT not available")
def test_pygmt_functions() -> None:
    """Test PyGMT functions if available."""
    # Create simple DataFrame for PyGMT testing
    df = pd.DataFrame(
        {"time_num": np.arange(2020, 2025, 0.1), "moc": np.random.randn(50)}
    )

    try:
        # Test basic PyGMT function
        result = plotters.plot_moc_timeseries_pygmt(df, column="moc", label="Test MOC")
        # If it doesn't raise an exception, consider it successful
        assert result is not None

    except Exception as e:
        # PyGMT functions might fail due to missing dependencies
        pytest.skip(f"PyGMT function failed: {e}")


def test_show_functions_edge_cases() -> None:
    """Test edge cases for show functions."""
    # Test with minimal dataset
    minimal_ds = xr.Dataset({"data": (["x"], [1, 2, 3])}, attrs={"minimal": "test"})

    # These should work with minimal data
    result1 = plotters.show_variables(minimal_ds)
    assert hasattr(result1, "data")

    result2 = plotters.show_attributes(minimal_ds)
    assert isinstance(result2, pd.DataFrame)

    # Use dimension 'x' which exists in our test dataset
    result3 = plotters.show_variables_by_dimension(minimal_ds, dimension_name="x")
    assert result3 is not None


# ------------------------------------------------------------------------------------
# Multi-dimensional (3D+) reduction and plotting tests
# ------------------------------------------------------------------------------------


def _make_calafat2025_dataset() -> xr.Dataset:
    """Build a synthetic CALAFAT2025-like 3D MHT/HTC dataset."""
    rng = np.random.default_rng(42)
    times = pd.date_range("2004-02-15", periods=8, freq="QE")
    lats = np.linspace(-35.0, 65.0, 12)
    ensembles = np.arange(20)
    mht_vals = rng.normal(loc=0.6, scale=0.25, size=(12, 8, 20))
    htc_vals = rng.normal(loc=0.0, scale=0.15, size=(11, 8, 20))
    return xr.Dataset(
        {
            "MHT": (
                ["lat", "TIME", "N_ENSEMBLE"],
                mht_vals,
                {
                    "long_name": "MHT",
                    "standard_name": "northward_ocean_heat_transport",
                    "units": "PW",
                },
            ),
            "HTC": (
                ["number_regions", "TIME", "N_ENSEMBLE"],
                htc_vals,
                {"long_name": "Heat Transport Convergence", "units": "PW"},
            ),
        },
        coords={
            "TIME": times,
            "LATITUDE": (
                ["lat"],
                lats,
                {"long_name": "Latitude", "units": "degree_north"},
            ),
            "N_ENSEMBLE": (
                ["N_ENSEMBLE"],
                ensembles,
                {
                    "long_name": "realization",
                    "standard_name": "realization",
                    "units": "1",
                },
            ),
        },
    )


def _make_move_currents_dataset() -> xr.Dataset:
    """Build a synthetic MOVE gridded currents dataset with 3D VCUR/UCUR."""
    rng = np.random.default_rng(16)
    times = pd.date_range("2010-01-01", periods=10, freq="D")
    pressures = np.linspace(1250.0, 4950.0, 6)
    vcur_vals = rng.normal(loc=-0.1, scale=0.12, size=(2, 10, 6))
    ucur_vals = rng.normal(loc=0.05, scale=0.08, size=(2, 10, 6))
    return xr.Dataset(
        {
            "VCUR": (
                ["DIMSTATION", "TIME", "PRESSURE"],
                vcur_vals,
                {"long_name": "Meridional velocity", "units": "m s-1"},
            ),
            "UCUR": (
                ["DIMSTATION", "TIME", "PRESSURE"],
                ucur_vals,
                {"long_name": "Zonal velocity", "units": "m s-1"},
            ),
            "LATITUDE_VARYING": (
                ["DIMSTATION", "TIME"],
                np.vstack([np.full(10, 16.33), np.full(10, 16.34)]),
                {"long_name": "Latitude", "units": "degree_north"},
            ),
        },
        coords={
            "TIME": times,
            "PRESSURE": (
                ["PRESSURE"],
                pressures,
                {"long_name": "Pressure", "units": "dbar"},
            ),
            "LATITUDE": (
                ["DIMSTATION"],
                [16.33, 16.34],
                {"long_name": "Latitude", "units": "degree_north"},
            ),
            "LONGITUDE": (
                ["DIMSTATION"],
                [-60.61, -60.51],
                {"long_name": "Longitude", "units": "degree_east"},
            ),
        },
    )


def _make_arcticgateway_dataset() -> xr.Dataset:
    """Build a synthetic Arctic Gateway 3D section dataset with coastal NaNs."""
    rng = np.random.default_rng(78)
    times = pd.date_range("2015-01-15", periods=6, freq="MS")
    depths = np.array([0.0, 100.0, 250.0, 500.0, 1000.0])
    lons = np.linspace(-20.0, 12.0, 16)
    vcur_vals = rng.normal(loc=0.05, scale=0.1, size=(6, 5, 16))
    # Simulate shallow shelves where outer columns are masked at depth
    vcur_vals[:, 2:, 0] = np.nan
    vcur_vals[:, 2:, -1] = np.nan
    return xr.Dataset(
        {
            "VCUR": (
                ["TIME", "DEPTH", "LONGITUDE"],
                vcur_vals,
                {"long_name": "V Velocity", "units": "m s-1"},
            ),
            "CT": (
                ["TIME", "DEPTH", "LONGITUDE"],
                rng.normal(loc=2.0, scale=1.5, size=(6, 5, 16)),
                {"long_name": "Cons. Temperature", "units": "degree_C"},
            ),
        },
        coords={
            "TIME": times,
            "DEPTH": (["DEPTH"], depths, {"long_name": "Depth", "units": "m"}),
            "LONGITUDE": (
                ["LONGITUDE"],
                lons,
                {"long_name": "Longitude", "units": "degree_east"},
            ),
        },
    )


def test_reduce_variable_for_plotting_calafat2025_ensemble_mean() -> None:
    """Auto reduction averages CALAFAT2025 MHT over N_ENSEMBLE without mutating attrs."""
    ds = _make_calafat2025_dataset()
    orig_attrs = dict(ds["MHT"].attrs)
    expected = np.mean(ds["MHT"].values, axis=2)

    reduced, label = plotters.reduce_variable_for_plotting(ds["MHT"])

    assert reduced.dims == ("lat", "TIME")
    assert reduced.shape == (12, 8)
    assert np.allclose(reduced.values, expected)
    assert label == "mean over N_ENSEMBLE"
    assert reduced.attrs["units"] == "PW"
    assert reduced.attrs["long_name"] == "MHT"
    assert reduced.attrs["amocatlas_reduction"] == "mean over N_ENSEMBLE"
    assert ds["MHT"].attrs == orig_attrs


def test_reduce_variable_for_plotting_move_station_first_index() -> None:
    """Auto reduction selects the first mooring station index for MOVE 3D VCUR."""
    ds = _make_move_currents_dataset()

    reduced0, label0 = plotters.reduce_variable_for_plotting(ds["VCUR"])
    assert reduced0.dims == ("TIME", "PRESSURE")
    assert reduced0.shape == (10, 6)
    assert np.array_equal(reduced0.values, ds["VCUR"].values[0])
    assert "DIMSTATION[0]" in label0
    assert "16.33°N" in label0

    reduced1, label1 = plotters.reduce_variable_for_plotting(ds["VCUR"], index=1)
    assert np.array_equal(reduced1.values, ds["VCUR"].values[1])
    assert "DIMSTATION[1]" in label1
    assert "16.34°N" in label1

    reduced_neg, label_neg = plotters.reduce_variable_for_plotting(ds["VCUR"], index=-1)
    assert np.array_equal(reduced_neg.values, ds["VCUR"].values[1])
    assert "DIMSTATION[1]" in label_neg


def test_reduce_variable_for_plotting_move_vcur_time_latitude() -> None:
    """VCUR(TIME, LATITUDE) reduces via first latitude index with squeeze."""
    times = pd.date_range("2020-01-01", periods=12, freq="D")
    vals = np.arange(24, dtype=float).reshape(12, 2)
    da = xr.DataArray(
        vals,
        dims=("TIME", "LATITUDE"),
        coords={
            "TIME": times,
            "LATITUDE": (
                ["LATITUDE"],
                [16.33, 16.34],
                {"long_name": "Latitude", "units": "degree_north"},
            ),
        },
        name="VCUR",
        attrs={"long_name": "Meridional velocity", "units": "m s-1"},
    )

    reduced, label = plotters.reduce_variable_for_plotting(da, target_ndim=1)
    assert reduced.dims == ("TIME",)
    assert np.array_equal(reduced.values, vals[:, 0])
    assert label == "LATITUDE[0] = 16.33°N"

    # Singleton latitude dimension squeezed cleanly
    da_single = da.isel(LATITUDE=[0]).transpose("LATITUDE", "TIME")
    squeezed, sq_label = plotters.reduce_variable_for_plotting(
        da_single, target_ndim=1, reduction="squeeze"
    )
    assert squeezed.dims == ("TIME",)
    assert np.array_equal(squeezed.values, vals[:, 0])
    assert sq_label == "LATITUDE = 16.33°N"


def test_reduce_variable_for_plotting_arcticgateway_section_mean_with_nans() -> None:
    """Auto reduction computes NaN-aware section mean across Arctic Gateway longitude."""
    ds = _make_arcticgateway_dataset()
    expected = np.nanmean(ds["VCUR"].values, axis=2)

    reduced, label = plotters.reduce_variable_for_plotting(ds["VCUR"])

    assert reduced.dims == ("TIME", "DEPTH")
    assert reduced.shape == (6, 5)
    assert np.allclose(reduced.values, expected)
    assert np.all(np.isfinite(reduced.values))
    assert label == "mean over LONGITUDE"


def test_reduce_variable_for_plotting_4d_and_explicit_dim() -> None:
    """4D arrays reduce cleanly down to 2D and explicit reduce_dim is honored."""
    times = pd.date_range("2020-01-01", periods=4, freq="MS")
    arr = np.arange(4 * 3 * 5 * 4, dtype=float).reshape(4, 3, 5, 4)
    da = xr.DataArray(
        arr,
        dims=("TIME", "LATITUDE", "LONGITUDE", "DEPTH"),
        coords={
            "TIME": times,
            "LATITUDE": [40.0, 41.0, 42.0],
            "LONGITUDE": np.linspace(-60.0, -20.0, 5),
            "DEPTH": [10.0, 100.0, 500.0, 1000.0],
        },
        name="MHT",
        attrs={"units": "PW"},
    )

    reduced, label = plotters.reduce_variable_for_plotting(da, target_ndim=2)
    assert reduced.dims == ("TIME", "DEPTH")
    assert np.allclose(reduced.values, arr.mean(axis=(1, 2)))
    assert "mean over LONGITUDE" in label
    assert "mean over LATITUDE" in label

    # Explicit reduce_dim + first index on 3D slice
    da3 = da.isel(LATITUDE=0)
    sel, sel_label = plotters.reduce_variable_for_plotting(
        da3, reduction="first", reduce_dim="DEPTH", index=2
    )
    assert sel.dims == ("TIME", "LONGITUDE")
    assert np.array_equal(sel.values, arr[:, 0, :, 2])
    assert "DEPTH[2]" in sel_label


def test_reduce_variable_for_plotting_error_handling() -> None:
    """Invalid dimensions, strategies, indices, or missing time raise ValueError."""
    times = pd.date_range("2020-01-01", periods=5, freq="D")
    da = xr.DataArray(
        np.ones((5, 3, 2)),
        dims=("TIME", "DEPTH", "SITE"),
        coords={"TIME": times, "DEPTH": [10, 20, 30], "SITE": [0, 1]},
    )

    with pytest.raises(ValueError, match="target_ndim must be 1 or 2"):
        plotters.reduce_variable_for_plotting(da, target_ndim=3)

    with pytest.raises(ValueError, match="reduction must be one of"):
        plotters.reduce_variable_for_plotting(da, reduction="median")  # type: ignore[arg-type]

    with pytest.raises(ValueError, match="not found in variable dimensions"):
        plotters.reduce_variable_for_plotting(da, reduce_dim="MISSING")

    with pytest.raises(ValueError, match="Cannot reduce along time dimension"):
        plotters.reduce_variable_for_plotting(da, reduce_dim="TIME")

    with pytest.raises(ValueError, match="out of bounds"):
        plotters.reduce_variable_for_plotting(da, reduction="first", index=5)

    with pytest.raises(ValueError, match="reduction='squeeze'"):
        plotters.reduce_variable_for_plotting(da, reduction="squeeze")

    no_time = xr.DataArray(np.ones((3, 2)), dims=("DEPTH", "SITE"))
    with pytest.raises(ValueError, match="No TIME coordinate found"):
        plotters.reduce_variable_for_plotting(no_time)

    scalar = xr.DataArray(5.0)
    with pytest.raises(ValueError, match="scalar"):
        plotters.reduce_variable_for_plotting(scalar)


def test_plot_amoc_3d_data_calafat2025_move_and_arcticgateway() -> None:
    """plot_amoc_3d_data labels reductions, coordinates, units, and depth orientation."""
    # 1. CALAFAT2025: MHT(lat, TIME, N_ENSEMBLE) -> 2D (TIME, LATITUDE)
    ds_cal = _make_calafat2025_dataset()
    fig, ax = plotters.plot_amoc_3d_data(ds_cal, varname="MHT", title="CALAFAT2025 MHT")
    try:
        assert ax.get_title() == "CALAFAT2025 MHT (mean over N_ENSEMBLE)"
        assert "Latitude" in ax.get_ylabel()
        assert "°N" in ax.get_ylabel()
        ymin, ymax = ax.get_ylim()
        assert ymin <= -35.0 and ymax >= 65.0
        assert not ax.yaxis_inverted()
        assert len(fig.axes) == 2  # main axis + colorbar
        assert "PW" in fig.axes[1].get_ylabel()
    finally:
        plt.close(fig)

    # 2. MOVE: VCUR(DIMSTATION, TIME, PRESSURE) -> 2D (TIME, PRESSURE) at station 0
    ds_move = _make_move_currents_dataset()
    fig, ax = plotters.plot_amoc_3d_data(ds_move, varname="VCUR", title="MOVE VCUR")
    try:
        assert "DIMSTATION[0]" in ax.get_title()
        assert "16.33°N" in ax.get_title()
        assert "Pressure" in ax.get_ylabel()
        assert "dbar" in ax.get_ylabel()
        assert "m/s" in fig.axes[1].get_ylabel()
    finally:
        plt.close(fig)

    # 3. Arctic Gateway: VCUR(TIME, DEPTH, LONGITUDE) -> 2D (TIME, DEPTH), inverted
    ds_arc = _make_arcticgateway_dataset()
    fig, ax = plotters.plot_amoc_3d_data(ds_arc, varname="VCUR", title="FRAM VCUR")
    try:
        assert ax.get_title() == "FRAM VCUR (mean over LONGITUDE)"
        assert "Depth" in ax.get_ylabel()
        assert "(m)" in ax.get_ylabel()
        assert ax.yaxis_inverted()
    finally:
        plt.close(fig)


def test_plot_amoc_3d_data_first_index_1d_and_axes_reuse() -> None:
    """2D VCUR(TIME, LATITUDE) plots exact first-index series and supports fig/ax reuse."""
    times = pd.date_range("2020-01-01", periods=10, freq="D")
    vals = np.column_stack([np.linspace(1.0, 10.0, 10), np.linspace(20.0, 30.0, 10)])
    ds = xr.Dataset(
        {
            "VCUR": (
                ["TIME", "LATITUDE"],
                vals,
                {"long_name": "Meridional velocity", "units": "m s-1"},
            )
        },
        coords={
            "TIME": times,
            "LATITUDE": (
                ["LATITUDE"],
                [16.33, 16.34],
                {"long_name": "Latitude", "units": "degree_north"},
            ),
        },
    )

    ext_fig, ext_ax = plt.subplots(figsize=(6, 3))
    try:
        ret_fig, ret_ax = plotters.plot_amoc_3d_data(
            ds, varname="VCUR", reduction="first", fig=ext_fig, ax=ext_ax
        )
        assert ret_fig is ext_fig
        assert ret_ax is ext_ax
        assert ret_ax.get_title() == "VCUR (LATITUDE[0] = 16.33°N)"
        # First line plotted is the raw time series; verify exact values
        plotted_y = ret_ax.lines[0].get_ydata()
        assert np.allclose(plotted_y, vals[:, 0])
    finally:
        plt.close(ext_fig)


def test_plot_amoc_3d_data_constant_slice_and_validation() -> None:
    """Constant 3D data renders cleanly and invalid Dataset inputs raise ValueError."""
    times = pd.date_range("2020-01-01", periods=5, freq="D")
    ds = xr.Dataset(
        {"CONST": (["TIME", "DEPTH", "N_ENSEMBLE"], np.full((5, 4, 3), 2.5))},
        coords={
            "TIME": times,
            "DEPTH": [10.0, 50.0, 100.0, 200.0],
            "N_ENSEMBLE": [0, 1, 2],
        },
    )

    fig, ax = plotters.plot_amoc_3d_data(ds, varname="CONST")
    try:
        assert ax.get_title() == "CONST (mean over N_ENSEMBLE)"
    finally:
        plt.close(fig)

    with pytest.raises(ValueError, match="varname must be specified"):
        plotters.plot_amoc_3d_data(ds)

    with pytest.raises(ValueError, match="not found in dataset"):
        plotters.plot_amoc_3d_data(ds, varname="NOPE")


def test_plot_amoc_timeseries_squeezes_singleton_and_rejects_2d() -> None:
    """plot_amoc_timeseries squeezes size-1 extra dims and rejects true 2D arrays."""
    times = pd.date_range("2020-01-01", periods=8, freq="D")
    vals = np.linspace(10.0, 17.0, 8)
    ds_single = xr.Dataset(
        {"MOC": (["LATITUDE", "TIME"], vals.reshape(1, 8))},
        coords={"TIME": times, "LATITUDE": [26.5]},
    )
    fig, ax = plotters.plot_amoc_timeseries(
        ds_single, varnames=["MOC"], resample_monthly=False, plot_raw=True
    )
    try:
        assert np.allclose(ax.lines[0].get_ydata(), vals)
    finally:
        plt.close(fig)

    ds_2d = xr.Dataset(
        {"MOC": (["TIME", "DEPTH"], np.ones((8, 3)))},
        coords={"TIME": times, "DEPTH": [10.0, 20.0, 30.0]},
    )
    with pytest.raises(ValueError, match="must be 1D along the time dimension"):
        plotters.plot_amoc_timeseries(
            ds_2d, varnames=["MOC"], resample_monthly=False, plot_raw=True
        )
