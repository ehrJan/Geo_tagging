# Crypto Flow Panel Data Analysis

Panel data analysis examining the relationship between macroeconomic conditions and cryptocurrency flows using fixed effects models with wild cluster bootstrap inference.

## Overview

This repository contains code for analyzing how macroeconomic variables (inflation, exchange rate volatility, policy rates) affect cryptocurrency flows at the wallet level across countries and time periods.

## Features

- **Multiple model specifications**: Base model, arc-sinh transformation, subgroup analysis, global macro model
- **Robust inference**: Wild cluster bootstrap for clustered standard errors
- **Sensitivity analysis**: Multiple trimming levels for outlier handling
- **Diagnostic tools**: Automated residual plots and model diagnostics
- **Clean architecture**: Modular code structure for easy extension

## Project Structure

```
.
├── config.py                  # Configuration and parameters
├── utils.py                   # Data preprocessing utilities
├── bootstrap.py               # Wild cluster bootstrap functions
├── models.py                  # Model estimation and diagnostics
├── run_base_model.py          # Main analysis script
├── run_arcsinh_model.py       # Arc-sinh transformation model
├── run_subgroup_model.py      # ENS subgroup analysis
├── run_global_model.py        # Global macroeconomic model
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## Installation

### Requirements

- Python 3.8+
- See `requirements.txt` for package dependencies

### Setup

```bash
# Clone repository
git clone <your-repo-url>
cd crypto-flow-analysis

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Configuration

Edit `config.py` to set your data paths:

```python
BASE_DATA_PATH = Path("path/to/your/data")
PANEL_DATA_FILE = BASE_DATA_PATH / "panel_data_final_all_controls_2024.csv"
```

## Usage

### Basic Usage

Run the main analysis:

```bash
python run_base_model.py
```

### Running Different Models

```bash
# Arc-sinh transformation model
python run_arcsinh_model.py

# Subgroup analysis with ENS interactions
python run_subgroup_model.py

# Global macroeconomic model
python run_global_model.py
```

### Customizing Parameters

Modify parameters in the main execution block:

```python
model = run_base_analysis(
    percentile=0.01,              # Outlier trimming level
    run_bootstrap=True,           # Enable bootstrap inference
    bootstrap_iterations=99999    # Number of bootstrap iterations
)
```

### Sensitivity Analysis

To run multiple trimming levels, use the sensitivity analysis function:

```python
# In run_base_model.py
results = run_sensitivity_analysis()
```

## Models

### 1. Base Model

**File**: `run_base_model.py`

Panel regression with country-level controls and wallet + time fixed effects:

```
net_monthly_change ~ inflation + exchange_rate_vol + crypto_vol + policy_rate + ... | Date + wallet_address
```

### 2. Arc-sinh Model

**File**: `run_arcsinh_model.py`

Uses inverse hyperbolic sine transformation to handle zero flows and extreme values:

```
arc_sinh_netflow ~ [same controls] | Date + wallet_address
```

### 3. Subgroup Analysis

**File**: `run_subgroup_model.py`

Tests heterogeneous effects between ENS and non-ENS wallets:

```
net_monthly_change ~ controls + controls × ENS_dummy | Date + wallet_address
```

### 4. Global Model

**File**: `run_global_model.py`

Examines global financial conditions and crisis events:

```
net_monthly_change ~ VIX + Fed_rate + Terra_dummy + FTX_dummy + ... | wallet_address
```

## Data Requirements

### Input Data

The analysis expects CSV files with the following structure:

**Panel data** (`panel_data_final_all_controls_2024.csv`):
- `wallet_address`: Wallet identifier
- `iso3c`: Country code (ISO 3166-1 alpha-3)
- `Date`: Time period
- `net_monthly_change`: Monthly net flow (outcome variable)
- `arc_sinh_netflow`: Arc-sinh transformed flow (alternative outcome)
- Control variables (see `config.py`)

**ENS data** (for subgroup analysis):
- `Ethereum_Address`: ENS wallet addresses

