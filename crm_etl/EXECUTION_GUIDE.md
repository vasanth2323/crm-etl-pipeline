# Problem Statement & Solution Execution Guide

## 📋 THE PROBLEM

You have a **CRM (Customer Relationship Management) system** with a database containing company information. Your sales team purchased **two lists of companies** from a third-party vendor in CSV format, and they want you to:

### Requirements:
1. ✅ **Identify potential duplicates** in the two list files and send them a list
   - Compare records between the two CSV files
   - Compare records within each CSV file
   - Compare records from both files with existing database companies

2. ✅ **Import non-duplicated data** into the company table without creating duplicates

3. ✅ **Generate a list** of all records with their status (new, duplicate, invalid, etc.)

### Challenge:
Companies can appear with different variations:
- "7-Eleven" vs "7-Eleven, Inc." vs "7-11" vs "711"
- "218 Peachtree Street NW" vs "218 Peachtree St Northwest" vs "218 Peachtree NW"
- "Atlanta, GA 30303" vs "Atlanta, GA" vs incomplete addresses

## 🛠️ THE SOLUTION WE CREATED

We built a **complete ETL (Extract, Transform, Load) pipeline** that:

### Components:
1. **Database Module** (`database.py`)
   - Manages the CRM company table
   - Handles database connections and operations

2. **Data Normalization Module** (`data_normalization.py`)
   - Normalizes company names (removes "Inc.", "LLC", etc.)
   - Normalizes addresses (Street → St, Avenue → Ave, etc.)
   - Parses and standardizes location data

3. **Duplicate Detection Module** (`duplicate_detection.py`)
   - Uses fuzzy string matching to find similar records
   - Compares records using multiple similarity algorithms
   - Identifies duplicates based on configurable thresholds

4. **ETL Pipeline Module** (`etl_pipeline.py`)
   - Orchestrates the entire process
   - Loads CSV files, detects duplicates, imports data, generates reports

5. **Main Script** (`main.py`)
   - Command-line interface to run the pipeline

### How It Works:
1. **Extract**: Reads both CSV files
2. **Transform**: 
   - Normalizes all data
   - Detects duplicates (between lists, within lists, with database)
   - Filters out duplicates
3. **Load**: Imports unique records into database
4. **Report**: Generates status and duplicate reports

## 🚀 HOW TO EXECUTE THE SOLUTION

### Step 1: Open the Project in VS Code

1. Open VS Code
2. Click **File → Open Folder**
3. Navigate to: `C:\Users\ambal\.cursor\crm_etl`
4. Click **Select Folder**

### Step 2: Install Python Dependencies

Open a terminal in VS Code (Terminal → New Terminal) and run:

```bash
pip install -r requirements.txt
```

**What this installs:**
- `pandas` - For CSV file processing
- `sqlalchemy` - For database operations
- `fuzzywuzzy` / `thefuzz` - For fuzzy string matching
- `python-Levenshtein` - For faster string matching
- `usaddress` - For address parsing
- Other supporting libraries

**Expected output:**
```
Successfully installed pandas sqlalchemy fuzzywuzzy ...
```

### Step 3: Test with Sample Data

#### Option A: Using VS Code Debugger (Recommended)

1. Press **F5** or click **Run → Start Debugging**
2. Select **"Test Pipeline"** from the dropdown
3. Watch the output in the Debug Console

#### Option B: Using Terminal

```bash
python test_pipeline.py
```

**What happens:**
- Loads sample CSV files from `sample_data/` folder
- Detects duplicates (7-Eleven variations)
- Creates SQLite database (`crm_database.db`)
- Imports unique records
- Generates reports in `output/` folder

### Step 4: Run with Your Own CSV Files

```bash
python main.py your_file1.csv your_file2.csv
```

**Command-line options:**
```bash
python main.py file1.csv file2.csv \
    --output-dir reports \
    --database postgresql://user:pass@localhost/crmdb
```

### Step 5: Check the Results

After execution, you'll find:

1. **Database**: `crm_database.db` (SQLite file with imported companies)

2. **Status Report**: `output/status_report_YYYYMMDD_HHMMSS.csv`
   - Contains all records from both files
   - Shows status: new, duplicate, invalid, skipped
   - Includes similarity scores for duplicates

3. **Duplicate Report**: `output/duplicate_report_YYYYMMDD_HHMMSS.csv`
   - Lists all duplicate pairs found
   - Shows similarity scores
   - Indicates source (between lists, within list, database match)

## 📊 EXAMPLE EXECUTION

### Input Files:
**company_list1.csv:**
```
Company Name,Address 1,City,State,Zip
7-Eleven,218 Peachtree Street Northwest,Atlanta,GA,30303
Acme Corporation,123 Main Street,New York,NY,10001
```

**company_list2.csv:**
```
Company Name,Address 1,City,State,Zip
7-Eleven, Inc.,218 Peachtree St NW,Atlanta,GA,30303
Tech Solutions,456 Tech Blvd,San Francisco,CA,94102
```

### Execution:
```bash
python main.py company_list1.csv company_list2.csv
```

### Output:
```
============================================================
ETL Pipeline - Company Import Process
============================================================

1. Loading CSV files...
   Loaded 2 records from list1
   Loaded 2 records from list2
   Total records: 4

2. Processing duplicates...
   Detecting duplicates between lists...
   Detecting duplicates within list 1...
   Detecting duplicates within list 2...
   Detecting duplicates with database...
   Found 1 potential duplicate pairs
   Unique records to import: 3

3. Importing records into database...
   Importing 3 records into database...
   Successfully imported 3 records.

4. Generating reports...
   Status Report: output/status_report_20241201_143022.csv
   Duplicate Report: output/duplicate_report_20241201_143022.csv

============================================================
ETL Pipeline Summary
============================================================
Total records processed: 4
  - New records imported: 3
  - Duplicate records found: 1
  - Invalid records: 0
Duplicate pairs identified: 1
============================================================
```

### Status Report Example:
```
record_index,source_file,company_name,address,status,similarity_score
0,list1,7-Eleven,218 Peachtree Street Northwest,duplicate,0.95
1,list1,Acme Corporation,123 Main Street,new,
2,list2,7-Eleven Inc.,218 Peachtree St NW,duplicate,0.95
3,list2,Tech Solutions,456 Tech Blvd,new,
```

### Duplicate Report Example:
```
duplicate_type,record1_company,record2_company,combined_score
Between Lists,7-Eleven,7-Eleven Inc.,0.95
```

## 🔧 TROUBLESHOOTING

### Issue: "Module not found"
**Solution**: Make sure you installed dependencies:
```bash
pip install -r requirements.txt
```

### Issue: "File not found"
**Solution**: Check file paths are correct:
```bash
python main.py sample_data/company_list1.csv sample_data/company_list2.csv
```

### Issue: "Database locked"
**Solution**: Close any other programs using the database file

### Issue: Import errors
**Solution**: Check Python version (requires 3.8+):
```bash
python --version
```

## 📝 SUMMARY

**Problem**: Import two CSV company lists into CRM while identifying duplicates

**Solution**: ETL pipeline with fuzzy matching duplicate detection

**Execution Steps**:
1. Open `crm_etl` folder in VS Code
2. Run `pip install -r requirements.txt`
3. Run `python test_pipeline.py` (or `python main.py file1.csv file2.csv`)
4. Check `output/` folder for reports

**Result**: 
- Database with imported unique companies
- Status report showing all records
- Duplicate report with similarity scores

