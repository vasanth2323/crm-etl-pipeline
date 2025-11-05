"""
Main ETL pipeline for importing company lists into CRM system.
"""

import pandas as pd
import os
from typing import List, Dict, Tuple, Optional
from datetime import datetime
import json

try:
    from .database import DatabaseManager, Company
    from .data_normalization import DataNormalizer
    from .duplicate_detection import DuplicateDetector
except ImportError:
    from database import DatabaseManager, Company
    from data_normalization import DataNormalizer
    from duplicate_detection import DuplicateDetector


class ETLPipeline:
    """Main ETL pipeline for processing company CSV files."""
    
    def __init__(self, database_url: Optional[str] = None):
        """
        Initialize ETL pipeline.
        
        Args:
            database_url: SQLAlchemy database URL. Defaults to SQLite if not provided.
        """
        self.db_manager = DatabaseManager(database_url)
        self.normalizer = DataNormalizer()
        self.detector = DuplicateDetector()
        
        # Track all records and their statuses
        self.all_records: List[Dict] = []
        self.record_statuses: List[Dict] = []
        self.duplicate_report: List[Dict] = []
    
    def load_csv_file(self, file_path: str, file_source: str) -> List[Dict]:
        """
        Load and parse CSV file.
        
        Args:
            file_path: Path to CSV file
            file_source: Source identifier (e.g., 'list1', 'list2')
            
        Returns:
            List of record dictionaries
        """
        try:
            df = pd.read_csv(file_path)
            
            # Standardize column names (handle different naming conventions)
            column_mapping = {
                'company name': 'company_name',
                'company_name': 'company_name',
                'company': 'company_name',
                'address 1': 'address_1',
                'address1': 'address_1',
                'address_1': 'address_1',
                'address 2': 'address_2',
                'address2': 'address_2',
                'address_2': 'address_2',
                'address 3': 'address_3',
                'address3': 'address_3',
                'address_3': 'address_3',
                'address': 'address',
                'city': 'city',
                'state': 'state',
                'zip': 'zip',
                'zip code': 'zip',
                'zipcode': 'zip',
                'primary phone number': 'phone_number',
                'phone number': 'phone_number',
                'phone': 'phone_number',
                'phone_number': 'phone_number',
                'website': 'website',
                'primary contact': 'primary_contact',
                'primary_contact': 'primary_contact'
            }
            
            # Rename columns
            df.columns = df.columns.str.strip().str.lower()
            df = df.rename(columns=column_mapping)
            
            # Convert to list of dictionaries
            records = df.to_dict('records')
            
            # Add source information
            for record in records:
                record['_source_file'] = file_source
                record['_source_index'] = len(self.all_records)
                self.all_records.append(record)
            
            return records
            
        except Exception as e:
            print(f"Error loading CSV file {file_path}: {str(e)}")
            raise
    
    def normalize_record(self, record: Dict) -> Dict:
        """
        Normalize a record for database insertion.
        
        Args:
            record: Record dictionary from CSV
            
        Returns:
            Normalized record dictionary
        """
        # Extract and normalize address components
        address_parts = []
        for i in range(1, 4):
            addr_field = f'address_{i}'
            if addr_field in record and pd.notna(record[addr_field]):
                address_parts.append(str(record[addr_field]).strip())
        
        # Combine address parts
        full_address = ' '.join(address_parts).strip()
        
        # If no address fields, try 'address' field
        if not full_address and 'address' in record and pd.notna(record['address']):
            full_address = str(record['address']).strip()
        
        # Parse address if it contains city, state, zip
        address_components = self.normalizer.parse_address_line(full_address)
        
        # Build normalized record
        normalized = {
            'company_name': str(record.get('company_name', '')).strip() if pd.notna(record.get('company_name')) else '',
            'address': full_address if full_address else None,
            'city': (str(record.get('city', '')).strip() if pd.notna(record.get('city')) else None) 
                    or address_components.get('city'),
            'state': self.normalizer.normalize_state(
                record.get('state', '') or address_components.get('state', '')
            ) if record.get('state') or address_components.get('state') else None,
            'zip': self.normalizer.normalize_zip(
                record.get('zip', '') or address_components.get('zip', '')
            ) if record.get('zip') or address_components.get('zip') else None,
            'phone_number': self.normalizer.normalize_phone(record.get('phone_number', '')) 
                           if pd.notna(record.get('phone_number')) else None,
            'website': str(record.get('website', '')).strip() if pd.notna(record.get('website')) else None,
            'primary_contact': str(record.get('primary_contact', '')).strip() 
                             if pd.notna(record.get('primary_contact')) else None
        }
        
        return normalized
    
    def process_duplicates(self, list1: List[Dict], list2: List[Dict]) -> Tuple[List[Dict], List[Dict]]:
        """
        Process duplicate detection across all lists and database.
        
        Args:
            list1: First list of records
            list2: Second list of records
            
        Returns:
            Tuple of (duplicate_report, unique_records)
        """
        print("Detecting duplicates between lists...")
        between_lists_dups = self.detector.find_duplicates_between_lists(list1, list2)
        
        print("Detecting duplicates within list 1...")
        within_list1_dups = self.detector.find_duplicates_within_list(list1)
        
        print("Detecting duplicates within list 2...")
        within_list2_dups = self.detector.find_duplicates_within_list(list2)
        
        print("Detecting duplicates with database...")
        db_companies = self.db_manager.get_all_companies()
        db_dups_list1 = self.detector.find_duplicates_with_database(list1, db_companies)
        db_dups_list2 = self.detector.find_duplicates_with_database(list2, db_companies)
        
        # Combine all duplicate reports
        all_duplicates = []
        all_duplicates.extend(between_lists_dups)
        all_duplicates.extend(within_list1_dups)
        all_duplicates.extend(within_list2_dups)
        all_duplicates.extend(db_dups_list1)
        all_duplicates.extend(db_dups_list2)
        
        self.duplicate_report = all_duplicates
        
        # Identify records that are duplicates
        duplicate_indices = set()
        for dup in all_duplicates:
            if 'record1_index' in dup:
                duplicate_indices.add(dup['record1_index'])
            if 'record2_index' in dup:
                duplicate_indices.add(dup['record2_index'])
            if 'record_index' in dup:
                duplicate_indices.add(dup['record_index'])
        
        # Filter out duplicates
        unique_records = [record for i, record in enumerate(self.all_records) 
                         if i not in duplicate_indices]
        
        return all_duplicates, unique_records
    
    def assign_record_status(self, record: Dict, duplicate_indices: set, 
                           imported_records: set) -> str:
        """
        Assign status to a record.
        
        Args:
            record: Record dictionary
            duplicate_indices: Set of indices that are duplicates
            imported_records: Set of indices that were imported
            
        Returns:
            Status string
        """
        record_index = record.get('_source_index', -1)
        
        if record_index in duplicate_indices:
            return 'duplicate'
        elif record_index in imported_records:
            return 'new'
        elif not record.get('company_name'):
            return 'invalid'
        else:
            return 'skipped'
    
    def import_records(self, records: List[Dict]) -> List[Company]:
        """
        Import records into database.
        
        Args:
            records: List of normalized record dictionaries
            
        Returns:
            List of imported Company objects
        """
        print(f"Importing {len(records)} records into database...")
        
        # Normalize all records
        normalized_records = []
        for record in records:
            normalized = self.normalize_record(record)
            
            # Validate required fields
            if normalized.get('company_name'):
                normalized_records.append(normalized)
        
        # Bulk insert
        if normalized_records:
            imported = self.db_manager.bulk_insert_companies(normalized_records)
            print(f"Successfully imported {len(imported)} records.")
            return imported
        else:
            print("No valid records to import.")
            return []
    
    def generate_status_report(self, duplicate_indices: set, 
                              imported_indices: set) -> pd.DataFrame:
        """
        Generate status report for all records.
        
        Args:
            duplicate_indices: Set of indices that are duplicates
            imported_indices: Set of indices that were imported
            
        Returns:
            DataFrame with status report
        """
        report_data = []
        
        for i, record in enumerate(self.all_records):
            status = self.assign_record_status(record, duplicate_indices, imported_indices)
            
            # Get duplicate information
            duplicate_info = None
            for dup in self.duplicate_report:
                if (dup.get('record1_index') == i or 
                    dup.get('record2_index') == i or 
                    dup.get('record_index') == i):
                    duplicate_info = {
                        'source': dup.get('source'),
                        'similarity': dup.get('similarity_scores', {}).get('combined_score', 0)
                    }
                    break
            
            report_data.append({
                'record_index': i,
                'source_file': record.get('_source_file', 'unknown'),
                'company_name': record.get('company_name', ''),
                'address': self._get_address_string(record),
                'city': record.get('city', ''),
                'state': record.get('state', ''),
                'zip': record.get('zip', ''),
                'status': status,
                'duplicate_source': duplicate_info['source'] if duplicate_info else None,
                'similarity_score': duplicate_info['similarity'] if duplicate_info else None
            })
        
        df = pd.DataFrame(report_data)
        return df
    
    def _get_address_string(self, record: Dict) -> str:
        """Get address as string from record."""
        address_parts = []
        for i in range(1, 4):
            addr_field = f'address_{i}'
            if addr_field in record and pd.notna(record[addr_field]):
                address_parts.append(str(record[addr_field]))
        if not address_parts and 'address' in record and pd.notna(record['address']):
            address_parts.append(str(record['address']))
        return ' '.join(address_parts)
    
    def generate_duplicate_report(self) -> pd.DataFrame:
        """
        Generate detailed duplicate report.
        
        Returns:
            DataFrame with duplicate pairs
        """
        report_data = []
        
        for dup in self.duplicate_report:
            if dup.get('source') == 'between_lists':
                record1 = dup.get('record1', {})
                record2 = dup.get('record2', {})
                scores = dup.get('similarity_scores', {})
                
                report_data.append({
                    'duplicate_type': 'Between Lists',
                    'record1_company': record1.get('company_name', ''),
                    'record1_address': self._get_address_string(record1),
                    'record1_file': record1.get('_source_file', ''),
                    'record2_company': record2.get('company_name', ''),
                    'record2_address': self._get_address_string(record2),
                    'record2_file': record2.get('_source_file', ''),
                    'name_similarity': scores.get('name_similarity', 0),
                    'address_similarity': scores.get('address_similarity', 0),
                    'combined_score': scores.get('combined_score', 0)
                })
            
            elif dup.get('source') == 'within_list':
                record1 = dup.get('record1', {})
                record2 = dup.get('record2', {})
                scores = dup.get('similarity_scores', {})
                
                report_data.append({
                    'duplicate_type': 'Within List',
                    'record1_company': record1.get('company_name', ''),
                    'record1_address': self._get_address_string(record1),
                    'record1_file': record1.get('_source_file', ''),
                    'record2_company': record2.get('company_name', ''),
                    'record2_address': self._get_address_string(record2),
                    'record2_file': record2.get('_source_file', ''),
                    'name_similarity': scores.get('name_similarity', 0),
                    'address_similarity': scores.get('address_similarity', 0),
                    'combined_score': scores.get('combined_score', 0)
                })
            
            elif dup.get('source') == 'database':
                csv_record = dup.get('csv_record', {})
                db_company = dup.get('db_company', {})
                scores = dup.get('similarity_scores', {})
                
                report_data.append({
                    'duplicate_type': 'Database Match',
                    'record1_company': csv_record.get('company_name', ''),
                    'record1_address': self._get_address_string(csv_record),
                    'record1_file': csv_record.get('_source_file', ''),
                    'record2_company': db_company.get('company_name', ''),
                    'record2_address': db_company.get('address', ''),
                    'record2_file': 'Database',
                    'name_similarity': scores.get('name_similarity', 0),
                    'address_similarity': scores.get('address_similarity', 0),
                    'combined_score': scores.get('combined_score', 0)
                })
        
        df = pd.DataFrame(report_data)
        return df
    
    def run(self, file1_path: str, file2_path: str, output_dir: str = 'output'):
        """
        Run the complete ETL pipeline.
        
        Args:
            file1_path: Path to first CSV file
            file2_path: Path to second CSV file
            output_dir: Directory to save output reports
        """
        print("=" * 60)
        print("ETL Pipeline - Company Import Process")
        print("=" * 60)
        
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        # Load CSV files
        print("\n1. Loading CSV files...")
        list1 = self.load_csv_file(file1_path, 'list1')
        list2 = self.load_csv_file(file2_path, 'list2')
        print(f"   Loaded {len(list1)} records from list1")
        print(f"   Loaded {len(list2)} records from list2")
        print(f"   Total records: {len(self.all_records)}")
        
        # Process duplicates
        print("\n2. Processing duplicates...")
        duplicates, unique_records = self.process_duplicates(list1, list2)
        print(f"   Found {len(duplicates)} potential duplicate pairs")
        print(f"   Unique records to import: {len(unique_records)}")
        
        # Import unique records
        print("\n3. Importing records into database...")
        imported_companies = self.import_records(unique_records)
        
        # Track imported indices
        imported_indices = set()
        for record in unique_records:
            if record.get('_source_index') is not None:
                imported_indices.add(record['_source_index'])
        
        # Track duplicate indices
        duplicate_indices = set()
        for dup in duplicates:
            if 'record1_index' in dup:
                duplicate_indices.add(dup['record1_index'])
            if 'record2_index' in dup:
                duplicate_indices.add(dup['record2_index'])
            if 'record_index' in dup:
                duplicate_indices.add(dup['record_index'])
        
        # Generate reports
        print("\n4. Generating reports...")
        status_report = self.generate_status_report(duplicate_indices, imported_indices)
        duplicate_report = self.generate_duplicate_report()
        
        # Save reports
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        status_report_path = os.path.join(output_dir, f'status_report_{timestamp}.csv')
        duplicate_report_path = os.path.join(output_dir, f'duplicate_report_{timestamp}.csv')
        
        status_report.to_csv(status_report_path, index=False)
        duplicate_report.to_csv(duplicate_report_path, index=False)
        
        print(f"\n5. Reports saved:")
        print(f"   Status Report: {status_report_path}")
        print(f"   Duplicate Report: {duplicate_report_path}")
        
        # Print summary
        print("\n" + "=" * 60)
        print("ETL Pipeline Summary")
        print("=" * 60)
        print(f"Total records processed: {len(self.all_records)}")
        print(f"  - New records imported: {len(imported_companies)}")
        print(f"  - Duplicate records found: {len(duplicate_indices)}")
        print(f"  - Invalid records: {len(status_report[status_report['status'] == 'invalid'])}")
        print(f"Duplicate pairs identified: {len(duplicates)}")
        print("=" * 60)
        
        return {
            'status_report': status_report,
            'duplicate_report': duplicate_report,
            'imported_count': len(imported_companies),
            'duplicate_count': len(duplicate_indices)
        }

