# Macroeconomic Determinants of On-Chain Stablecoin Demand

**Master's Thesis Work Project - Nova School of Business and Economics**

This repository contains the complete econometric analysis code for the thesis "Macroeconomic Determinants of On-Chain Stablecoin Demand: Evidence from a High-Frequency Micro-Panel" by Jan Ehrlinspiel (January 2026).

## Abstract

This work project tests the "Digital Dollarization" hypothesis using a novel panel of 394,000 geolocated Ethereum wallets across 23 countries. Contrary to theoretical predictions, I document a robust null result: individual stablecoin flows are statistically insensitive to domestic inflation or policy rates. Instead, agents behave as "Retail Globalists", responding significantly to U.S. monetary policy (β_Fed ≈ -35.7) and global risk aversion (β_VIX ≈ 2.57). Consequently, stablecoins function less as domestic currency substitutes and more as high-fidelity transmission vehicles for the Global Financial Cycle, enabling retail agents to integrate directly into the U.S. dollar monetary system.

## Thesis Context

**Research Question:** Are stablecoins used for genuine currency substitution in high-inflation economies, or do they merely serve as a volatility safe haven for cryptocurrency investors?

**Key Finding:** The "Retail Globalist" phenomenon - wallet holders are orthogonal to domestic monetary conditions but highly responsive to the Global Financial Cycle (U.S. Fed policy and VIX).

**Policy Implication:** Stablecoins represent a structural disintermediation mechanism where retail agents bypass domestic banking systems to integrate directly into U.S. dollar liquidity cycles, threatening monetary transmission rather than causing traditional currency substitution.

## Features

**Implements the complete empirical strategy from Section 4 of the thesis:**

- **High-frequency micro-panel analysis**: 394,432 geolocated wallets across 23 countries (2020-2024)
- **Robust null result testing**: Digital Dollarization hypothesis vs. Retail Globalist behavior
- **Wild cluster bootstrap inference**: Addresses small number of country clusters (G=23) with severe imbalance
- **Multiple model specifications**: 
  - Base model (net monthly flows)
  - Arc-sinh transformation (handling zero flows and outliers)
  - Subgroup heterogeneity (ENS vs CEX wallets)
  - Global drivers model (Fed policy, VIX, crypto shocks)
- **Sensitivity analysis**: Systematic outlier trimming (0.5% to 5.0% percentiles)
- **Diagnostic tools**: Automated residual plots, time fixed effects extraction, falsification tests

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

This codebase implements the four core econometric specifications from the thesis:

### 1. Base Model (Equation 1, Section 4.1)

**File**: `run_base_model.py`

Tests the Digital Dollarization hypothesis with two-way fixed effects:

```
ΔY_i,c,t = γ_t + α_i + X'_c,t-1 β + ε_i,c,t
```

Where:
- `ΔY_i,c,t`: Net monthly stablecoin flow (USD)
- `γ_t`: Time fixed effects (absorbs global shocks)
- `α_i`: Wallet fixed effects (time-invariant heterogeneity)
- `X_c,t-1`: Lagged domestic controls (inflation, policy rate, FX volatility, crypto premium, GDP, internet access)

**Key Result**: Robust null - domestic variables statistically indistinguishable from zero (Table 9)

### 2. Arc-sinh Model (Section 5.2)

**File**: `run_arcsinh_model.py`

Handles zero flows and extreme outliers using inverse hyperbolic sine transformation:

```
arcsinh(ΔY_i,c,t) = ln(ΔY + √(ΔY² + 1))
```

**Purpose**: Robustness check against functional form misspecification (Table 10, Column 2)

### 3. Subgroup Heterogeneity (Equation 4, Section 5.5)

**File**: `run_subgroup_model.py`

Tests differential effects between ENS-labeled (technologically sophisticated) and CEX-labeled (general) wallets:

```
ΔY_i,c,t = γ_t + α_i + X'_c,t-1 β_base + (X'_c,t-1 · D_i) β_ENS + ε_i,c,t
```

