"""
Data normalization module.
Handles normalization of company names, addresses, and other data for duplicate detection.
"""

import re
import usaddress
import math
from typing import Dict, Optional


class DataNormalizer:
    """Normalizes company data for duplicate detection."""
    
    # Common company suffixes and abbreviations
    COMPANY_SUFFIXES = {
        'inc', 'incorporated', 'inc.', 'llc', 'ltd', 'limited', 'ltd.', 
        'corp', 'corporation', 'corp.', 'co', 'company', 'co.', 'plc',
        'lp', 'llp', 'pc', 'pa', 'p.c.', 'p.a.', 'llc.', 'llp.'
    }
    
    # Common street abbreviations
    STREET_ABBREVIATIONS = {
        'street': 'st', 'avenue': 'ave', 'road': 'rd', 'boulevard': 'blvd',
        'drive': 'dr', 'lane': 'ln', 'court': 'ct', 'circle': 'cir',
        'parkway': 'pkwy', 'place': 'pl', 'northwest': 'nw', 'northeast': 'ne',
        'southwest': 'sw', 'southeast': 'se', 'north': 'n', 'south': 's',
        'east': 'e', 'west': 'w', 'suite': 'ste', 'apartment': 'apt'
    }
    
    @staticmethod
    def _safe_str(value) -> str:
        """Safely convert value to string, handling NaN and None."""
        if value is None:
            return ""
        if isinstance(value, float) and math.isnan(value):
            return ""
        return str(value)
    
    @staticmethod
    def normalize_company_name(name: str) -> str:
        """
        Normalize company name for comparison.
        
        Args:
            name: Company name string
            
        Returns:
            Normalized company name
        """
        name = DataNormalizer._safe_str(name)
        if not name:
            return ""
        
        # Convert to lowercase
        normalized = name.lower().strip()
        
        # Remove common punctuation
        normalized = re.sub(r'[^\w\s]', ' ', normalized)
        
        # Remove extra whitespace
        normalized = re.sub(r'\s+', ' ', normalized)
        
        # Remove common company suffixes for comparison
        words = normalized.split()
        filtered_words = []
        for word in words:
            if word not in DataNormalizer.COMPANY_SUFFIXES:
                filtered_words.append(word)
        
        normalized = ' '.join(filtered_words)
        
        # Remove common business prefixes
        prefixes = ['the ', 'a ']
        for prefix in prefixes:
            if normalized.startswith(prefix):
                normalized = normalized[len(prefix):]
        
        return normalized.strip()
    
    @staticmethod
    def normalize_address(address: str) -> str:
        """
        Normalize address string for comparison.
        
        Args:
            address: Address string (may contain multiple address lines)
            
        Returns:
            Normalized address string
        """
        # Combine address lines if needed
        if isinstance(address, list):
            address = ' '.join(DataNormalizer._safe_str(a) for a in address if a)
        
        address = DataNormalizer._safe_str(address).strip()
        
        if not address:
            return ""
        
        # Convert to lowercase
        normalized = address.lower()
        
        # Normalize street abbreviations
        words = normalized.split()
        normalized_words = []
        for word in words:
            # Remove punctuation
            word = re.sub(r'[^\w]', '', word)
            # Replace with abbreviation if applicable
            word = DataNormalizer.STREET_ABBREVIATIONS.get(word, word)
            normalized_words.append(word)
        
        normalized = ' '.join(normalized_words)
        
        # Remove common address words for comparison
        normalized = re.sub(r'\b(suite|ste|apt|apartment|unit|#)\s*\w*\b', '', normalized)
        
        # Remove extra whitespace
        normalized = re.sub(r'\s+', ' ', normalized)
        
        return normalized.strip()
    
    @staticmethod
    def normalize_zip(zip_code: str) -> str:
        """
        Normalize ZIP code (extract first 5 digits).
        
        Args:
            zip_code: ZIP code string
            
        Returns:
            First 5 digits of ZIP code
        """
        zip_code = DataNormalizer._safe_str(zip_code)
        if not zip_code:
            return ""
        
        # Extract digits only
        digits = re.sub(r'\D', '', zip_code)
        
        # Return first 5 digits
        return digits[:5] if digits else ""
    
    @staticmethod
    def normalize_state(state: str) -> str:
        """
        Normalize state name or abbreviation.
        
        Args:
            state: State name or abbreviation
            
        Returns:
            Uppercase state abbreviation
        """
        state = DataNormalizer._safe_str(state)
        if not state:
            return ""
        
        state = state.strip().upper()
        
        # State abbreviation mapping
        state_map = {
            'ALABAMA': 'AL', 'ALASKA': 'AK', 'ARIZONA': 'AZ', 'ARKANSAS': 'AR',
            'CALIFORNIA': 'CA', 'COLORADO': 'CO', 'CONNECTICUT': 'CT', 'DELAWARE': 'DE',
            'FLORIDA': 'FL', 'GEORGIA': 'GA', 'HAWAII': 'HI', 'IDAHO': 'ID',
            'ILLINOIS': 'IL', 'INDIANA': 'IN', 'IOWA': 'IA', 'KANSAS': 'KS',
            'KENTUCKY': 'KY', 'LOUISIANA': 'LA', 'MAINE': 'ME', 'MARYLAND': 'MD',
            'MASSACHUSETTS': 'MA', 'MICHIGAN': 'MI', 'MINNESOTA': 'MN', 'MISSISSIPPI': 'MS',
            'MISSOURI': 'MO', 'MONTANA': 'MT', 'NEBRASKA': 'NE', 'NEVADA': 'NV',
            'NEW HAMPSHIRE': 'NH', 'NEW JERSEY': 'NJ', 'NEW MEXICO': 'NM', 'NEW YORK': 'NY',
            'NORTH CAROLINA': 'NC', 'NORTH DAKOTA': 'ND', 'OHIO': 'OH', 'OKLAHOMA': 'OK',
            'OREGON': 'OR', 'PENNSYLVANIA': 'PA', 'RHODE ISLAND': 'RI', 'SOUTH CAROLINA': 'SC',
            'SOUTH DAKOTA': 'SD', 'TENNESSEE': 'TN', 'TEXAS': 'TX', 'UTAH': 'UT',
            'VERMONT': 'VT', 'VIRGINIA': 'VA', 'WASHINGTON': 'WA', 'WEST VIRGINIA': 'WV',
            'WISCONSIN': 'WI', 'WYOMING': 'WY', 'DISTRICT OF COLUMBIA': 'DC'
        }
        
        # Check if it's already an abbreviation
        if len(state) == 2 and state in state_map.values():
            return state
        
        # Try to find full name
        return state_map.get(state, state[:2] if len(state) >= 2 else state)
    
    @staticmethod
    def normalize_city(city: str) -> str:
        """
        Normalize city name.
        
        Args:
            city: City name string
            
        Returns:
            Normalized city name
        """
        city = DataNormalizer._safe_str(city)
        if not city:
            return ""
        
        # Convert to lowercase and strip
        normalized = city.lower().strip()
        
        # Remove common punctuation
        normalized = re.sub(r'[^\w\s]', ' ', normalized)
        
        # Remove extra whitespace
        normalized = re.sub(r'\s+', ' ', normalized)
        
        return normalized.strip()
    
    @staticmethod
    def parse_address_line(address_line: str) -> Dict[str, Optional[str]]:
        """
        Parse address line to extract components.
        
        Args:
            address_line: Address string (e.g., "218 Peachtree Street NW")
            
        Returns:
            Dictionary with address components
        """
        address_line = DataNormalizer._safe_str(address_line)
        if not address_line:
            return {'street': None, 'city': None, 'state': None, 'zip': None}
        
        try:
            # Try using usaddress library for parsing
            parsed, address_type = usaddress.tag(address_line)
            
            result = {
                'street': None,
                'city': None,
                'state': None,
                'zip': None
            }
            
            # Extract street address
            street_parts = []
            for key in ['AddressNumber', 'StreetNamePreDirectional', 'StreetName', 
                       'StreetNamePostType', 'StreetNamePostDirectional']:
                if key in parsed:
                    street_parts.append(str(parsed[key]))
            if street_parts:
                result['street'] = ' '.join(street_parts)
            
            # Extract city
            if 'PlaceName' in parsed:
                result['city'] = parsed['PlaceName']
            
            # Extract state
            if 'StateName' in parsed:
                result['state'] = DataNormalizer.normalize_state(parsed['StateName'])
            elif 'StateAbbreviation' in parsed:
                result['state'] = parsed['StateAbbreviation'].upper()
            
            # Extract ZIP
            if 'ZipCode' in parsed:
                result['zip'] = DataNormalizer.normalize_zip(parsed['ZipCode'])
            
            return result
            
        except Exception:
            # Fallback: simple parsing
            # Check if address contains city, state, zip pattern
            match = re.search(r'([^,]+),\s*([A-Z]{2})\s*(\d{5})', address_line)
            if match:
                return {
                    'street': address_line[:match.start()].strip(),
                    'city': match.group(1).strip(),
                    'state': match.group(2).upper(),
                    'zip': match.group(3)
                }
            
            # If no pattern match, return street only
            return {
                'street': address_line.strip(),
                'city': None,
                'state': None,
                'zip': None
            }
    
    @staticmethod
    def normalize_phone(phone: str) -> str:
        """
        Normalize phone number (extract digits only).
        
        Args:
            phone: Phone number string
            
        Returns:
            Normalized phone number (digits only)
        """
        phone = DataNormalizer._safe_str(phone)
        if not phone:
            return ""
        
        # Extract digits only
        digits = re.sub(r'\D', '', phone)
        
        # Remove leading 1 if present (US country code)
        if digits.startswith('1') and len(digits) == 11:
            digits = digits[1:]
        
        return digits[:10] if len(digits) >= 10 else digits

