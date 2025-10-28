"""
AUTOMATION DATABASE MODELS
===========================
SQLAlchemy models for logging communications and managing parent contacts
"""

from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
from automation_config import config

Base = declarative_base()

class Parent(Base):
    """Parent/Guardian contact information"""
    __tablename__ = 'parents'
    
    id = Column(Integer, primary_key=True)
    student_id = Column(String(50), nullable=False, index=True)
    student_name = Column(String(200), nullable=False)
    parent_name = Column(String(200), nullable=False)
    email = Column(String(200), nullable=True)
    phone = Column(String(20), nullable=True)
    preferred_contact = Column(String(20), default='email')  # email, sms, voice, all
    language = Column(String(10), default='en')  # en, es, fr, etc.
    class_id = Column(String(50), nullable=True)
    class_name = Column(String(200), nullable=True)
    automation_enabled = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    communications = relationship('CommunicationLog', back_populates='parent', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f"<Parent(student={self.student_name}, parent={self.parent_name}, email={self.email})>"


class CommunicationLog(Base):
    """Log of all communications sent to parents"""
    __tablename__ = 'communication_logs'
    
    id = Column(Integer, primary_key=True)
    parent_id = Column(Integer, ForeignKey('parents.id'), nullable=False)
    student_id = Column(String(50), nullable=False, index=True)
    student_name = Column(String(200), nullable=False)
    
    # Communication details
    communication_type = Column(String(20), nullable=False)  # email, sms, voice
    status = Column(String(20), nullable=False)  # sent, failed, pending, delivered
    subject = Column(String(500), nullable=True)
    message = Column(Text, nullable=True)
    
    # Prediction data that triggered communication
    predicted_grade = Column(Float, nullable=True)
    confidence = Column(Float, nullable=True)
    grade_letter = Column(String(5), nullable=True)
    previous_grade = Column(Float, nullable=True)
    
    # AI suggestions included
    ai_suggestions = Column(Text, nullable=True)
    
    # Delivery details
    recipient = Column(String(200), nullable=True)  # email address or phone number
    provider_message_id = Column(String(200), nullable=True)  # SendGrid/Twilio message ID
    error_message = Column(Text, nullable=True)
    
    # Timing
    sent_at = Column(DateTime, default=datetime.utcnow)
    delivered_at = Column(DateTime, nullable=True)
    
    # Metadata
    triggered_by = Column(String(50), default='auto')  # auto, manual, scheduled
    batch_id = Column(String(100), nullable=True)  # For batch operations
    
    # Relationships
    parent = relationship('Parent', back_populates='communications')
    
    def __repr__(self):
        return f"<CommunicationLog(type={self.communication_type}, status={self.status}, student={self.student_name})>"


class AutomationSettings(Base):
    """Global and class-specific automation settings"""
    __tablename__ = 'automation_settings'
    
    id = Column(Integer, primary_key=True)
    class_id = Column(String(50), nullable=True, unique=True)  # NULL = global settings
    class_name = Column(String(200), nullable=True)
    
    # Feature toggles
    email_enabled = Column(Boolean, default=True)
    sms_enabled = Column(Boolean, default=False)
    voice_enabled = Column(Boolean, default=False)
    ai_suggestions_enabled = Column(Boolean, default=True)
    
    # Notification rules
    notify_on_prediction = Column(Boolean, default=True)
    notify_on_low_grade = Column(Boolean, default=True)
    notify_on_improvement = Column(Boolean, default=True)
    notify_on_decline = Column(Boolean, default=True)
    
    # Thresholds
    low_grade_threshold = Column(Float, default=70.0)
    warning_threshold = Column(Float, default=80.0)
    improvement_threshold = Column(Float, default=5.0)  # Points improved
    decline_threshold = Column(Float, default=5.0)  # Points declined
    
    # Schedule
    batch_enabled = Column(Boolean, default=True)
    batch_hour = Column(Integer, default=18)  # 6 PM
    batch_minute = Column(Integer, default=0)
    batch_days = Column(String(50), default='1,2,3,4,5')  # Monday-Friday
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(String(100), nullable=True)
    
    def __repr__(self):
        return f"<AutomationSettings(class={self.class_name or 'Global'}, email={self.email_enabled})>"


# Database initialization
def init_database():
    """Initialize database and create tables"""
    engine = create_engine(config.DATABASE_URL, echo=False)
    Base.metadata.create_all(engine)
    return engine


def get_session():
    """Get database session"""
    engine = create_engine(config.DATABASE_URL, echo=False)
    Session = sessionmaker(bind=engine)
    return Session()


# Initialize database on module import
try:
    engine = init_database()
    print("[OK] Automation database initialized")
except Exception as e:
    print(f"[WARNING] Database initialization error: {e}")