Where `D_i = 1` if wallet uses Ethereum Name Service, 0 otherwise.

**Key Result**: No heterogeneity - both subgroups exhibit identical insensitivity to domestic shocks (Table 11, Figure 5)

### 4. Global Drivers Model (Equation 3, Section 5.4)

**File**: `run_global_model.py`

Replaces time FE with explicit global variables to identify structural drivers:

```
ΔY_i,c,t = α_i + β₁ΔFF_t + β₂VIX_t + β₃R^BTC_t + δ₁D_Terra + δ₂D_FTX + X'_c,t-1 λ + ε_i,c,t
```

**Key Results** (Table 1, Column 1):
- **β_Fed = -35.73*** (p < 0.01)**: Massive negative elasticity to U.S. Federal Funds Rate
- **β_VIX = +2.57*** (p < 0.01)**: Stablecoins as structural "risk-off" asset
- **δ_Terra = -10.76*** (p < 0.01)**: Flight during stability crisis (Terra/Luna collapse)
- **δ_FTX = +12.06*** (p < 0.01)**: Flight to self-custody during intermediary crisis

**Interpretation**: Confirms "Retail Globalist" theory - agents respond to Global Financial Cycle, not domestic conditions

## Data Requirements

### Geolocated Wallet Panel (Section 3)

The analysis uses a novel dataset of **394,432 unique wallet addresses** across **23 countries**, constructed using two complementary geolocation methodologies:

**ENS-based labeling** (Section 3.1):
- Ethereum Name Service names parsed for language detection (lingua-py, 95% confidence)
- Language mapped to country (95% native speaker threshold)
- Result: 14,907 high-confidence country-tagged wallets
- Captures "technologically sophisticated" subgroup

**CEX-based labeling** (Section 3.2):
- Wallets receiving withdrawals from country-specific centralized exchanges
- Cross-border interactions excluded to ensure single-country classification
- Result: 379,525 country-tagged wallets
- Captures "general retail" subgroup

**Blockchain coverage** (Section 3.3):
- EVM-compatible chains: Ethereum, Binance Smart Chain, Arbitrum, Polygon, Base
- Stablecoins tracked: USDC, USDT, DAI
- Observation period: February 2020 - January 2024
- Total observations: ~9.6 million wallet-month flows

### Input Data Files

**Panel data** (`panel_data_final_all_controls_2024.csv`):
```
Required columns:
- wallet_address          # Unique wallet identifier
- iso3c                   # Country code (ISO 3166-1 alpha-3)
- Date                    # Month-year (YYYY-MM-DD)
- net_monthly_change      # Monthly net flow (USD) - Primary outcome variable
- arc_sinh_netflow        # Transformed outcome (robustness)

Domestic control variables (lagged):
- percent_lag_1_cpi_deseasonalized      # Δln(CPI)_{t-1}
- percent_lag_2_cpi_deseasonalized      # Δln(CPI)_{t-2}
- lag_1_exchange_rate_vol               # FX volatility_{t-1}
- lag_2_exchange_rate_vol               # FX volatility_{t-2}
- arc_sin_l_1_crypto                    # Crypto premium_{t-1}
- arc_sin_l_2_crypto                    # Crypto premium_{t-2}
- diff_lag_1_policy_rate                # Δ(Policy rate)_{t-1}
- diff_lag_2_policy_rate                # Δ(Policy rate)_{t-2}
- diff_lag_1_log_gdp_per_capita         # Δln(GDP per capita)_{t-1}
- lag_1_mobile_per_100_people           # Internet access_{t-1}
```

**Global model data** (`panel_data_final_all_controls_2024_with_global_effects.csv`):
```
Additional columns for Equation 3:
- VIXCLS                  # VIX Index (global risk aversion)
- fd_fedfunds             # Δ(Federal Funds Rate)
- log_return              # Bitcoin log returns
- D_Terra                 # May 2022 dummy (Terra/Luna collapse)
- D_FTX                   # Nov 2022 dummy (FTX collapse)
```

