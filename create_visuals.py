"""
This module creates visualizations for the remarkable trees dataset.
It generates an interactive map of tree locations and statistical plots
of tree characteristics.
"""

import folium
import pandas as pd
from folium.plugins import MarkerCluster
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from typing import Dict, Any, Optional

def load_data(file_path: str = "output/arbres_clean.csv") -> pd.DataFrame:
    """
    Load cleaned data from CSV.
    
    Args:
        file_path (str): Path to the cleaned data CSV
        
    Returns:
        pd.DataFrame: Loaded data
    """
    return pd.read_csv(file_path)

def create_interactive_map(df: pd.DataFrame, 
                         center: list = [48.8566, 2.3522],
                         zoom: int = 12) -> folium.Map:
    """
    Create an interactive map with tree locations.
    
    Args:
        df (pd.DataFrame): Data containing tree locations
        center (list): Map center coordinates [lat, lon]
        zoom (int): Initial zoom level
        
    Returns:
        folium.Map: Interactive map object
    """
    # Create base map
    m = folium.Map(location=center, zoom_start=zoom)
    mc = MarkerCluster().add_to(m)
    
    # Add markers for each tree
    for _, r in df.dropna(subset=['lat', 'lon']).iterrows():
        popup = f"{r['species']} - {r['height']} m"
        radius = 3 + (0 if pd.isna(r['height']) else min(8, r['height']/2))
        folium.CircleMarker(
            location=[r['lat'], r['lon']],
            radius=radius,
            popup=popup,
            color='green',
            fill=True
        ).add_to(mc)
    
    return m

def create_species_height_boxplot(df: pd.DataFrame, 
                                top_n: int = 10,
                                figsize: tuple = (12, 6)) -> plt.Figure:
    """
    Create boxplot of heights for top N species.
    
    Args:
        df (pd.DataFrame): Input data
        top_n (int): Number of top species to include
        figsize (tuple): Figure size (width, height)
        
    Returns:
        plt.Figure: Generated figure
    """
    # Get top species
    top_species = df['species'].value_counts().head(top_n).index.tolist()
    
    # Create boxplot
    plt.figure(figsize=figsize)
    sns.boxplot(x='species', y='height', data=df[df['species'].isin(top_species)])
    plt.xticks(rotation=45)
    plt.title(f"Height Distribution by Top {top_n} Species")
    
    return plt.gcf()

def save_visualizations(map_obj: folium.Map, 
                       boxplot_fig: plt.Figure,
                       output_dir: str = "output/plots") -> Dict[str, str]:
    """
    Save all visualizations to files.
    
    Args:
        map_obj (folium.Map): Interactive map to save
        boxplot_fig (plt.Figure): Boxplot figure to save
        output_dir (str): Directory to save visualizations
        
    Returns:
        Dict[str, str]: Paths to saved files
    """
    # Create output directory
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Save map
    map_path = output_path / "map_arbres.html"
    map_obj.save(str(map_path))
    
    # Save boxplot
    boxplot_path = output_path / "box_height_species.png"
    boxplot_fig.savefig(boxplot_path, bbox_inches='tight')
    plt.close()
    
    return {
        "map": str(map_path),
        "boxplot": str(boxplot_path)
    }

def create_plots(df: Optional[pd.DataFrame] = None) -> Dict[str, str]:
    """
    Create all visualizations for the dataset.
    
    Args:
        df (Optional[pd.DataFrame]): Input data or None to load from file
        
    Returns:
        Dict[str, str]: Paths to generated visualizations
    """
    # Load data if not provided
    if df is None:
        df = load_data()
    
    # Create visualizations
    map_obj = create_interactive_map(df)
    boxplot_fig = create_species_height_boxplot(df)
    
    # Save and return paths
    paths = save_visualizations(map_obj, boxplot_fig)
    
    print(f"Map saved to {paths['map']}")
    print(f"Boxplot saved to {paths['boxplot']}")
    
    return paths

if __name__ == "__main__":
    create_plots()