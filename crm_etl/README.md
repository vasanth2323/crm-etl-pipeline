# CRM ETL Pipeline - Company Import Solution

## Overview

This solution provides a comprehensive ETL (Extract, Transform, Load) pipeline for importing company lists from CSV files into a CRM system while identifying and handling potential duplicates. The solution addresses the following requirements:

1. **Duplicate Detection**: Identifies potential duplicates:
   - Between the two CSV list files
   - Within each list file
   - Between list files and existing database records

2. **Data Import**: Imports non-duplicated records into the company table

3. **Status Reporting**: Generates comprehensive reports showing the status of each record (new, duplicate, invalid, etc.)

## Solution Architecture

### Technology Stack

- **Python 3.8+**: Core programming language
- **SQLAlchemy**: Database ORM and connection management
- **Pandas**: Data processing and CSV handling
- **FuzzyWuzzy/TheFuzz**: Fuzzy string matching for duplicate detection
- **usaddress**: Address parsing and normalization
- **SQLite**: Default database (can be configured for PostgreSQL, MySQL, etc.)

### Key Components

1. **Database Module** (`database.py`): Manages database schema, connections, and operations
2. **Data Normalization Module** (`data_normalization.py`): Normalizes company names, addresses, and other data for comparison
3. **Duplicate Detection Module** (`duplicate_detection.py`): Implements fuzzy matching algorithms to identify duplicates
4. **ETL Pipeline Module** (`etl_pipeline.py`): Orchestrates the entire ETL process
5. **Main Script** (`main.py`): Command-line interface to run the pipeline

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Verify installation**:
   ```bash
   python -c "import pandas, sqlalchemy, fuzzywuzzy; print('All dependencies installed successfully')"
   ```

## Usage

### Basic Usage

Run the ETL pipeline with two CSV files:

```bash
python main.py sample_data/company_list1.csv sample_data/company_list2.csv
```

### Advanced Options

```bash
python main.py file1.csv file2.csv \
    --output-dir reports \
    --database postgresql://user:password@localhost/crmdb
```

### Command-Line Arguments

- `file1`: Path to first CSV file (required)
- `file2`: Path to second CSV file (required)
- `--output-dir`: Directory for output reports (default: `output`)
- `--database`: Database URL (default: SQLite database `crm_database.db`)

## CSV File Format

The CSV files should contain the following columns (column names are case-insensitive and flexible):

- **Company Name**: Company name (required)
- **Address 1, Address 2, Address 3**: Address lines (optional)
- **City**: City name (optional)
- **State**: State name or abbreviation (optional)
- **Zip**: ZIP code (optional)
- **Website**: Company website URL (optional)
- **Primary Phone Number**: Phone number (optional)
- **Primary Contact**: Contact name (optional)

### Example CSV Format

```csv
Company Name,Address 1,Address 2,City,State,Zip,Website,Primary Phone Number
7-Eleven,218 Peachtree Street Northwest,,Atlanta,GA,30303,www.7-eleven.com,404-555-0100
Acme Corporation,123 Main Street,Suite 100,New York,NY,10001,www.acme.com,212-555-0200
```

## Duplicate Detection Methodology

### Normalization Strategy

1. **Company Name Normalization**:
   - Convert to lowercase
   - Remove punctuation
   - Remove common company suffixes (Inc., LLC, Corp., etc.)
   - Remove common prefixes (The, A)
   - Normalize whitespace

2. **Address Normalization**:
   - Normalize street abbreviations (Street → St, Avenue → Ave, etc.)
   - Remove suite/apartment numbers for comparison
   - Parse address components (street, city, state, zip)
   - Normalize ZIP codes (extract first 5 digits)

3. **Location Normalization**:
   - Normalize state names to abbreviations
   - Normalize city names (lowercase, remove punctuation)
   - Extract and normalize ZIP codes

### Fuzzy Matching Algorithm

The duplicate detection uses multiple similarity metrics:

1. **Name Similarity**:
   - Ratio similarity (exact character matching)
   - Partial ratio (best substring match)
   - Token sort ratio (word order independent)
   - Takes the maximum of all three scores

2. **Address Similarity**:
   - Same metrics as name similarity
   - Applied to normalized address strings

3. **Combined Score**:
   - Weighted combination: Name (40%) + Address (40%) + Location (20%)
   - Location bonus: +20 if city and state match, +30 if ZIP also matches

### Thresholds

- **Name Threshold**: 85% similarity (configurable)
- **Address Threshold**: 80% similarity (configurable)
- **Combined Threshold**: 75% (configurable)

A record is considered a duplicate if:
- High name similarity AND high combined score, OR
- High name similarity AND address match AND location match, OR
- Very high combined score (≥85%)

