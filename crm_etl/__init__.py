"""
CRM ETL Pipeline Package
"""

from .etl_pipeline import ETLPipeline
from .database import DatabaseManager, Company
from .data_normalization import DataNormalizer
from .duplicate_detection import DuplicateDetector

__all__ = ['ETLPipeline', 'DatabaseManager', 'Company', 'DataNormalizer', 'DuplicateDetector']

