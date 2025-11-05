"""
Database module for CRM system.
Handles database schema creation and connection management.
"""

from sqlalchemy import create_engine, Column, Integer, String, MetaData, Table
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.exc import SQLAlchemyError
import os
from dotenv import load_dotenv

load_dotenv()

Base = declarative_base()


class Company(Base):
    """Company table model matching CRM schema."""
    __tablename__ = 'company'
    
    company_id = Column(Integer, primary_key=True, autoincrement=True)
    company_name = Column(String(255), nullable=False)
    address = Column(String(255))
    city = Column(String(100))
    state = Column(String(50))
    zip = Column(String(20))
    phone_number = Column(String(50))
    website = Column(String(255))
    primary_contact = Column(String(255))
    
    def __repr__(self):
        return f"<Company(id={self.company_id}, name='{self.company_name}')>"


class DatabaseManager:
    """Manages database connections and operations."""
    
    def __init__(self, database_url=None):
        """
        Initialize database manager.
        
        Args:
            database_url: SQLAlchemy database URL. Defaults to SQLite if not provided.
        """
        if database_url is None:
            # Default to SQLite for demo purposes
            db_path = os.getenv('DATABASE_PATH', 'crm_database.db')
            database_url = f'sqlite:///{db_path}'
        
        self.engine = create_engine(database_url, echo=False)
        self.SessionLocal = sessionmaker(bind=self.engine)
        self.create_tables()
    
    def create_tables(self):
        """Create all database tables."""
        Base.metadata.create_all(self.engine)
    
    def get_session(self):
        """Get a database session."""
        return self.SessionLocal()
    
    def get_all_companies(self):
        """Retrieve all companies from the database."""
        session = self.get_session()
        try:
            companies = session.query(Company).all()
            return companies
        finally:
            session.close()
    
    def company_exists(self, normalized_name, normalized_address, city, state):
        """
        Check if a company already exists in the database.
        
        Args:
            normalized_name: Normalized company name
            normalized_address: Normalized address
            city: City
            state: State
            
        Returns:
            Company object if found, None otherwise
        """
        session = self.get_session()
        try:
            # This is a simplified check - actual duplicate detection is done in the ETL process
            company = session.query(Company).filter(
                Company.company_name.ilike(f'%{normalized_name}%'),
                Company.city == city,
                Company.state == state
            ).first()
            return company
        finally:
            session.close()
    
    def insert_company(self, company_data):
        """
        Insert a new company into the database.
        
        Args:
            company_data: Dictionary containing company information
            
        Returns:
            Company object
        """
        session = self.get_session()
        try:
            company = Company(**company_data)
            session.add(company)
            session.commit()
            session.refresh(company)
            return company
        except SQLAlchemyError as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def bulk_insert_companies(self, companies_data):
        """
        Bulk insert companies into the database.
        
        Args:
            companies_data: List of dictionaries containing company information
            
        Returns:
            List of inserted Company objects
        """
        session = self.get_session()
        try:
            companies = [Company(**data) for data in companies_data]
            session.add_all(companies)
            session.commit()
            for company in companies:
                session.refresh(company)
            return companies
        except SQLAlchemyError as e:
            session.rollback()
            raise e
        finally:
            session.close()