### Variable Definitions

- **Inflation**: `percent_lag_1_cpi_deseasonalized`, `percent_lag_2_cpi_deseasonalized`
- **Exchange rate volatility**: `lag_1_exchange_rate_vol`, `lag_2_exchange_rate_vol`
- **Crypto volatility**: `arc_sin_l_1_crypto`, `arc_sin_l_2_crypto`
- **Policy rate**: `diff_lag_1_policy_rate`, `diff_lag_2_policy_rate`
- **Development**: `diff_lag_1_log_gdp_per_capita`, `lag_1_mobile_per_100_people`

## Methodology

### Estimation Strategy

1. **Outlier trimming**: Remove extreme values by percentile within countries
2. **Fixed effects**: Control for time-invariant wallet characteristics and common time shocks
3. **Clustered standard errors**: CRV1 clustering at country level
4. **Bootstrap inference**: Wild cluster bootstrap (Rademacher weights, 99,999 iterations)

### Model Specification

The base model specification:

$$
y_{it} = \beta X_{it} + \alpha_i + \gamma_t + \epsilon_{it}
$$

Where:
- $y_{it}$: Net flow for wallet $i$ at time $t$
- $X_{it}$: Vector of control variables
- $\alpha_i$: Wallet fixed effects
- $\gamma_t$: Time fixed effects
- $\epsilon_{it}$: Error term

Clustering accounts for correlation within countries.

## Output

Each model produces:

1. **Coefficient estimates** (`coefficients_*.csv`): Point estimates and analytical standard errors
2. **Bootstrap results** (`bootstrap_*.csv`): Bootstrap p-values and confidence intervals
3. **Residual plots** (`residuals_*.png`): Diagnostic plots
4. **Plot data** (`plot_data_*.csv`): Data for custom visualizations
5. **Fixed effects** (`fixed_effects_Date_*.csv`): Time fixed effect estimates (when extracted)

## Customization

### Adding New Variables

1. Add variable names to `config.py`:
```python
NEW_CONTROLS = ['new_var_1', 'new_var_2']
```

2. Create new analysis script or modify existing:
```python
from models import run_full_estimation

model = run_full_estimation(
    df=df,
    outcome_var='net_monthly_change',
    x_vars=config.NEW_CONTROLS,
    fixed_effects=['Date', 'wallet_address'],
    ...
)
```

### Changing Model Specification

Modify the `fixed_effects` parameter:

```python
# Two-way fixed effects
fixed_effects=['Date', 'wallet_address']

# One-way fixed effects (wallet only)
fixed_effects=['wallet_address']

# Add country fixed effects
fixed_effects=['Date', 'wallet_address', 'iso3c']
```

## Troubleshooting

### Memory Issues

For large datasets or high bootstrap iterations:

```python
# Reduce bootstrap iterations
bootstrap_iterations=9999  # Instead of 99999

# Process in batches
for percentile in [0.01, 0.02, 0.03]:
    run_base_analysis(percentile=percentile)
```

### Convergence Issues

Adjust fixed effects parameters in `config.py`:

```python
FIXEF_MAXITER = 1000000  # Increase max iterations
FIXEF_TOL = 1e-08        # Tighten tolerance
```

### Singleton Clusters

The code automatically removes clusters with <2 observations after preprocessing. To adjust:

```python
# In utils.py, modify remove_singletons()
# Or increase MIN_CLUSTER_SIZE in config.py
MIN_CLUSTER_SIZE = 20
```

## Citation

If you use this code, please cite:

```bibtex
@software{crypto_flow_analysis,
  author = {[Your Name]},
  title = {Crypto Flow Panel Data Analysis},
  year = {2024},
  url = {https://github.com/[your-username]/[repo-name]}
}
```

## License

[Specify your license]

## Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## Contact

[Your contact information]

## Acknowledgments

- Uses `pyfixest` for fast fixed effects estimation
- Wild cluster bootstrap via `wildboottest` package
