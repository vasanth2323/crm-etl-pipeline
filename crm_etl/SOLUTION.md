# ETL Solution - Detailed Explanation

## Problem Statement

Import two CSV files containing company lists into a CRM system while:
1. Identifying potential duplicates between the two list files
2. Identifying potential duplicates within each list
3. Identifying potential duplicates with existing database records
4. Importing only non-duplicated records
5. Generating comprehensive status reports

## Solution Approach

### Architecture Overview

The solution is built using a modular architecture with the following components:

1. **Data Extraction Layer**: CSV file reading and parsing
2. **Data Normalization Layer**: Standardizing data for comparison
3. **Duplicate Detection Layer**: Fuzzy matching algorithms
4. **Data Transformation Layer**: Preparing data for database insertion
5. **Data Loading Layer**: Database operations
6. **Reporting Layer**: Generating status and duplicate reports

### Methodology: Duplicate Detection

#### 1. Data Normalization

**Company Name Normalization**:
- Convert to lowercase
- Remove punctuation and special characters
- Remove common company suffixes (Inc., LLC, Corp., etc.)
- Remove common prefixes (The, A)
- Normalize whitespace

**Example**:
- "7-Eleven, Inc." → "7-eleven"
- "The Acme Corporation" → "acme"
- "Tech Solutions LLC" → "tech solutions"

**Address Normalization**:
- Normalize street abbreviations (Street → St, Avenue → Ave, etc.)
- Remove suite/apartment identifiers
- Parse address components (street, city, state, zip)
- Normalize ZIP codes (first 5 digits only)

**Example**:
- "218 Peachtree Street Northwest" → "218 peachtree st nw"
- "123 Main St, Suite 100" → "123 main st"
- "Atlanta, GA 30303" → Parsed as: city="Atlanta", state="GA", zip="30303"

**Location Normalization**:
- Convert state names to abbreviations (Georgia → GA)
- Normalize city names (lowercase, remove punctuation)
- Extract ZIP codes (first 5 digits)

#### 2. Fuzzy Matching Algorithm

The solution uses multiple similarity metrics from the FuzzyWuzzy library:

**Name Similarity Metrics**:
- **Ratio**: Exact character matching (e.g., "7-eleven" vs "7-eleven" = 100%)
- **Partial Ratio**: Best substring match (e.g., "7-eleven" vs "7-eleven inc" = 85%)
- **Token Sort Ratio**: Word order independent (e.g., "eleven 7" vs "7-eleven" = 100%)

**Address Similarity Metrics**:
- Same metrics applied to normalized address strings
- Compares full address strings after normalization

**Combined Scoring**:
- Weighted combination: Name (40%) + Address (40%) + Location (20%)
- Location bonus: +20 if city and state match, +30 if ZIP also matches
- Final score normalized to 0-1 range

**Example Calculation**:
```
Record 1: "7-Eleven", "218 Peachtree St NW", "Atlanta", "GA", "30303"
Record 2: "7-Eleven, Inc.", "218 Peachtree Street Northwest", "Atlanta", "GA", "30303"

Name Similarity: 85% (normalized)
Address Similarity: 90% (normalized)
City Match: Yes (+20)
State Match: Yes (+20)
ZIP Match: Yes (+30)

Combined Score = (85 * 0.4) + (90 * 0.4) + 70 = 34 + 36 + 70 = 140/100 = 1.4/1.0 = 1.0
```

#### 3. Duplicate Identification Process

The duplicate detection process follows this workflow:

1. **Between Lists Comparison**:
   - Compare each record in List 1 with each record in List 2
   - Calculate similarity scores
   - Mark records as duplicates if they meet threshold criteria

2. **Within List Comparison**:
   - Compare each record with all other records in the same list
   - Identify duplicates within each list
   - Track duplicate pairs

3. **Database Comparison**:
   - Compare each record from both lists with all existing database records
   - Use same similarity metrics
   - Identify matches with existing companies

4. **Duplicate Filtering**:
   - Collect all duplicate indices from all comparisons
   - Remove duplicates from import list
   - Keep only unique records for import

### Tools and Technologies

#### Primary Technologies

1. **Python 3.8+**: Core programming language
   - Advantages: Rich ecosystem, easy to use, excellent libraries

2. **SQLAlchemy**: Database ORM
   - Advantages: Database agnostic, transaction safety, easy migrations
   - Supports: SQLite, PostgreSQL, MySQL, Oracle, etc.

