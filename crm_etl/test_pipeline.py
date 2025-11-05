"""
Test script to demonstrate the ETL pipeline.
"""

import os
import sys

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from etl_pipeline import ETLPipeline


def main():
    """Test the ETL pipeline with sample data."""
    print("=" * 60)
    print("ETL Pipeline Test")
    print("=" * 60)
    
    # Get sample data paths
    base_dir = os.path.dirname(os.path.abspath(__file__))
    file1 = os.path.join(base_dir, 'sample_data', 'company_list1.csv')
    file2 = os.path.join(base_dir, 'sample_data', 'company_list2.csv')
    
    # Check if files exist
    if not os.path.exists(file1):
        print(f"Error: Sample file not found: {file1}")
        return
    
    if not os.path.exists(file2):
        print(f"Error: Sample file not found: {file2}")
        return
    
    # Initialize pipeline
    pipeline = ETLPipeline()
    
    # Run pipeline
    results = pipeline.run(file1, file2, output_dir='output')
    
    print("\n" + "=" * 60)
    print("Test completed successfully!")
    print("=" * 60)
    print(f"\nCheck the 'output' directory for reports:")
    print(f"  - Status Report: Shows all records and their status")
    print(f"  - Duplicate Report: Shows all duplicate pairs identified")
    
    return results


if __name__ == '__main__':
    main()

