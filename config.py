"""
Configuration file for panel data analysis.
Stores paths, parameters, and model specifications.
"""
from pathlib import Path

# ============================================================================
# DATA PATHS
# ============================================================================
# Update these paths for your local setup
BASE_DATA_PATH = Path.home()
PANEL_DATA_FILE = BASE_DATA_PATH / "Data/100k_sample_data_set.csv"
GLOBAL_DATA_FILE = BASE_DATA_PATH / "100k_sample_data_set.csv"
ENS_DATA_FILE = BASE_DATA_PATH / "Control_variable_Data/Data/Unique_ENS_names_address_cleaned.csv"

# Output directories
OUTPUT_PATH = BASE_DATA_PATH / "results/Panel"
PLOT_PATH = BASE_DATA_PATH / "plots/Panel"
GLOBAL_OUTPUT_PATH = BASE_DATA_PATH / "global_model_output"

# ============================================================================
# MODEL PARAMETERS
# ============================================================================
# Clustering variable
CLUSTER_VAR = 'iso3c'

# Variance-covariance type
CRV_TYPE = 'CRV1'

# Minimum observations per cluster
MIN_CLUSTER_SIZE = 10

# Fixed effects convergence parameters
FIXEF_MAXITER = 500000
FIXEF_TOL = 1e-06

# Bootstrap parameters
DEFAULT_BOOTSTRAP_ITERATIONS = 99999
BOOTSTRAP_TYPE = '31'  # Rademacher weights

# ============================================================================
# MODEL SPECIFICATIONS
# ============================================================================
# Base control variables (used across all models)
BASE_CONTROLS = [
    'percent_lag_1_cpi_deseasonalized',
    'percent_lag_2_cpi_deseasonalized',
    'lag_1_exchange_rate_vol',
    'lag_2_exchange_rate_vol',
    'arc_sin_l_1_crypto',
    'arc_sin_l_2_crypto',
    'diff_lag_1_policy_rate',
    'diff_lag_2_policy_rate',
    'diff_lag_1_log_gdp_per_capita',
    'lag_1_mobile_per_100_people'
]

# ENS interaction variables
ENS_INTERACTIONS = [
    'percent_lag_1_cpi_deseasonalized_ens',
    'percent_lag_2_cpi_deseasonalized_ens',
    'lag_1_exchange_rate_vol_ens',
    'lag_2_exchange_rate_vol_ens',
    'arc_sin_l_1_crypto_ens',
    'arc_sin_l_2_crypto_ens',
    'diff_lag_1_policy_rate_ens',
    'diff_lag_2_policy_rate_ens',
    'diff_lag_log_1_gdp_per_capita_ens',
    'lag_1_mobile_per_100_people_ens'
]

# Global model variables
GLOBAL_CONTROLS = [
    'D_Terra',
    'D_FTX',
    'VIXCLS',
    'fd_fedfunds',
    'log_return',
    'percent_lag_1_cpi_deseasonalized',
    'diff_lag_1_policy_rate',
    'lag_1_exchange_rate_vol'
]

# ============================================================================
# TRIMMING SPECIFICATIONS
# ============================================================================
DEFAULT_PERCENTILES = [0, 0.005, 0.01, 0.015, 0.02, 0.025, 0.03, 0.035, 0.04, 0.045, 0.05]