## Output Reports

### 1. Status Report (`status_report_YYYYMMDD_HHMMSS.csv`)

Contains all records from both files with their status:

- **record_index**: Index of record in processing
- **source_file**: Source file (list1 or list2)
- **company_name**: Company name
- **address**: Full address
- **city, state, zip**: Location information
- **status**: Record status (new, duplicate, invalid, skipped)
- **duplicate_source**: Type of duplicate match (if applicable)
- **similarity_score**: Similarity score (if duplicate)

### 2. Duplicate Report (`duplicate_report_YYYYMMDD_HHMMSS.csv`)

Contains detailed information about all duplicate pairs:

- **duplicate_type**: Type of duplicate (Between Lists, Within List, Database Match)
- **record1_company, record2_company**: Company names being compared
- **record1_address, record2_address**: Addresses being compared
- **record1_file, record2_file**: Source files
- **name_similarity**: Name similarity score (0-100)
- **address_similarity**: Address similarity score (0-100)
- **combined_score**: Combined similarity score (0-1)

## Database Schema

### Company Table

```sql
CREATE TABLE company (
    company_id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_name VARCHAR(255) NOT NULL,
    address VARCHAR(255),
    city VARCHAR(100),
    state VARCHAR(50),
    zip VARCHAR(20),
    phone_number VARCHAR(50),
    website VARCHAR(255),
    primary_contact VARCHAR(255)
);
```

## Solution Features

### 1. Flexible CSV Handling

- Handles various column naming conventions
- Supports missing columns
- Handles multiple address lines
- Parses embedded address information (e.g., "Atlanta, GA 30303")

### 2. Robust Duplicate Detection

- Fuzzy string matching for company names
- Address normalization and comparison
- Location-based matching
- Multiple similarity metrics
- Configurable thresholds

### 3. Comprehensive Reporting

- Status report for all records
- Detailed duplicate report
- Similarity scores for transparency
- Traceable to source files

### 4. Database Integration

- SQLAlchemy ORM for database operations
- Supports multiple database backends
- Bulk insert for performance
- Transaction safety

## Example Workflow

1. **Load CSV Files**: Read and parse both CSV files
2. **Normalize Data**: Normalize all fields for comparison
3. **Detect Duplicates**:
   - Compare records between lists
   - Compare records within each list
   - Compare records with database
4. **Filter Duplicates**: Remove duplicate records from import list
5. **Import Data**: Insert unique records into database
6. **Generate Reports**: Create status and duplicate reports

## Configuration

### Adjusting Duplicate Detection Thresholds

Edit `duplicate_detection.py`:

```python
detector = DuplicateDetector(
    name_threshold=85,      # Company name similarity (0-100)
    address_threshold=80,   # Address similarity (0-100)
    combined_threshold=0.75 # Combined score (0-1)
)
```

### Database Configuration

For PostgreSQL:
```bash
python main.py file1.csv file2.csv \
    --database postgresql://user:password@localhost:5432/crmdb
```

For MySQL:
```bash
python main.py file1.csv file2.csv \
    --database mysql+pymysql://user:password@localhost:3306/crmdb
```

## Testing

Run with sample data:

```bash
python main.py sample_data/company_list1.csv sample_data/company_list2.csv
```

Expected output:
- Duplicates detected between lists (7-Eleven variations)
- Duplicates within lists (if any)
- Status report showing all records
- Duplicate report with similarity scores

## Troubleshooting

### Common Issues

1. **Import Errors**: Ensure all dependencies are installed (`pip install -r requirements.txt`)
2. **Database Connection**: Check database URL format for your database type
3. **CSV Format**: Ensure CSV files have proper headers and encoding (UTF-8)
4. **Memory Issues**: For large files, consider processing in batches

### Performance Considerations

- For very large files (>100K records), consider:
  - Batch processing
  - Database indexing
  - Parallel processing
  - Caching normalized data

## Extending the Solution

### Adding New Matching Criteria

1. Modify `DuplicateDetector.calculate_similarity()` to include new fields
2. Update normalization logic in `DataNormalizer`
3. Adjust combined score calculation

### Adding Database Fields

1. Update `Company` model in `database.py`
2. Update normalization in `etl_pipeline.py`
3. Update CSV column mapping

## Best Practices

1. **Review Duplicate Reports**: Always review duplicate reports before final import
2. **Adjust Thresholds**: Fine-tune thresholds based on your data quality
3. **Backup Database**: Always backup before bulk imports
4. **Test with Sample Data**: Test thoroughly with sample data before production
5. **Monitor Performance**: Monitor processing time and optimize as needed

## License

This solution is provided as-is for demonstration purposes.

## Contact

For questions or issues, please refer to the code documentation or consult with the development team.

