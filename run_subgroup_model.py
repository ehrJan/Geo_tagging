"""
Analysis script: Subgroup analysis with ENS interactions.

Examines heterogeneous effects between ENS (Ethereum Name Service) holders
and non-ENS wallets by including interaction terms.
"""
import pandas as pd
from pathlib import Path

import config
from utils import (
    load_and_preprocess_data,
    apply_trimming,
    remove_singletons,
    create_output_directories,
    create_ens_interactions
)
from models import run_full_estimation


def run_subgroup_analysis(
    percentile: float = 0.01,
    run_bootstrap: bool = True,
    bootstrap_iterations: int = 99999
):
    """
    Run panel model with ENS interaction terms.
    
    This model includes both base effects and ENS interactions to test
    whether the relationship between macro variables and crypto flows
    differs between ENS and non-ENS wallet holders.
    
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
    print("SUBGROUP ANALYSIS: ENS vs Non-ENS Wallets")
    print("="*80)
    
    # 1. Load and preprocess data
    df = load_and_preprocess_data(
        filepath=config.PANEL_DATA_FILE,
        min_cluster_size=config.MIN_CLUSTER_SIZE,
        cluster_var=config.CLUSTER_VAR
    )
    
    # 2. Create ENS interaction variables
    df = create_ens_interactions(
        df=df,
        ens_filepath=config.ENS_DATA_FILE,
        base_vars=config.BASE_CONTROLS
    )
    
    # 3. Apply trimming
    df_trimmed = apply_trimming(
        df=df,
        outcome_var='net_monthly_change',
        percentile=percentile,
        cluster_var=config.CLUSTER_VAR
    )
    
    # 4. Define model variables (base + ENS interactions)
    outcome_var = 'net_monthly_change'
    all_x_vars = config.ENS_INTERACTIONS + config.BASE_CONTROLS
    model_vars = [outcome_var, config.CLUSTER_VAR, 'Date', 'wallet_address'] + all_x_vars
    
    # 5. Drop missing values
    df_clean = df_trimmed.dropna(subset=model_vars)
    print(f"Rows after dropping NAs: {len(df_clean):,}")
    
    # 6. Remove singleton clusters
    df_final = remove_singletons(df_clean, config.CLUSTER_VAR)
    
    if df_final.empty:
        print("ERROR: No data remaining after preprocessing")
        return None
    
    # 7. Create output directories
    output_path, plot_path = create_output_directories(config.OUTPUT_PATH)
    
    # 8. Run estimation with both base and interaction terms
    model = run_full_estimation(
        df=df_final,
        outcome_var=outcome_var,
        x_vars=all_x_vars,
        fixed_effects=['Date', 'wallet_address'],
        cluster_var=config.CLUSTER_VAR,
        percentile=percentile,
        output_path=output_path,
        plot_path=plot_path,
        vcov_type=config.CRV_TYPE,
        run_bootstrap=run_bootstrap,
        bootstrap_iterations=bootstrap_iterations,
        extract_time_fe=False,
        model_name='ens_interactions'
    )
    
    return model


def main():
    """
    Main execution function.
    """
    print("\n" + "="*80)
    print("RUNNING ENS SUBGROUP ANALYSIS")
    print("="*80 + "\n")
    
    model = run_subgroup_analysis(
        percentile=0.01,
        run_bootstrap=True,
        bootstrap_iterations=99999
    )
    
    print("\n" + "="*80)
    print("ANALYSIS COMPLETE")
    print("="*80)


if __name__ == "__main__":
    main()
