"""
Model estimation functions using pyfixest.
Contains functions for different model specifications.
"""
import pandas as pd
import numpy as np
from pyfixest.estimation import feols
import matplotlib.pyplot as plt
from pathlib import Path
from typing import Optional, Tuple

from bootstrap import run_wild_cluster_bootstrap, save_bootstrap_results
from utils import generate_file_tag


def estimate_base_model(
    df: pd.DataFrame,
    outcome_var: str,
    x_vars: list,
    fixed_effects: list,
    cluster_var: str,
    vcov_type: str = 'CRV1',
    fixef_maxiter: int = 500000,
    fixef_tol: float = 1e-06
) -> feols:
    """
    Estimate base fixed effects model.
    
    Parameters
    ----------
    df : pd.DataFrame
        Input dataframe
    outcome_var : str
        Dependent variable
    x_vars : list
        Independent variables
    fixed_effects : list
        Fixed effect variables (e.g., ['Date', 'wallet_address'])
    cluster_var : str
        Clustering variable for standard errors
    vcov_type : str
        Variance-covariance estimator type
    fixef_maxiter : int
        Maximum iterations for fixed effects
    fixef_tol : float
        Convergence tolerance for fixed effects
        
    Returns
    -------
    feols
        Fitted model object
    """
    # Build formula
    x_formula = ' + '.join(x_vars)
    fe_formula = ' + '.join(fixed_effects)
    formula = f"{outcome_var} ~ {x_formula} | {fe_formula}"
    
    print(f"\nEstimating model: {outcome_var} ~ {len(x_vars)} controls | {fe_formula}")
    print(f"Observations: {len(df):,}")
    
    # Estimate model
    model = feols(
        fml=formula,
        data=df,
        vcov={vcov_type: cluster_var},
        fixef_maxiter=fixef_maxiter,
        fixef_tol=fixef_tol
    )
    
    print("\n" + "="*70)
    print("MODEL RESULTS")
    print("="*70)
    print(model.summary())
    
    return model


def save_model_results(
    model: feols,
    output_path: Path,
    file_tag: str
) -> None:
    """
    Save model coefficients to CSV.
    
    Parameters
    ----------
    model : feols
        Fitted model
    output_path : Path
        Output directory
    file_tag : str
        Filename tag
    """
    results_df = model.tidy()
    filepath = output_path / f"coefficients_{file_tag}.csv"
    results_df.to_csv(filepath, index=False)
    print(f"Coefficients saved: {filepath}")


def extract_fixed_effects(
    model: feols,
    fe_var: str,
    output_path: Path,
    file_tag: str
) -> Optional[pd.DataFrame]:
    """
    Extract and save fixed effects estimates.
    
    Parameters
    ----------
    model : feols
        Fitted model
    fe_var : str
        Fixed effect variable to extract (e.g., 'Date')
    output_path : Path
        Output directory
    file_tag : str
        Filename tag
        
    Returns
    -------
    pd.DataFrame or None
        Fixed effects estimates if available
    """
    print(f"\nExtracting fixed effects for: {fe_var}")
    
    try:
        fixed_effects_dict = model.fixef()
        
        # Handle different possible keys
        fe_key = None
        for key in [fe_var, f'C({fe_var})']:
            if key in fixed_effects_dict:
                fe_key = key
                break
        
        if fe_key is None:
            print(f"WARNING: '{fe_var}' not found in fixed effects")
            print(f"Available keys: {list(fixed_effects_dict.keys())}")
            return None
        
        # Extract fixed effects
        raw_fe_data = fixed_effects_dict[fe_key]
        
        # Convert to DataFrame
        if isinstance(raw_fe_data, dict):
            fe_df = pd.DataFrame(
                list(raw_fe_data.items()),
                columns=[fe_var, 'estimate']
            )
        else:
            fe_df = raw_fe_data.reset_index()
            fe_df.columns = [fe_var, 'estimate']
        
        # Save
        filepath = output_path / f"fixed_effects_{fe_var}_{file_tag}.csv"
        fe_df.to_csv(filepath, index=False)
        print(f"Fixed effects saved: {filepath}")
        
        return fe_df
        
    except Exception as e:
        print(f"ERROR extracting fixed effects: {e}")
        return None