**ENS wallet list** (for subgroup analysis):
- `Unique_ENS_names_address_cleaned.csv`
- Column: `Ethereum_Address` (lowercase wallet addresses)

### Variable Construction Details (Table 8, Appendix)

All variables transformed to ensure stationarity (CIPS test, Table 7):

| Variable | Source | Transformation | Purpose |
|----------|--------|----------------|---------|
| **Inflation** | IMF CPI (monthly) | Δln(CPI), seasonally adjusted (X-13-ARIMA) | Test dollarization hypothesis |
| **Policy Rate** | Central banks | First difference, forward-filled | Opportunity cost of stablecoins |
| **FX Volatility** | FRED, ECB, local CBs | Annualized std. dev. of daily ln returns | Currency risk (MVP framework) |
| **Crypto Premium** | IMF | IHS transformation | Capital control frictions |
| **GDP per Capita** | World Bank (annual) | Δln(GDP), linear interpolation to monthly | Income/savings capacity |
| **Internet Access** | World Bank (annual) | Mobile subscriptions per 100, interpolated | Technological infrastructure |

## Methodology

### Econometric Strategy (Section 4)

The analysis addresses three core identification challenges:

#### 1. **Outlier Management** (Section 5.1)

**Problem**: Dependent variable is highly leptokurtic (kurtosis > 500,000, skewness = -71.65)
- Median flow: -$10.34 USD
- Extreme outliers: ±$200 million USD

**Solution**: Within-country percentile trimming
```python
# Systematic trimming: 0%, 0.5%, 1.0%, ..., 5.0%
df_trimmed = df.groupby('iso3c').apply(
    trim_country_outliers, 
    lower_q=percentile, 
    upper_q=1-percentile
)
```

**Robustness**: Fixed Effects Quantile Regression at median (Table 10, Column 1)

#### 2. **Inference with Few Clusters** (Section 4.3)

**Problem**: 
- Only G = 23 country clusters
- Severe imbalance: Denmark (63 obs) vs. U.S. (2.5M obs)
- Standard clustered SEs underestimate variance → over-rejection of H₀

**Solution**: Wild Cluster Bootstrap (MacKinnon & Webb 2017)
```python
# Rademacher weights, 99,999 iterations
bootstrap_results = wildboottest(
    model_sm,
    cluster=cluster_codes,
    B=99999,
    bootstrap_type='31'
)
```

**Result**: Standard clustering finds spurious significance; WCB reveals true null (Figure 3, Table 9)

#### 3. **Global vs. Domestic Identification** (Section 5.3)

**Challenge**: Separate Global Financial Cycle from domestic shocks

**Baseline approach** (Equation 1):
- Time FE (`γ_t`) absorbs all common global shocks
- Identification from idiosyncratic country-month variation only

**Structural approach** (Equation 3):
- Replace black-box time FE with explicit global drivers
- Pearson correlation analysis (Figure 4):
  - Time FE ⟷ VIX: ρ = 0.60 to 0.65
  - Time FE ⟷ ΔFF: ρ = -0.40 to -0.49
  - Time FE ⟷ Bitcoin: ρ = 0.03 to 0.22 (weak, declining with trimming)

### Model Specification

**Two-way fixed effects** (Equation 1):
```
ΔY_i,c,t = γ_t + α_i + X'_c,t-1 β + ε_i,c,t
```

**Fixed effects motivation**:
- `α_i` (wallet FE): Controls for unobserved wealth, risk preferences, accumulation propensity
- `γ_t` (time FE): Absorbs global crypto sentiment, U.S. policy, geopolitical shocks

**Clustering**: Two-way at country level (`iso3c`)
- Allows arbitrary correlation within countries
- Accounts for common shocks to wallets in same jurisdiction

### Falsification Tests (Section 5.4, Section 6.2)

