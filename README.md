# Data Analysis Project

This project implements a complete data analysis pipeline, from data acquisition to PowerPoint presentation generation.

## Project Structure

```
tranquilo_project/
│
├─ fetch_data.py        # Data acquisition module
├─ clean_and_load.py    # Data preprocessing module
├─ analysis.py          # Data analysis module
├─ create_visuals.py    # Data visualization module
├─ generate_ppt.py      # PowerPoint generation module
├─ run_all.py           # Main execution script
├─ notebook.ipynb       # Interactive analysis notebook
└─ README.md           # This file
```

## Requirements

- Python 3.8+
- pandas
- numpy
- plotly
- python-pptx
- requests

Install dependencies using:

```bash
pip install -r requirements.txt
```

## Usage

### Using Individual Modules

1. **Fetch Data**:
   ```python
   from fetch_data import fetch_data
   data = fetch_data(source_config)
   ```

2. **Clean and Load Data**:
   ```python
   from clean_and_load import clean_data, load_data
   cleaned_data = clean_data(raw_data)
   ```

3. **Analyze Data**:
   ```python
   from analysis import analyze_data
   results = analyze_data(cleaned_data)
   ```

4. **Create Visualizations**:
   ```python
   from create_visuals import create_plots
   plots = create_plots(cleaned_data)
   ```


### Running the Complete Pipeline

To run the entire analysis pipeline:

```bash
python run_all.py
```

### Interactive Analysis

Open `notebook.ipynb` in Jupyter Notebook or VS Code to interactively explore the data and analysis process.

## Output Structure

- `output/`
  - `cleaned_data.csv` - Preprocessed data
  - `plots/` - Generated visualizations
  - `presentation.pptx` - Final PowerPoint presentation

## Development

### Running Tests

```bash
pytest tests/
```

### Adding New Features

1. Implement new functionality in the appropriate module
2. Add tests in the `tests/` directory
3. Update documentation
4. Update the notebook with examples

## Troubleshooting

Common issues and solutions:

- **Network Errors**: Check internet connection for data fetching
- **Missing Columns**: Verify data source format matches expected schema
- **Memory Issues**: For large datasets, use chunking in `clean_and_load.py`

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit changes
4. Push to the branch
5. Create a Pull Request