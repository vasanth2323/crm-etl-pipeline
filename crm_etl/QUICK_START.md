# Quick Start Guide

## Opening in VS Code

1. Open VS Code
2. File → Open Folder
3. Navigate to the `crm_etl` folder
4. Click "Select Folder"

## Setting Up

### 1. Install Python Dependencies

Open a terminal in VS Code (Terminal → New Terminal) and run:

```bash
pip install -r requirements.txt
```

### 2. Verify Installation

```bash
python -c "import pandas, sqlalchemy, fuzzywuzzy; print('All dependencies installed!')"
```

## Running the Pipeline

### Option 1: Using VS Code Debugger

1. Press `F5` or go to Run → Start Debugging
2. Select "Test Pipeline" from the dropdown
3. The pipeline will run with sample data

### Option 2: Using Terminal

Run the test script:
```bash
python test_pipeline.py
```

Or run with your own files:
```bash
python main.py sample_data/company_list1.csv sample_data/company_list2.csv
```

## Project Structure

```
crm_etl/
├── .vscode/              # VS Code configuration
│   ├── settings.json     # VS Code settings
│   └── launch.json       # Debug configurations
├── sample_data/          # Sample CSV files
│   ├── company_list1.csv
│   └── company_list2.csv
├── output/               # Generated reports (created after first run)
├── database.py           # Database module
├── data_normalization.py # Data normalization
├── duplicate_detection.py # Duplicate detection logic
├── etl_pipeline.py       # Main ETL pipeline
├── main.py              # Command-line interface
├── test_pipeline.py     # Test script
├── requirements.txt     # Python dependencies
├── README.md           # Full documentation
├── SOLUTION.md         # Detailed solution explanation
└── SOLUTION_SUMMARY.md # Solution summary
```

## Output Files

After running the pipeline, check the `output/` folder for:
- `status_report_YYYYMMDD_HHMMSS.csv` - Status of all records
- `duplicate_report_YYYYMMDD_HHMMSS.csv` - All duplicate pairs

## Next Steps

1. Review the README.md for detailed documentation
2. Check SOLUTION.md for methodology explanation
3. Modify thresholds in `duplicate_detection.py` if needed
4. Add your own CSV files to test