**Test agent attention** via crypto-specific shocks:
- **Terra/Luna collapse** (May 2022): β = -10.76*** → Flight from risky assets
- **FTX collapse** (Nov 2022): β = +12.06*** → Flight to self-custody

**Interpretation**: Agents are attentive and sophisticated, capable of discriminating between stability vs. intermediary risks. Their null response to domestic inflation is a **behavioral choice**, not measurement error.

## Output

Each model produces files corresponding to the thesis tables and figures:

### 1. **Coefficient Estimates** 
`coefficients_trim_{percentile}_{crv_type}_{model}.csv`
- Point estimates and analytical standard errors
- **Maps to**: Table 9 (base model), Table 10 (robustness), Table 11 (subgroups)

### 2. **Bootstrap Results** 
`bootstrap_trim_{percentile}_{crv_type}_{model}.csv`
- Wild cluster bootstrap p-values (B=99,999)
- **Critical for inference**: Reveals true null when standard clustering fails
- **Maps to**: Figure 3 (p-value heatmap), Tables 9-11 (WCB p-values column)

### 3. **Diagnostic Plots**
`residuals_trim_{percentile}_{crv_type}_{model}.png`
- Residuals vs. fitted values
- **Maps to**: Figure 2 (heteroscedasticity visualization)

### 4. **Plot Data** 
`plot_data_trim_{percentile}_{crv_type}_{model}.csv`
- Underlying data for custom visualizations
- Columns: `fitted_values`, `residuals`

### 5. **Time Fixed Effects** (Arc-sinh model only)
`fixed_effects_Date_trim_{percentile}_{crv_type}_arcsinh.csv`
- Extracted γ̂_t estimates
- **Used for**: Pearson correlation analysis with global drivers (Figure 4)

### Key Outputs by Thesis Section

| Thesis Element | Generated File | Script |
|----------------|----------------|--------|
| **Table 1** (Main results) | `coefficients_trim_0_05_CRV1_global.csv` + `bootstrap_trim_0_05_CRV1_global.csv` | `run_global_model.py` |
| **Table 9** (Trimming sensitivity) | `coefficients_trim_*_CRV1_base.csv` series | `run_base_model.py` |
| **Table 10** (Robustness checks) | `coefficients_trim_0_01_CRV1_arcsinh.csv` | `run_arcsinh_model.py` |
| **Table 11** (ENS heterogeneity) | `coefficients_trim_*_CRV1_ens_interactions.csv` | `run_subgroup_model.py` |
| **Figure 2** (Residuals) | `residuals_trim_0_01_CRV1_base.png` | `run_base_model.py` |
| **Figure 3** (WCB p-values) | All `bootstrap_*.csv` files | All scripts |
| **Figure 4** (Time FE correlation) | `fixed_effects_Date_trim_0_01_CRV1_arcsinh.csv` | `run_arcsinh_model.py` |
| **Figure 5** (ENS p-values) | `bootstrap_trim_*_CRV1_ens_interactions.csv` | `run_subgroup_model.py` |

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

## Replicating Thesis Results

### Table 1 (Main Results - Structural Drivers)

```bash
python run_global_model.py
```

**Parameters in script**:
```python
calculate_global_model(
    df_input=df,
    percentile=0.05,        # 5% trimming (as reported)
    crv_type='CRV1',
    run_bootstrap=True,
    B=9999                  # Reduced for speed (thesis uses 99,999)
)
```

**Expected output**: 
- Coefficients file showing β_Fed ≈ -35.7***, β_VIX ≈ 2.57***
- All domestic controls statistically insignificant

### Table 9 (Sensitivity Analysis - Trimming)

```bash
# Modify run_base_model.py to run sensitivity analysis
# Uncomment: results = run_sensitivity_analysis()
python run_base_model.py
```

**Parameters in `config.py`**:
```python
DEFAULT_PERCENTILES = [0, 0.005, 0.01, 0.015, 0.02, 0.025, 0.03, 0.035, 0.04, 0.045, 0.05]
```

