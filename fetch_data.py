"""
This module fetches remarkable trees data from OpenData Paris.

The data includes information about remarkable trees in Paris,
including their location, species, and characteristics.
"""

import requests
import pandas as pd
import time
import json
from pathlib import Path

DATASET = "arbresremarquablesparis"
ROWS = 10000
BASE = "https://opendata.paris.fr/api/records/1.0/search/"

def fetch_data(source_config=None) -> pd.DataFrame:
    """
    Fetch data from OpenData Paris API.
    
    Returns:
        pd.DataFrame: DataFrame containing remarkable trees data
    """
    params = {
        "dataset": DATASET,
        "rows": ROWS,
        "facet": ["arrondissement"]
    }

    print("Téléchargement des données depuis OpenData Paris ...")
    r = requests.get(BASE, params=params, timeout=30)
    r.raise_for_status()
    data = r.json()

    # Normalize records and extract fields
    records = [rec.get('fields', {}) | {"record_id": rec.get('recordid')} 
              for rec in data.get('records', [])]
    df = pd.json_normalize(records)
    
    return df

def save_raw_data(df: pd.DataFrame, data: dict) -> None:
    """
    Save raw data to CSV and JSON files.
    
    Args:
        df (pd.DataFrame): DataFrame to save as CSV
        data (dict): Raw JSON data to save
    """
    output_dir = Path("output/raw")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Save CSV
    csv_path = output_dir / "arbres_remarquables_raw.csv"
    df.to_csv(csv_path, index=False, encoding='utf-8')
    
    # Save JSON
    json_path = output_dir / "arbres_remarquables_raw.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"Saved {len(df)} records to {csv_path}")

if __name__ == "__main__":
    params = {
        "dataset": DATASET,
        "rows": ROWS,
        "facet": ["arrondissement"]
    }

    print("Téléchargement des données depuis OpenData Paris ...")
    r = requests.get(BASE, params=params, timeout=30)
    r.raise_for_status()
    data = r.json()

    # Normalize records and extract fields
    records = [rec.get('fields', {}) | {"record_id": rec.get('recordid')} 
              for rec in data.get('records', [])]
    df = pd.json_normalize(records)
    
    # Save the data
    save_raw_data(df, data)