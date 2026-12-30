FLORIDACURRENT Datasets
=======================

FC_cable_transport
------------------

Dataset Overview
^^^^^^^^^^^^^^^^

- **Project**: Western Boundary Time Series
- **Description**: Daily volume transport of the Florida Current between Florida and Grand Bahama Island, estimated from the voltage on a submarine cable
- **Source File**: FC_cable_transport
- **Data Product**: Daily volume transport of the Florida Current, joined from the yearly files FC_cable_transport_YYYY
- **License**: 
- **Time Coverage**: 1982-01-01 to 2026-12-24
- **Record Length**: 16,064 observations (45.0 years)
- **Sampling Frequency**: daily

**Citation:**

    Volkov, D. L., Smith, R. H., Garcia, R. F., Smeed, D. A., Moat, B. I., Johns, W. E., and Baringer, M. O. (2024). Florida Current transport observations reveal four decades of steady state. Nature Communications, 15, 7780. https://doi.org/10.1038/s41467-024-51879-5

**Acknowledgement:**

    These data are produced and publicly distributed by the Western Boundary Time Series (WBTS) project of NOAA/AOML. Funding is provided by NOAA/AOML and NOAA's Global Ocean Monitoring and Observing (GOMO) Program.

Dataset Visualization
^^^^^^^^^^^^^^^^^^^^^

.. figure:: ../_static/reports/floridacurrent_timeseries.png
   :alt: AMOC time series plot
   :align: center
   :scale: 80%

   Time series plot for FLORIDACURRENT dataset.

Dataset Statistics
^^^^^^^^^^^^^^^^^^

- **Total Variables**: 2
- **Total Coordinates**: 1
- **Dataset Size**: 0.37 MB

Coordinate Information
^^^^^^^^^^^^^^^^^^^^^^

The following table shows information about the dataset coordinates in the standardized version, including coordinate name remapping from the original, if any:

.. list-table::
   :widths: 14 14 14 14 14 14 14
   :header-rows: 1

   * - Coordinate
     - Description
     - Units
     - Size
     - Min Value
     - Max Value
     - Missing %
   * - *time* → **TIME**
     - Time
     - seconds since 1970-01-01T00:00:00Z
     - (16064,)
     - 1982-01-01
     - 2026-12-24
     - 0.0%


Variable Information
^^^^^^^^^^^^^^^^^^^^

The following table shows the mapping from original variable names to standardized names,
along with key statistics for each variable.

.. list-table::
   :widths: 14 14 14 14 14 14 14
   :header-rows: 1

   * - Variable
     - Description
     - Units
     - Size
     - Min Value
     - Max Value
     - Missing %
   * - *transport* → **TRANS_FC**
     - **Florida Current transport**: Daily volume transport of the Florida Current from submarine cable voltages, and from cross-strait pressure differences where the quality flag is 3
     - sverdrup
     - (16064,)
     - 17.30
     - 45.20
     - 6.8%
   * - *flag* → **TRANS_FC_FLAG**
     - **quality flag of the Florida Current transport**: Quality flag from NOAA. 0: cable data are good; 1: cable data are estimated without a filter; 2: no cable data; 3: no cable data, transport calculated from cross-strait pressure differences
     - 1
     - (16064,)
     - 0.00
     - 3.00
     - 39.6%


Metadata (edits applied noted)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The following metadata describes this dataset:

- **Summary**: Daily volume transport of the Florida Current between Florida and Grand Bahama Island, estimated from the voltage on a submarine cable
- **Description\***: Daily volume transport of the Florida Current between Florida and Grand Bahama Island, estimated from the voltage on a submarine cable
- **Program\***: WBTS
- **Project\***: Western Boundary Time Series
- **Acknowledgment**: These data are produced and publicly distributed by the Western Boundary Time Series (WBTS) project of NOAA/AOML. Funding is provided by NOAA/AOML and NOAA's Global Ocean Monitoring and Observing (GOMO) Program.
- **References\***: Transports with quality flag 3: https://doi.org/10.1029/2025GL115897
- **Weblink\***: https://www.aoml.noaa.gov/phod/floridacurrent/data_access.php
- **Data Product\***: Daily volume transport of the Florida Current, joined from the yearly files FC_cable_transport_YYYY
- **Time Coverage Start**: 1982-01-01
- **Time Coverage End**: 2026-12-24
- **Contributor Name\***: Denis Volkov
- **Contributor Role\***: pointOfContact
- **Contributor Role Vocabulary\***: https://vocab.nerc.ac.uk/collection/G04/current/
- **Contributor Email**: 
- **Contributor Id**: https://orcid.org/0000-0002-9290-0502
- **Contributing Institutions\***: NOAA AOML
- **Contributing Institutions Vocabulary**: 
- **Contributing Institutions Role**: 
- **Conventions\***: CF-1.8, ACDD-1.3, OceanSITES-1.5
- **featureType\***: timeSeries
- **featureType_vocabulary**: https://cfconventions.org/cf-conventions/v1.6.0/cf-conventions.html#_features_and_feature_types
- **Source File\***: FC_cable_transport
- **Source Path\***: ~/.amocatlas_data/FC_cable_transport
- **Source Url\***: ftp://ftp.aoml.noaa.gov/phod/pub/cable/
- **Date Modified**: 2026-12-01T00:00:00Z
- **Processing Software**: http://github.com/AMOCcommunity/amocatlas
- **Processing Version**: v0.5.0
- **Processing Datasource\***: floridacurrent
- **Applied Variable Mapping**: {'time': 'TIME', 'transport': 'TRANS_FC', 'flag': 'TRANS_FC_FLAG', 'TIME': 'TIME'}
- **Report Plot Variable\***: TRANS_FC
- **Source Files**: FC_cable_transport_1982.dat, FC_cable_transport_1983.dat, FC_cable_transport_1984.dat, FC_cable_transport_1985.dat, FC_cable_transport_1986.dat, FC_cable_transport_1987.dat, FC_cable_transport_1988.dat, FC_cable_transport_1989.dat, FC_cable_transport_1990.dat, FC_cable_transport_1991.dat, FC_cable_transport_1992.dat, FC_cable_transport_1993.dat, FC_cable_transport_1994.dat, FC_cable_transport_1995.dat, FC_cable_transport_1996.dat, FC_cable_transport_1997.dat, FC_cable_transport_1998.dat, FC_cable_transport_2000_v2.dat, FC_cable_transport_2001_v2.dat, FC_cable_transport_2002_v2.dat, FC_cable_transport_2003_v2.dat, FC_cable_transport_2004_v2.dat, FC_cable_transport_2005_v2.dat, FC_cable_transport_2006_v2.dat, FC_cable_transport_2007_v2.dat, FC_cable_transport_2008_v3.dat, FC_cable_transport_2009_v3.dat, FC_cable_transport_2010_v3.dat, FC_cable_transport_2011_v3.dat, FC_cable_transport_2012_v3.dat, FC_cable_transport_2013_v3.dat, FC_cable_transport_2014_v3.dat, FC_cable_transport_2015_v3.dat, FC_cable_transport_2016_v3.dat, FC_cable_transport_2017_v3.dat, FC_cable_transport_2018_v3.dat, FC_cable_transport_2019_v3.dat, FC_cable_transport_2020_v3.dat, FC_cable_transport_2021_v3.dat, FC_cable_transport_2022_v3.dat, FC_cable_transport_2023_v3.dat, FC_cable_transport_2024_v3.dat, FC_cable_transport_2025_v3.dat, fc_cable_transport_2026.txt
