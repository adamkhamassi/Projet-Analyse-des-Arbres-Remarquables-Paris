"""
This module performs statistical analysis on the remarkable trees dataset.
It includes species distribution analysis, height statistics,
and correlation analysis between tree characteristics and location.
"""

import sqlite3
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from scipy import stats
from pathlib import Path
from typing import Dict, Any, Tuple

def load_data(db_path: str = "output/paris_arbres.db") -> pd.DataFrame:
    """
    Load data from SQLite database.
    
    Args:
        db_path (str): Path to the SQLite database
        
    Returns:
        pd.DataFrame: Loaded data
    """
    conn = sqlite3.connect(db_path)
    df = pd.read_sql("SELECT * FROM arbres_clean", conn)
    conn.close()
    return df

def analyze_species_distribution(df: pd.DataFrame) -> Tuple[pd.Series, pd.Series]:
    """
    Analyze species distribution and height statistics.
    
    Args:
        df (pd.DataFrame): Input data
        
    Returns:
        Tuple[pd.Series, pd.Series]: Top 10 species counts and mean heights
    """
    # Top 10 species by count
    top10 = df['species'].value_counts().head(10)
    print("Top 10 species:\n", top10)
    
    # Mean height by species (top 20)
    mean_heights = df.groupby('species')['height'].mean().sort_values(ascending=False).head(20)
    print("\nMean heights by species (top 20):")
    print(mean_heights)
    
    return top10, mean_heights

def analyze_height_distribution(df: pd.DataFrame, output_dir: str = "output/plots") -> str:
    """
    Analyze and plot height distribution.
    
    Args:
        df (pd.DataFrame): Input data
        output_dir (str): Directory to save plots
        
    Returns:
        str: Path to the generated plot
    """
    # Create output directory
    plot_dir = Path(output_dir)
    plot_dir.mkdir(parents=True, exist_ok=True)
    
    # Create height distribution plot
    plt.figure(figsize=(8, 5))
    sns.histplot(df['height'].dropna(), bins=30)
    plt.title("Distribution of Tree Heights")
    plt.xlabel("Height (m)")
    
    # Save plot
    plot_path = plot_dir / "dist_height.png"
    plt.savefig(plot_path, bbox_inches='tight')
    plt.close()
    
    return str(plot_path)

def analyze_spatial_correlation(df: pd.DataFrame) -> Dict[str, float]:
    """
    Analyze correlation between height and arrondissement.
    
    Args:
        df (pd.DataFrame): Input data
        
    Returns:
        Dict[str, float]: Correlation results
    """
    # Convert arrondissement to numeric
    df['arr_num'] = pd.to_numeric(
        df['arrondissement'].astype(str).str.extract(r'(\d+)')[0], 
        errors='coerce'
    )
    
    # Calculate correlation
    corr = df[['height', 'arr_num']].dropna()
    if len(corr) > 10:
        r, p = stats.pearsonr(corr['height'], corr['arr_num'])
        print(f"\nPearson height vs arrondissement: r={r:.3f}, p={p:.4f}")
        return {"correlation": r, "p_value": p}
    return {"correlation": None, "p_value": None}

def analyze_data(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Perform complete analysis of the tree data.
    
    Args:
        df (pd.DataFrame): Data to analyze
        
    Returns:
        Dict[str, Any]: Analysis results
    """
    print("Dataset size:", len(df))
    print("\nDescriptive statistics:")
    print(df.describe(include='all'))
    
    # Species analysis
    top10, mean_heights = analyze_species_distribution(df)
    
    # Height distribution
    height_plot = analyze_height_distribution(df)
    
    # Spatial correlation
    correlation = analyze_spatial_correlation(df)
    
    # Save summary statistics
    summary_path = Path("output") / "species_summary.csv"
    summary = df.groupby('species').agg(
        count=('species', 'size'),
        mean_height=('height', 'mean')
    ).sort_values('count', ascending=False)
    summary.to_csv(summary_path)
    
    return {
        "dataset_size": len(df),
        "top_10_species": top10.to_dict(),
        "mean_heights": mean_heights.to_dict(),
        "correlation_stats": correlation,
        "height_distribution_plot": height_plot,
        "summary_file": str(summary_path)
    }

if __name__ == "__main__":
    # Load data
    df = load_data()
    
    # Perform analysis
    results = analyze_data(df)
    
    print("\nAnalysis complete. Results saved to output directory.")