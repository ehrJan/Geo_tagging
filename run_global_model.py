"""
Analysis script: Global macroeconomic model.

Examines the impact of global financial conditions on crypto flows,
including crisis events (Terra collapse, FTX collapse), VIX volatility,
and Federal Reserve policy.
"""
import pandas as pd
import numpy as np
from pathlib import Path

import config
from utils import (
    load_and_preprocess_data,
    apply_trimming,
    remove_singletons,
    create_output_directories
)
from models import run_full_estimation


def create_event_dummies(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create dummy variables for crisis events.
    
    Parameters
    ----------
    df : pd.DataFrame
        Input dataframe with Date column
        
    Returns
    -------
    pd.DataFrame
        Dataframe with event dummies
    """
    df['Date'] = pd.to_datetime(df['Date'])
    
    # Terra Luna collapse (May 2022)
    df['D_Terra'] = np.where(
        (df['Date'].dt.year == 2022) & (df['Date'].dt.month == 5),
        1, 0
    )
    
    # FTX collapse (November 2022)
    df['D_FTX'] = np.where(
        (df['Date'].dt.year == 2022) & (df['Date'].dt.month == 11),
        1, 0
    )
    
    print(f"Event dummies created:")
    print(f"  Terra (May 2022): {df['D_Terra'].sum():,} observations")
    print(f"  FTX (Nov 2022): {df['D_FTX'].sum():,} observations")
    
    return df


def run_global_analysis(
    percentile: float = 0.05,
    run_bootstrap: bool = True,
    bootstrap_iterations: int = 9999
):
    """
    Run global macroeconomic model.
    
    This model focuses on global financial conditions rather than
    country-specific variables, including crisis events, market volatility,
    and Federal Reserve policy.
    
    Parameters
    ----------
    percentile : float
        Percentile for outlier trimming
    run_bootstrap : bool
        Whether to run bootstrap inference
    bootstrap_iterations : int
        Number of bootstrap iterations
    """
    print("="*80)
    print("GLOBAL MACROECONOMIC MODEL")
    print("="*80)
    
    # 1. Load and preprocess data
    df = load_and_preprocess_data(
        filepath=config.GLOBAL_DATA_FILE,
        min_cluster_size=config.MIN_CLUSTER_SIZE,
        cluster_var=config.CLUSTER_VAR
    )
    
    # 2. Create event dummy variables
    df = create_event_dummies(df)
    
    # 3. Apply trimming
    df_trimmed = apply_trimming(
        df=df,
        outcome_var='net_monthly_change',
        percentile=percentile,
        cluster_var=config.CLUSTER_VAR
    )
    
    # 4. Define model variables
    outcome_var = 'net_monthly_change'
    model_vars = [outcome_var, config.CLUSTER_VAR, 'wallet_address'] + config.GLOBAL_CONTROLS
    
    # 5. Drop missing values
    df_clean = df_trimmed.dropna(subset=model_vars)
    print(f"Rows after dropping NAs: {len(df_clean):,}")
    
    # 6. Remove singleton clusters
    df_final = remove_singletons(df_clean, config.CLUSTER_VAR)
    
    if df_final.empty:
        print("ERROR: No data remaining after preprocessing")
        return None
    
    # 7. Create output directories
    output_path = config.GLOBAL_OUTPUT_PATH / "results"
    plot_path = config.GLOBAL_OUTPUT_PATH / "plots"
    output_path.mkdir(parents=True, exist_ok=True)
    plot_path.mkdir(parents=True, exist_ok=True)
    
    print(f"\nOutput directories:")
    print(f"  Results: {output_path}")
    print(f"  Plots: {plot_path}")
    
    # 8. Run estimation (wallet FE only, no time FE for global model)
    model = run_full_estimation(
        df=df_final,
        outcome_var=outcome_var,
        x_vars=config.GLOBAL_CONTROLS,
        fixed_effects=['wallet_address'],  # Only wallet FE
        cluster_var=config.CLUSTER_VAR,
        percentile=percentile,
        output_path=output_path,
        plot_path=plot_path,
        vcov_type=config.CRV_TYPE,
        run_bootstrap=run_bootstrap,
        bootstrap_iterations=bootstrap_iterations,
        extract_time_fe=False,
        model_name='global'
    )
    
    return model


def main():
    """
    Main execution function.
    """
    print("\n" + "="*80)
    print("RUNNING GLOBAL MACROECONOMIC ANALYSIS")
    print("="*80 + "\n")
    
    model = run_global_analysis(
        percentile=0.05,
        run_bootstrap=True,
        bootstrap_iterations=9999
    )
    
    print("\n" + "="*80)
    print("ANALYSIS COMPLETE")
    print("="*80)


if __name__ == "__main__":
    main()
