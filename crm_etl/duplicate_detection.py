"""
Duplicate detection module.
Implements fuzzy matching algorithms to identify potential duplicates.
"""

from typing import List, Dict, Tuple, Optional
from fuzzywuzzy import fuzz, process
import pandas as pd
try:
    from .data_normalization import DataNormalizer
except ImportError:
    from data_normalization import DataNormalizer


class DuplicateDetector:
    """Detects potential duplicates using fuzzy matching and normalization."""
    
    def __init__(self, name_threshold: int = 85, address_threshold: int = 80, 
                 combined_threshold: float = 0.75):
        """
        Initialize duplicate detector.
        
        Args:
            name_threshold: Minimum similarity score for company names (0-100)
            address_threshold: Minimum similarity score for addresses (0-100)
            combined_threshold: Minimum combined similarity score (0-1)
        """
        self.name_threshold = name_threshold
        self.address_threshold = address_threshold
        self.combined_threshold = combined_threshold
        self.normalizer = DataNormalizer()
    
    def calculate_similarity(self, record1: Dict, record2: Dict) -> Dict[str, float]:
        """
        Calculate similarity scores between two records.
        
        Args:
            record1: First record dictionary
            record2: Second record dictionary
            
        Returns:
            Dictionary with similarity scores
        """
        # Normalize company names
        norm_name1 = self.normalizer.normalize_company_name(record1.get('company_name', ''))
        norm_name2 = self.normalizer.normalize_company_name(record2.get('company_name', ''))
        
        # Calculate name similarity
        name_similarity = fuzz.ratio(norm_name1, norm_name2)
        name_partial = fuzz.partial_ratio(norm_name1, norm_name2)
        name_token = fuzz.token_sort_ratio(norm_name1, norm_name2)
        name_score = max(name_similarity, name_partial, name_token)
        
        # Normalize addresses
        address1 = self._get_full_address(record1)
        address2 = self._get_full_address(record2)
        
        norm_addr1 = self.normalizer.normalize_address(address1)
        norm_addr2 = self.normalizer.normalize_address(address2)
        
        # Calculate address similarity
        address_similarity = fuzz.ratio(norm_addr1, norm_addr2)
        address_partial = fuzz.partial_ratio(norm_addr1, norm_addr2)
        address_token = fuzz.token_sort_ratio(norm_addr1, norm_addr2)
        address_score = max(address_similarity, address_partial, address_token)
        
        # City and state exact match bonus
        city_match = (self.normalizer.normalize_city(record1.get('city', '')) == 
                     self.normalizer.normalize_city(record2.get('city', '')))
        state_match = (self.normalizer.normalize_state(record1.get('state', '')) == 
                      self.normalizer.normalize_state(record2.get('state', '')))
        zip_match = (self.normalizer.normalize_zip(record1.get('zip', '')) == 
                    self.normalizer.normalize_zip(record2.get('zip', '')))
        
        # Calculate combined score
        # Weighted combination: name (40%), address (40%), location (20%)
        location_bonus = 0
        if city_match and state_match:
            location_bonus = 20
            if zip_match:
                location_bonus = 30
        
        combined_score = (
            (name_score * 0.4) + 
            (address_score * 0.4) + 
            (location_bonus)
        ) / 100
        
        return {
            'name_similarity': name_score,
            'address_similarity': address_score,
            'city_match': city_match,
            'state_match': state_match,
            'zip_match': zip_match,
            'combined_score': combined_score
        }
    
    def _get_full_address(self, record: Dict) -> str:
        """Extract full address string from record."""
        address_parts = []
        
        # Try Address 1, 2, 3 fields
        for i in range(1, 4):
            addr_field = f'address_{i}'
            if addr_field in record and record[addr_field]:
                address_parts.append(str(record[addr_field]))
        
        # Fallback to 'address' field
        if not address_parts and 'address' in record and record['address']:
            address_parts.append(str(record['address']))
        
        # Add city, state, zip if available
        if record.get('city'):
            address_parts.append(str(record['city']))
        if record.get('state'):
            address_parts.append(str(record['state']))
        if record.get('zip'):
            address_parts.append(str(record['zip']))
        
        return ' '.join(address_parts)
    
    def is_duplicate(self, record1: Dict, record2: Dict) -> Tuple[bool, Dict[str, float]]:
        """
        Determine if two records are duplicates.
        
        Args:
            record1: First record dictionary
            record2: Second record dictionary
            
        Returns:
            Tuple of (is_duplicate, similarity_scores)
        """
        scores = self.calculate_similarity(record1, record2)
        
        # Check thresholds
        name_match = scores['name_similarity'] >= self.name_threshold
        address_match = scores['address_similarity'] >= self.address_threshold
        combined_match = scores['combined_score'] >= self.combined_threshold
        
        # Consider duplicate if:
        # 1. High name similarity AND high combined score, OR
        # 2. High name similarity AND address match AND location match, OR
        # 3. Very high combined score
        is_dup = (
            (name_match and combined_match) or
            (name_match and address_match and scores['city_match'] and scores['state_match']) or
            (scores['combined_score'] >= 0.85)
        )
        
        return is_dup, scores
    
    def find_duplicates_within_list(self, records: List[Dict]) -> List[Dict]:
        """
        Find duplicates within a single list of records.
        
        Args:
            records: List of record dictionaries
            
        Returns:
            List of duplicate pairs with similarity scores
        """
        duplicates = []
        processed_pairs = set()
        
        for i in range(len(records)):
            for j in range(i + 1, len(records)):
                record1 = records[i]
                record2 = records[j]
                
                # Create pair key to avoid duplicate comparisons
                pair_key = tuple(sorted([i, j]))
                if pair_key in processed_pairs:
                    continue
                
                is_dup, scores = self.is_duplicate(record1, record2)
                
                if is_dup:
                    duplicates.append({
                        'record1_index': i,
                        'record1': record1,
                        'record2_index': j,
                        'record2': record2,
                        'similarity_scores': scores,
                        'source': 'within_list'
                    })
                
                processed_pairs.add(pair_key)
        
        return duplicates
    
    def find_duplicates_between_lists(self, list1: List[Dict], list2: List[Dict]) -> List[Dict]:
        """
        Find duplicates between two lists of records.
        
        Args:
            list1: First list of record dictionaries
            list2: Second list of record dictionaries
            
        Returns:
            List of duplicate pairs with similarity scores
        """
        duplicates = []
        
        for i, record1 in enumerate(list1):
            for j, record2 in enumerate(list2):
                is_dup, scores = self.is_duplicate(record1, record2)
                
                if is_dup:
                    duplicates.append({
                        'record1_index': i,
                        'record1': record1,
                        'record2_index': j,
                        'record2': record2,
                        'similarity_scores': scores,
                        'source': 'between_lists'
                    })
        
        return duplicates
    
    def find_duplicates_with_database(self, records: List[Dict], 
                                     db_companies: List) -> List[Dict]:
        """
        Find duplicates between records and existing database companies.
        
        Args:
            records: List of record dictionaries from CSV
            db_companies: List of Company objects from database
            
        Returns:
            List of duplicate pairs with similarity scores
        """
        duplicates = []
        
        for i, record in enumerate(records):
            for db_company in db_companies:
                # Convert database company to dict format
                db_record = {
                    'company_name': db_company.company_name,
                    'address': db_company.address,
                    'city': db_company.city,
                    'state': db_company.state,
                    'zip': db_company.zip,
                    'phone_number': db_company.phone_number,
                    'website': db_company.website
                }
                
                is_dup, scores = self.is_duplicate(record, db_record)
                
                if is_dup:
                    duplicates.append({
                        'record_index': i,
                        'csv_record': record,
                        'db_company_id': db_company.company_id,
                        'db_company': db_record,
                        'similarity_scores': scores,
                        'source': 'database'
                    })
        
        return duplicates

