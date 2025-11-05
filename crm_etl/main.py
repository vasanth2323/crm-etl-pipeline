"""
Main script to run the ETL pipeline.
"""

import sys
import os
import argparse

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from etl_pipeline import ETLPipeline


def main():
    """Main function to run ETL pipeline."""
    parser = argparse.ArgumentParser(
        description='ETL Pipeline for importing company lists into CRM system'
    )
    parser.add_argument(
        'file1',
        type=str,
        help='Path to first CSV file'
    )
    parser.add_argument(
        'file2',
        type=str,
        help='Path to second CSV file'
    )
    parser.add_argument(
        '--output-dir',
        type=str,
        default='output',
        help='Output directory for reports (default: output)'
    )
    parser.add_argument(
        '--database',
        type=str,
        default=None,
        help='Database URL (default: SQLite database)'
    )
    
    args = parser.parse_args()
    
    # Validate input files
    if not os.path.exists(args.file1):
        print(f"Error: File not found: {args.file1}")
        sys.exit(1)
    
    if not os.path.exists(args.file2):
        print(f"Error: File not found: {args.file2}")
        sys.exit(1)
    
    # Initialize and run pipeline
    pipeline = ETLPipeline(database_url=args.database)
    results = pipeline.run(args.file1, args.file2, args.output_dir)
    
    print("\nETL Pipeline completed successfully!")
    return results


if __name__ == '__main__':
    main()

