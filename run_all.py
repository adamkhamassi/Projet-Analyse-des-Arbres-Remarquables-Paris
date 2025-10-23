"""
Main script to run the entire data analysis workflow.

This script orchestrates the execution of all components in sequence:
1. fetch_data.py: Data fetching from OpenData Paris
2. clean_and_load.py: Data cleaning and preprocessing
3. analysis.py: Statistical analysis
4. create_visuals.py: Visualization generation
5. generate_ppt.py: PowerPoint presentation creation
"""

import os
import sys
import subprocess
import logging
from pathlib import Path
from typing import List, Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def setup_environment() -> None:
    """Create necessary directories for the project."""
    directories = ['output', 'output/raw', 'output/plots']
    for dir_path in directories:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
    logger.info("Project directories created")

def run_script(script_name: str) -> bool:
    """
    Run a Python script and handle its execution.
    
    Args:
        script_name (str): Name of the script to run
        
    Returns:
        bool: True if script executed successfully, False otherwise
    """
    logger.info(f"Running {script_name}")
    try:
        result = subprocess.run(
            [sys.executable, script_name],
            check=True,
            capture_output=True,
            text=True
        )
        logger.info(f"{script_name} completed successfully")
        if result.stdout:
            logger.info(f"Output: {result.stdout}")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"Error running {script_name}")
        logger.error(f"Exit code: {e.returncode}")
        if e.stdout:
            logger.error(f"Output: {e.stdout}")
        if e.stderr:
            logger.error(f"Error: {e.stderr}")
        return False

def run_pipeline(steps: Optional[List[str]] = None) -> bool:
    """
    Run the complete analysis pipeline.
    
    Args:
        steps (Optional[List[str]]): List of scripts to run in order
        
    Returns:
        bool: True if all steps completed successfully, False otherwise
    """
    if steps is None:
        steps = [
            'fetch_data.py',
            'clean_and_load.py',
            'analysis.py',
            'create_visuals.py',
            'generate_ppt.py'
        ]
    
    # Set up project environment
    setup_environment()
    
    # Run each step in sequence
    for script in steps:
        if not run_script(script):
            logger.error(f"Pipeline failed at {script}")
            return False
    
    logger.info("Pipeline completed successfully")
    return True

if __name__ == "__main__":
    success = run_pipeline()
    sys.exit(0 if success else 1)