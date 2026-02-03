"""
Main analysis script: Base panel model estimation.

This script estimates a panel data model with country and time fixed effects,
examining the relationship between net monthly crypto flows and macroeconomic
variables including inflation, exchange rate volatility, and crypto market conditions.
"""
import pandas as pd
from pathlib import Path

import config
from utils import (
    load_and_preprocess_data,
    apply_trimming,
    remove_singletons,
    create_output_directories
)
from models import run_full_estimation


def run_base_analysis(
    percentile: float = 0.01,
    run_bootstrap: bool = True,
    bootstrap_iterations: int = 99999
):
    """
    Run base panel model analysis.
    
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
    print("BASE PANEL MODEL ESTIMATION")
    print("="*80)
    
    # 1. Load and preprocess data
    df = load_and_preprocess_data(
        filepath=config.PANEL_DATA_FILE,
        min_cluster_size=config.MIN_CLUSTER_SIZE,
        cluster_var=config.CLUSTER_VAR
    )
    
    # 2. Apply trimming
    df_trimmed = apply_trimming(
        df=df,
        outcome_var='net_monthly_change',
        percentile=percentile,
        cluster_var=config.CLUSTER_VAR
    )
    
    # 3. Define model variables
    outcome_var = 'net_monthly_change'
    model_vars = [outcome_var, config.CLUSTER_VAR, 'Date', 'wallet_address'] + config.BASE_CONTROLS
    
    # 4. Drop missing values
    df_clean = df_trimmed.dropna(subset=model_vars)
    print(f"Rows after dropping NAs: {len(df_clean):,}")
    
    # 5. Remove singleton clusters
    df_final = remove_singletons(df_clean, config.CLUSTER_VAR)
    
    if df_final.empty:
        print("ERROR: No data remaining after preprocessing")
        return None
    
    # 6. Create output directories
    output_path, plot_path = create_output_directories(config.OUTPUT_PATH)
    
    # 7. Run estimation
    model = run_full_estimation(
        df=df_final,
        outcome_var=outcome_var,
        x_vars=config.BASE_CONTROLS,
        fixed_effects=['Date', 'wallet_address'],
        cluster_var=config.CLUSTER_VAR,
        percentile=percentile,
        output_path=output_path,
        plot_path=plot_path,
        vcov_type=config.CRV_TYPE,
        run_bootstrap=run_bootstrap,
        bootstrap_iterations=bootstrap_iterations,
        extract_time_fe=False,
        model_name='base'
    )
    
    return model


def run_sensitivity_analysis():
    """
    Run analysis across multiple trimming percentiles.
    """
    print("\n" + "="*80)
    print("SENSITIVITY ANALYSIS: Multiple Trimming Levels")
    print("="*80 + "\n")
    
    results = {}
    
    for percentile in config.DEFAULT_PERCENTILES:
        print(f"\n{'─'*80}")
        print(f"Running with {percentile:.1%} trimming")
        print(f"{'─'*80}\n")
        
        model = run_base_analysis(
            percentile=percentile,
            run_bootstrap=True,
            bootstrap_iterations=config.DEFAULT_BOOTSTRAP_ITERATIONS
        )
        
        results[percentile] = model
    
    print("\n" + "="*80)
    print("SENSITIVITY ANALYSIS COMPLETE")
    print("="*80)
    
    return results


def main():
    """
    Main execution function.
    """
    # Option 1: Run single analysis
    model = run_base_analysis(
        percentile=0.01,
        run_bootstrap=True,
        bootstrap_iterations=99999
    )
    
    # Option 2: Run sensitivity analysis (uncomment to use)
    # results = run_sensitivity_analysis()
    
    print("\n" + "="*80)
    print("ANALYSIS COMPLETE")
    print("="*80)


if __name__ == "__main__":
    main()