3. **Pandas**: Data processing
   - Advantages: Efficient CSV handling, data manipulation, easy export

4. **FuzzyWuzzy/TheFuzz**: Fuzzy string matching
   - Advantages: Multiple similarity algorithms, proven library
   - Uses Levenshtein distance for similarity calculation

5. **usaddress**: Address parsing
   - Advantages: Handles various address formats, extracts components

#### Alternative Tools Considered

1. **Dedupe.io**: Commercial deduplication service
   - Pros: Pre-trained models, high accuracy
   - Cons: Requires API, cost, less control

2. **RecordLinkage (Python)**: Deduplication library
   - Pros: Specialized for record linkage
   - Cons: More complex setup, less intuitive

3. **Talend/Informatica**: Enterprise ETL tools
   - Pros: Visual interface, enterprise features
   - Cons: License cost, overkill for this use case

4. **Python-Levenshtein**: C implementation for speed
   - Pros: Faster than FuzzyWuzzy
   - Cons: Additional dependency, but included in solution

### ETL Process Flow

```
1. EXTRACT
   ├─ Read CSV File 1
   ├─ Read CSV File 2
   └─ Load existing database records

2. TRANSFORM
   ├─ Normalize all records
   ├─ Detect duplicates between lists
   ├─ Detect duplicates within lists
   ├─ Detect duplicates with database
   └─ Filter out duplicates

3. LOAD
   ├─ Validate records
   ├─ Bulk insert into database
   └─ Generate reports
```

### Handling Edge Cases

1. **Missing Data**:
   - Handles missing columns gracefully
   - Uses available data for comparison
   - Flags records with missing required fields

2. **Address Variations**:
   - Handles multiple address formats
   - Parses embedded city/state/zip
   - Normalizes abbreviations

3. **Name Variations**:
   - Handles company name variations
   - Removes suffixes for comparison
   - Case-insensitive matching

4. **Partial Matches**:
   - Uses partial ratio for substring matching
   - Handles incomplete addresses
   - Location-based matching as fallback

### Performance Considerations

1. **Scalability**:
   - For large files (>100K records), consider:
     - Batch processing
     - Database indexing
     - Parallel processing
     - Caching normalized data

2. **Optimization**:
   - Bulk database inserts
   - Efficient similarity calculations
   - Avoid redundant comparisons

3. **Memory Management**:
   - Process files in chunks if needed
   - Stream processing for very large files
   - Clean up after processing

### Configuration Options

The solution is configurable through:

1. **Thresholds**:
   - Name similarity threshold (default: 85%)
   - Address similarity threshold (default: 80%)
   - Combined score threshold (default: 75%)

2. **Database**:
   - SQLite (default) for development
   - PostgreSQL/MySQL for production
   - Configurable via connection string

3. **Output**:
   - Customizable output directory
   - Timestamped reports
   - CSV format for easy analysis

### Reporting

The solution generates two comprehensive reports:

1. **Status Report**:
   - All records from both files
   - Status of each record (new, duplicate, invalid)
   - Source file information
   - Similarity scores for duplicates

2. **Duplicate Report**:
   - All duplicate pairs identified
   - Similarity scores for each pair
   - Source of duplicate (between lists, within list, database)
   - Detailed comparison information

### Testing Strategy

1. **Unit Tests**: Test individual components
   - Normalization functions
   - Similarity calculations
   - Database operations

2. **Integration Tests**: Test end-to-end flow
   - Full ETL pipeline
   - Duplicate detection
   - Report generation

3. **Sample Data**: Provided sample files
   - Contains known duplicates
   - Tests various scenarios
   - Validates expected behavior

### Future Enhancements

Potential improvements:

1. **Machine Learning**: Train ML model for duplicate detection
2. **Web Interface**: Add GUI for easier use
3. **API Integration**: REST API for programmatic access
4. **Real-time Processing**: Stream processing for continuous updates
5. **Advanced Matching**: Additional matching criteria (phone, email, etc.)
6. **Audit Trail**: Track all changes and decisions
7. **Manual Review**: Interface for reviewing potential duplicates

### Conclusion

This solution provides a robust, scalable, and maintainable approach to ETL processing with sophisticated duplicate detection. The modular architecture allows for easy extension and customization while maintaining code quality and performance.

The use of proven libraries and technologies ensures reliability and reduces development time. The comprehensive reporting provides transparency and allows for validation of the duplicate detection process.

