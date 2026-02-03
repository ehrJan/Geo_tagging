"""
Bootstrap inference functions for panel data models.
Uses wild cluster bootstrap via the wildboottest package.
"""
import pandas as pd
import numpy as np
import statsmodels.formula.api as smf
from wildboottest.wildboottest import wildboottest
from typing import Optional


def run_wild_cluster_bootstrap(
    df: pd.DataFrame,
    y_var: str,
    x_vars: list,
    cluster_var: str,
    fe_var: str,
    B: int = 999,
    bootstrap_type: str = '31'
) -> pd.DataFrame:
    """
    Run wild cluster bootstrap for panel data model with fixed effects.
    
    This function manually de-means data by fixed effects, then runs
    OLS with wild cluster bootstrap inference.
    
    Parameters
    ----------
    df : pd.DataFrame
        Input dataframe (already cleaned)
    y_var : str
        Dependent variable name
    x_vars : list
        List of independent variable names
    cluster_var : str
        Clustering variable (e.g., 'iso3c')
    fe_var : str
        Fixed effect variable (e.g., 'Date')
    B : int
        Number of bootstrap iterations
    bootstrap_type : str
        Bootstrap type ('11' for Webb weights, '31' for Rademacher)
        
    Returns
    -------
    pd.DataFrame
        Bootstrap results
    """
    print(f"\n--- Running Wild Cluster Bootstrap (B={B:,}) ---")
    print(f"Clustering: {cluster_var} | Fixed Effects: {fe_var}")
    
    # Variables to de-mean
    cols_to_demean = [y_var] + x_vars
    
    # Manual de-meaning by fixed effects
    df_demeaned = df.copy()
    df_demeaned[cols_to_demean] = df.groupby(fe_var)[cols_to_demean].transform(
        lambda x: x - x.mean()
    )
    
    # Create formula (no intercept since data is demeaned)
    formula = f"{y_var} ~ {' + '.join(x_vars)} - 1"
    
    # Fit OLS model
    model_sm = smf.ols(formula, data=df_demeaned)
    
    # Convert cluster variable to numeric codes
    cluster_codes = pd.Categorical(df[cluster_var]).codes
    
    # Run wild bootstrap
    try:
        bootstrap_results = wildboottest(
            model_sm,
            cluster=cluster_codes,
            B=B,
            bootstrap_type=bootstrap_type
        )
        
        print("Bootstrap completed successfully")
        return bootstrap_results
        
    except Exception as e:
        print(f"ERROR during bootstrap: {e}")
        raise


def save_bootstrap_results(
    results: pd.DataFrame,
    output_path,
    filename: str
) -> None:
    """
    Save bootstrap results to CSV.
    
    Parameters
    ----------
    results : pd.DataFrame
        Bootstrap results
    output_path : Path
        Output directory
    filename : str
        Output filename
    """
    filepath = output_path / filename
    results.to_csv(filepath)
    print(f"Bootstrap results saved: {filepath}")