def create_diagnostic_plots(
    model: feols,
    output_path: Path,
    file_tag: str,
    title_suffix: str = ""
) -> Tuple[pd.DataFrame, Path]:
    """
    Create residual diagnostic plots and save data.
    
    Parameters
    ----------
    model : feols
        Fitted model
    output_path : Path
        Output directory for plots
    file_tag : str
        Filename tag
    title_suffix : str
        Additional text for plot title
        
    Returns
    -------
    Tuple[pd.DataFrame, Path]
        (plot_data, plot_filepath)
    """
    print("\nGenerating diagnostic plots...")
    
    # Get residuals and fitted values
    residuals = model.resid()
    fitted = model.predict()
    
    # Create plot data
    plot_data = pd.DataFrame({
        'fitted_values': fitted,
        'residuals': residuals
    })
    
    # Save plot data
    data_filepath = output_path / f"plot_data_{file_tag}.csv"
    plot_data.to_csv(data_filepath, index=False)
    print(f"Plot data saved: {data_filepath}")
    
    # Create residual plot
    plt.figure(figsize=(10, 6))
    plt.scatter(fitted, residuals, alpha=0.5, s=10, color='steelblue', label='Residuals')
    plt.axhline(y=0, color='red', linestyle='--', linewidth=1.5, label='Zero line')
    plt.xlabel('Fitted Values', fontsize=11)
    plt.ylabel('Residuals', fontsize=11)
    plt.title(f'Residual Plot{title_suffix}', fontsize=13, fontweight='bold')
    plt.legend()
    plt.grid(True, linestyle=':', alpha=0.6)
    plt.tight_layout()
    
    # Save plot
    plot_filepath = output_path / f"residuals_{file_tag}.png"
    plt.savefig(plot_filepath, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Residual plot saved: {plot_filepath}")
    
    return plot_data, plot_filepath


def run_full_estimation(
    df: pd.DataFrame,
    outcome_var: str,
    x_vars: list,
    fixed_effects: list,
    cluster_var: str,
    percentile: float,
    output_path: Path,
    plot_path: Path,
    vcov_type: str = 'CRV1',
    run_bootstrap: bool = False,
    bootstrap_iterations: int = 999,
    extract_time_fe: bool = False,
    model_name: str = "base"
) -> Optional[feols]:
    """
    Run complete estimation workflow: model, diagnostics, bootstrap.
    
    Parameters
    ----------
    df : pd.DataFrame
        Clean input data
    outcome_var : str
        Dependent variable
    x_vars : list
        Independent variables
    fixed_effects : list
        Fixed effect variables
    cluster_var : str
        Clustering variable
    percentile : float
        Trimming percentile (for file naming)
    output_path : Path
        Results output directory
    plot_path : Path
        Plots output directory
    vcov_type : str
        Variance-covariance type
    run_bootstrap : bool
        Whether to run bootstrap inference
    bootstrap_iterations : int
        Number of bootstrap iterations
    extract_time_fe : bool
        Whether to extract time fixed effects
    model_name : str
        Model name for file naming
        
    Returns
    -------
    feols or None
        Fitted model object
    """
    try:
        # Generate file tag
        file_tag = generate_file_tag(percentile, vcov_type, model_name)
        
        # 1. Estimate model
        model = estimate_base_model(
            df=df,
            outcome_var=outcome_var,
            x_vars=x_vars,
            fixed_effects=fixed_effects,
            cluster_var=cluster_var,
            vcov_type=vcov_type
        )
        
        # 2. Save coefficients
        save_model_results(model, output_path, file_tag)
        
        # 3. Extract time fixed effects (if requested)
        if extract_time_fe and 'Date' in fixed_effects:
            extract_fixed_effects(model, 'Date', output_path, file_tag)
        
        # 4. Create diagnostic plots
        create_diagnostic_plots(
            model=model,
            output_path=plot_path,
            file_tag=file_tag,
            title_suffix=f" (Trim: {percentile:.1%})"
        )
        
        # 5. Bootstrap inference (if requested)
        if run_bootstrap:
            # Determine FE variable for de-meaning
            fe_var = 'Date' if 'Date' in fixed_effects else fixed_effects[0]
            
            bootstrap_results = run_wild_cluster_bootstrap(
                df=df,
                y_var=outcome_var,
                x_vars=x_vars,
                cluster_var=cluster_var,
                fe_var=fe_var,
                B=bootstrap_iterations,
                bootstrap_type='31'
            )
            
            save_bootstrap_results(
                bootstrap_results,
                output_path,
                f"bootstrap_{file_tag}.csv"
            )
        
        return model
        
    except Exception as e:
        print(f"\nERROR during estimation: {e}")
        import traceback
        traceback.print_exc()
        return None
