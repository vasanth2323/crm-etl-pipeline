# ETL Solution Summary - Interview Response

## Overview

This solution provides a comprehensive ETL pipeline for importing company lists from CSV files into a CRM system while identifying and handling potential duplicates. The solution addresses all requirements specified in the problem statement.

## Solution Components

### 1. Database Module (`database.py`)
- **Purpose**: Manages database schema, connections, and operations
- **Technology**: SQLAlchemy ORM
- **Features**:
  - Company table schema matching CRM requirements
  - Database connection management
  - Bulk insert operations
  - Query operations for existing records

### 2. Data Normalization Module (`data_normalization.py`)
- **Purpose**: Normalizes company names, addresses, and other data for comparison
- **Features**:
  - Company name normalization (removes suffixes, prefixes, punctuation)
  - Address normalization (normalizes abbreviations, removes suite numbers)
  - Location normalization (state abbreviations, ZIP extraction)
  - Address parsing (extracts street, city, state, zip from various formats)

### 3. Duplicate Detection Module (`duplicate_detection.py`)
- **Purpose**: Implements fuzzy matching algorithms to identify duplicates
- **Technology**: FuzzyWuzzy/TheFuzz library
- **Features**:
  - Multiple similarity metrics (ratio, partial ratio, token sort ratio)
  - Combined scoring (name 40%, address 40%, location 20%)
  - Configurable thresholds
  - Three types of duplicate detection:
    - Between two CSV lists
    - Within each CSV list
    - Between CSV lists and database

### 4. ETL Pipeline Module (`etl_pipeline.py`)
- **Purpose**: Orchestrates the entire ETL process
- **Features**:
  - CSV file loading and parsing
  - Flexible column mapping
  - Duplicate processing
  - Data import
  - Report generation

### 5. Main Script (`main.py`)
- **Purpose**: Command-line interface to run the pipeline
- **Features**:
  - Command-line arguments
  - File validation
  - Error handling

## Duplicate Detection Methodology

### Approach

1. **Normalization**: Normalize all data fields for comparison
   - Company names: Remove suffixes (Inc., LLC, etc.), prefixes (The, A), punctuation
   - Addresses: Normalize abbreviations (Street → St), remove suite numbers
   - Locations: Normalize state names to abbreviations, extract ZIP codes

2. **Fuzzy Matching**: Use multiple similarity algorithms
   - **Ratio**: Exact character matching
   - **Partial Ratio**: Best substring match
   - **Token Sort Ratio**: Word order independent
   - Takes maximum of all three scores

3. **Combined Scoring**: Weighted combination
   - Name similarity: 40%
   - Address similarity: 40%
   - Location match: 20% (city + state = 20, + ZIP = 30)

4. **Thresholds**: Configurable thresholds
   - Name similarity: 85% (default)
   - Address similarity: 80% (default)
   - Combined score: 75% (default)

### Example

**Record 1**: "7-Eleven", "218 Peachtree Street Northwest", "Atlanta", "GA", "30303"
**Record 2**: "7-Eleven, Inc.", "218 Peachtree St NW", "Atlanta", "GA", "30303"

**Normalized**:
- Name: "7-eleven" vs "7-eleven" → 100% match
- Address: "218 peachtree st nw" vs "218 peachtree st nw" → 100% match
- Location: All match → 30 points

**Result**: Combined score = 1.0 (100%) → **Duplicate**

## Tools and Technologies

### Primary Technologies

1. **Python 3.8+**: Core programming language
   - Advantages: Rich ecosystem, easy to use, excellent libraries

2. **SQLAlchemy**: Database ORM
   - Advantages: Database agnostic, transaction safety, easy migrations
   - Supports: SQLite (default), PostgreSQL, MySQL, etc.

3. **Pandas**: Data processing
   - Advantages: Efficient CSV handling, data manipulation, easy export

4. **FuzzyWuzzy/TheFuzz**: Fuzzy string matching
   - Advantages: Multiple similarity algorithms, proven library
   - Uses Levenshtein distance for similarity calculation

5. **usaddress**: Address parsing
   - Advantages: Handles various address formats, extracts components

### Why These Tools?

1. **FuzzyWuzzy**: Industry-standard library for fuzzy string matching
   - Multiple algorithms (ratio, partial ratio, token sort)
   - Proven accuracy for duplicate detection
   - Easy to use and configure

2. **SQLAlchemy**: Database abstraction layer
   - Works with multiple database backends
   - Handles transactions and errors gracefully
   - Easy to extend and maintain

3. **Pandas**: Data processing powerhouse
   - Efficient CSV handling
   - Easy data manipulation
   - Built-in export capabilities

## Solution Features

### 1. Comprehensive Duplicate Detection

- **Between Lists**: Compares records from List 1 with List 2
- **Within Lists**: Identifies duplicates within each list
- **Database Comparison**: Checks against existing database records

### 2. Flexible CSV Handling

- Handles various column naming conventions
- Supports missing columns
- Handles multiple address lines
- Parses embedded address information

### 3. Robust Normalization

- Company name normalization
- Address normalization
- Location normalization
- Address parsing

### 4. Comprehensive Reporting

- **Status Report**: All records with their status (new, duplicate, invalid)
- **Duplicate Report**: All duplicate pairs with similarity scores
- CSV format for easy analysis

### 5. Database Integration

- SQLAlchemy ORM for database operations
- Supports multiple database backends
- Bulk insert for performance
- Transaction safety

## Usage

### Basic Usage

```bash
python main.py file1.csv file2.csv
```

### Advanced Usage

```bash
python main.py file1.csv file2.csv \
    --output-dir reports \
    --database postgresql://user:password@localhost/crmdb
```

## Output

### 1. Status Report (`status_report_YYYYMMDD_HHMMSS.csv`)

Contains all records from both files with:
- Record index
- Source file
- Company information
- Status (new, duplicate, invalid)
- Duplicate source (if applicable)
- Similarity score (if duplicate)

### 2. Duplicate Report (`duplicate_report_YYYYMMDD_HHMMSS.csv`)

Contains all duplicate pairs with:
- Duplicate type (Between Lists, Within List, Database Match)
- Both records being compared
- Similarity scores (name, address, combined)
- Source files

## Solution Advantages

1. **Comprehensive**: Handles all three types of duplicate detection
2. **Flexible**: Configurable thresholds and database options
3. **Robust**: Handles edge cases and missing data
4. **Transparent**: Detailed reports with similarity scores
5. **Maintainable**: Modular architecture, well-documented code
6. **Extensible**: Easy to add new matching criteria

## Testing

Sample data is provided in `sample_data/` directory:
- `company_list1.csv`: First company list
- `company_list2.csv`: Second company list (contains known duplicates)

Run test:
```bash
python test_pipeline.py
```

## Conclusion

This solution provides a robust, scalable, and maintainable approach to ETL processing with sophisticated duplicate detection. The modular architecture allows for easy extension and customization while maintaining code quality and performance.

The use of proven libraries and technologies ensures reliability and reduces development time. The comprehensive reporting provides transparency and allows for validation of the duplicate detection process.

