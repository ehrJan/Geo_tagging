"""
Utility functions for panel data analysis.
Contains data preprocessing, trimming, and helper functions.
"""
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Tuple, Optional


def load_and_preprocess_data(
    filepath: str,
    min_cluster_size: int = 10,
    cluster_var: str = 'iso3c'
) -> pd.DataFrame:
    """
    Load data and apply basic preprocessing.
    
    Parameters
    ----------
    filepath : str
        Path to the CSV file
    min_cluster_size : int
        Minimum number of observations per cluster
    cluster_var : str
        Clustering variable name
        
    Returns
    -------
    pd.DataFrame
        Preprocessed dataframe
    """
    print(f"Loading data from: {filepath}")
    df = pd.read_csv(filepath)
    print(f"Loaded {len(df):,} rows")
    
    # Remove duplicates
    df.drop_duplicates(inplace=True)
    print(f"After removing duplicates: {len(df):,} rows")
    
    # Filter small clusters
    cluster_counts = df[cluster_var].value_counts()
    valid_clusters = cluster_counts[cluster_counts >= min_cluster_size].index
    df = df[df[cluster_var].isin(valid_clusters)]
    print(f"After filtering clusters with <{min_cluster_size} obs: {len(df):,} rows")
    print(f"Remaining {cluster_var} groups: {len(valid_clusters)}")
    
    return df


def trim_country_outliers(
    group: pd.DataFrame,
    outcome_var: str = 'net_monthly_change',
    lower_q: float = 0.01,
    upper_q: float = 0.99
) -> pd.DataFrame:
    """
    Trim extreme values within a group.
    
    Parameters
    ----------
    group : pd.DataFrame
        Group dataframe
    outcome_var : str
        Variable to trim
    lower_q : float
        Lower quantile threshold
    upper_q : float
        Upper quantile threshold
        
    Returns
    -------
    pd.DataFrame
        Trimmed group
    """
    lower_bound = group[outcome_var].quantile(lower_q)
    upper_bound = group[outcome_var].quantile(upper_q)
    
    if pd.isna(lower_bound) or pd.isna(upper_bound):
        return group
    
    return group[
        (group[outcome_var] >= lower_bound) &
        (group[outcome_var] <= upper_bound)
    ]


def apply_trimming(
    df: pd.DataFrame,
    outcome_var: str,
    percentile: float,
    cluster_var: str = 'iso3c'
) -> pd.DataFrame:
    """
    Apply percentile trimming by cluster.
    
    Parameters
    ----------
    df : pd.DataFrame
        Input dataframe
    outcome_var : str
        Outcome variable to trim
    percentile : float
        Percentile for trimming (e.g., 0.01 for 1%)
    cluster_var : str
        Clustering variable
        
    Returns
    -------
    pd.DataFrame
        Trimmed dataframe
    """
    print(f"Applying {percentile:.1%} / {1-percentile:.1%} trim on '{outcome_var}'...")
    
    df_trimmed = df.groupby(cluster_var, group_keys=False).apply(
        trim_country_outliers,
        outcome_var=outcome_var,
        lower_q=percentile,
        upper_q=1-percentile
    )
    
    print(f"Rows after trimming: {len(df_trimmed):,}")
    return df_trimmed


def remove_singletons(
    df: pd.DataFrame,
    cluster_var: str = 'iso3c'
) -> pd.DataFrame:
    """
    Remove singleton clusters (groups with <2 observations).
    
    Parameters
    ----------
    df : pd.DataFrame
        Input dataframe
    cluster_var : str
        Clustering variable
        
    Returns
    -------
    pd.DataFrame
        Dataframe without singletons
    """
    cluster_counts = df[cluster_var].value_counts()
    small_clusters = cluster_counts[cluster_counts < 2].index
    
    if len(small_clusters) > 0:
        print(f"WARNING: Removing {len(small_clusters)} singleton clusters")
        print(f"Singleton groups: {list(small_clusters)}")
        df = df[~df[cluster_var].isin(small_clusters)]
        print(f"Rows after removing singletons: {len(df):,}")
    else:
        print("No singleton clusters found")
    
    return df


def create_output_directories(base_path: Path) -> Tuple[Path, Path]:
    """
    Create output directories for results and plots.
    
    Parameters
    ----------
    base_path : Path
        Base output path
        
    Returns
    -------
    Tuple[Path, Path]
        (results_path, plots_path)
    """
    results_path = base_path / "results"
    plots_path = base_path / "plots"
    
    results_path.mkdir(parents=True, exist_ok=True)
    plots_path.mkdir(parents=True, exist_ok=True)
    
    return results_path, plots_path


def create_ens_interactions(
    df: pd.DataFrame,
    ens_filepath: str,
    base_vars: list
) -> pd.DataFrame:
    """
    Create ENS (Ethereum Name Service) interaction variables.
    
    Parameters
    ----------
    df : pd.DataFrame
        Input dataframe with wallet_address column
    ens_filepath : str
        Path to ENS address file
    base_vars : list
        Base variables to create interactions for
        
    Returns
    -------
    pd.DataFrame
        Dataframe with ENS interaction variables
    """
    print("Loading ENS addresses...")
    ens_df = pd.read_csv(ens_filepath, usecols=['Ethereum_Address'])
    ens_addresses = set(ens_df['Ethereum_Address'].dropna().str.lower())
    
    # Create indicator variable
    df['is_ens'] = np.where(df['wallet_address'].isin(ens_addresses), 1, 0)
    print(f"ENS wallets: {df['is_ens'].sum():,} ({df['is_ens'].mean():.2%})")
    
    # Create interactions
    for var in base_vars:
        interaction_name = f"{var}_ens"
        df[interaction_name] = df[var] * df['is_ens']
    
    return df


def generate_file_tag(percentile: float, crv_type: str, suffix: str = "") -> str:
    """
    Generate standardized filename tag.
    
    Parameters
    ----------
    percentile : float
        Trimming percentile
    crv_type : str
        Covariance type (e.g., 'CRV1')
    suffix : str
        Additional suffix for filename
        
    Returns
    -------
    str
        Filename tag
    """
    percentile_str = str(percentile).replace('.', '_')
    tag = f"trim_{percentile_str}_{crv_type}"
    
    if suffix:
        tag = f"{tag}_{suffix}"
    
    return tag
