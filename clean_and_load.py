"""
This module handles data cleaning and loading operations for remarkable trees data.
It processes raw data from OpenData Paris, standardizes column names,
and performs data cleaning and type conversion.
"""

import pandas as pd
import sqlite3
import os
import numpy as np
from pathlib import Path
from typing import Dict, Optional, Tuple

def detect_columns(df: pd.DataFrame) -> Tuple[list, Dict[str, str]]:
    """
    Detect relevant columns in the dataset and create mapping.
    
    Args:
        df (pd.DataFrame): Raw dataframe
        
    Returns:
        Tuple[list, Dict[str, str]]: Candidate columns and column mapping
    """
    # Detect useful columns that are commonly present
    candidates = [c for c in df.columns if c.lower() in (
        'libellefrancais', 'essence', 'espece', 'hauteurtot', 'diametre',
        'geo_point_2d', 'geo_shape', 'arrondissement', 'commune'
    )]
    
    # Create column mapping
    mapping = {}
    for c in df.columns:
        lc = c.lower()
        if 'haute' in lc or 'height' in lc: mapping['height'] = c
        if 'diam' in lc or 'diametre' in lc: mapping['diameter'] = c
        if 'essence' in lc or 'libell' in lc or 'species' in lc: mapping['species'] = c
        if 'arrond' in lc: mapping['arrondissement'] = c
        if 'geo_point_2d' in lc or 'geo' in lc: mapping['geo'] = c
    
    print("Colonnes candidates:", candidates)
    print("Mapping detected:", mapping)
    return candidates, mapping

def process_geo_data(df: pd.DataFrame, geo_col: str) -> Tuple[pd.Series, pd.Series]:
    """
    Process geographic coordinates from the data.
    
    Args:
        df (pd.DataFrame): Input dataframe
        geo_col (str): Name of the geography column
        
    Returns:
        Tuple[pd.Series, pd.Series]: Latitude and longitude series
    """
    if geo_col in df.columns:
        # Parse coordinates from string format "[48.8,2.3]" or "48.8,2.3"
        geo = df[geo_col].astype(str).str.extract(r'([0-9\.\-]+)[, ]+\s*([0-9\.\-]+)')
        if geo.shape[1] == 2:
            lat = pd.to_numeric(geo[0], errors='coerce')
            lon = pd.to_numeric(geo[1], errors='coerce')
            return lat, lon
    return pd.Series(np.nan), pd.Series(np.nan)

def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and process the raw trees data.
    
    Args:
        df (pd.DataFrame): Raw data to clean
        
    Returns:
        pd.DataFrame: Cleaned and processed data
    """
    # Detect columns and create mapping
    _, mapping = detect_columns(df)
    
    # Create new dataframe with standardized columns
    df_clean = pd.DataFrame()
    
    # Extract and process columns
    df_clean['species'] = df[mapping.get('species')] if mapping.get('species') else df[df.columns[0]]
    df_clean['height'] = pd.to_numeric(df[mapping.get('height')], errors='coerce') if mapping.get('height') else np.nan
    df_clean['diameter'] = pd.to_numeric(df[mapping.get('diameter')], errors='coerce') if mapping.get('diameter') else np.nan
    df_clean['arrondissement'] = df[mapping.get('arrondissement')] if mapping.get('arrondissement') else None
    
    # Process geographic coordinates
    if mapping.get('geo'):
        df_clean['lat'], df_clean['lon'] = process_geo_data(df, mapping['geo'])
    else:
        df_clean['lat'], df_clean['lon'] = np.nan, np.nan
    
    # Clean up species names
    df_clean['species'] = df_clean['species'].astype(str).str.strip().str.title()
    
    # Impute missing heights with median by species
    df_clean['height'] = df_clean['height'].astype(float)
    df_clean['height'] = df_clean.groupby('species')['height'].transform(lambda x: x.fillna(x.median()))
    
    return df_clean

def load_data(file_path: str) -> pd.DataFrame:
    """
    Load data from CSV file.
    
    Args:
        file_path (str): Path to the CSV file
        
    Returns:
        pd.DataFrame: Loaded data
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"{file_path} manquant. Lance d'abord fetch_data.py")
    return pd.read_csv(file_path, dtype=str)

def save_data(df: pd.DataFrame, output_dir: str = "output") -> None:
    """
    Save processed data to CSV and SQLite.
    
    Args:
        df (pd.DataFrame): Data to save
        output_dir (str): Directory to save the outputs
    """
    # Create output directory
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Save CSV
    csv_path = output_path / "arbres_clean.csv"
    df.to_csv(csv_path, index=False, encoding='utf-8')
    
    # Save to SQLite
    db_path = output_path / "paris_arbres.db"
    conn = sqlite3.connect(db_path)
    df.to_sql('arbres_clean', conn, if_exists='replace', index=False)
    conn.close()
    
    print(f"Cleaning done and saved to {csv_path} and {db_path}")

if __name__ == "__main__":
    # Load raw data
    raw_data = load_data("output/raw/arbres_remarquables_raw.csv")
    
    # Clean data
    cleaned_data = clean_data(raw_data)
    
    # Save processed data
    save_data(cleaned_data)