**Expected output**: Series of coefficient files across trimming thresholds, all showing null domestic effects

### Table 10 (Robustness - Functional Form)

```bash
python run_arcsinh_model.py
```

**This script produces**:
- Column 1: Median QR with cluster bootstrap
- Column 2: IHS-transformed FE with WCB
- Confirms null result across estimators

### Table 11 & Figure 5 (Subgroup Heterogeneity)

```bash
python run_subgroup_model.py
```

**Expected output**: No significant ENS interaction terms → sophisticated and general wallets behave identically

### Computational Notes

**Full replication** (B=99,999 bootstrap iterations):
- Runtime: ~24-48 hours per model on standard hardware
- Recommended for initial testing: Set `B=999` or `B=9999`

**Quick test** (verify code works):
```python
# In any run_*.py script
model = run_*_analysis(
    percentile=0.01,
    run_bootstrap=False,  # Skip bootstrap
    bootstrap_iterations=99
)
```

**Production run** (thesis-quality inference):
```python
model = run_*_analysis(
    percentile=0.01,
    run_bootstrap=True,
    bootstrap_iterations=99999  # Full WCB
)
```

## Citation

If you use this code or data methodology, please cite:

```bibtex
@mastersthesis{ehrlinspiel2026stablecoin,
  author  = {Ehrlinspiel, Jan},
  title   = {Macroeconomic Determinants of On-Chain Stablecoin Demand: 
             Evidence from a High-Frequency Micro-Panel},
  school  = {Nova School of Business and Economics},
  year    = {2026},
  type    = {Master's Thesis},
  month   = {January}
}
```

**Geolocation Methodology**: This analysis extends the regional geolocation approach of Reuter (2025) to the country level, enabling identification of idiosyncratic national shocks.

**Key Methodological Contribution**: Demonstrates that Wild Cluster Bootstrap is essential for valid inference with few, imbalanced clusters - standard clustering systematically over-rejects the null hypothesis.

## License

[Specify your license]

## Additional Resources

### Understanding the Analysis

- **Section 3 (Data Compilation)**: Explains ENS and CEX geolocation methodologies
- **Section 4 (Econometric Methodology)**: Details model specifications and inference strategy
- **Section 5 (Results)**: Presents main findings and robustness checks
- **Section 6 (Discussion)**: Interprets the "Retail Globalist" behavior
- **Section 7 (Conclusion)**: Policy implications and future research

### Key Literature References

**Digital Dollarization Theory**:
- Azzimonti & Quadrini (2025): Theoretical prediction of currency substitution
- Copestake et al. (2023): "Cryptoisation" and macro-financial implications

**Geolocation Methodology**:
- Reuter (2025): "Decrypting Crypto: How to Estimate International Stablecoin Flows" (IMF WP)

**Inference Strategy**:
- MacKinnon & Webb (2017): Wild cluster bootstrap for imbalanced clusters
- Parente & Silva (2016): Quantile regression with clustered data

**Global Financial Cycle**:
- Rey (2015): Dilemma not trilemma - monetary policy independence

### Contact

For questions about the thesis or methodology:
- Open an issue on GitHub
- Reference: Ehrlinspiel (2026), Nova School of Business and Economics

---

**Repository maintained for academic transparency and reproducibility.**

## Acknowledgments

**Thesis Supervision**: Paulo M. M. Rodrigues (Nova School of Business and Economics)

**Data Methodology**: Builds on the regional geolocation framework developed by Marco Reuter (IMF, 2025)

**AI Disclosure**: Generative AI tools were utilized as an assisting instrument during the research, coding, and writing phases. All AI-generated output was reviewed and revised by the author, who assumes full responsibility for the content, accuracy, and originality of the work.

## License

MIT License - See LICENSE file for details

**Academic Use**: This code is provided for research and educational purposes. If used in academic work, please cite the thesis (see Citation section above).
