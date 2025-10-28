"""
AUTOMATION CONFIGURATION
========================
Configuration management for parent notification automation system
"""

import os
from typing import Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class AutomationConfig:
    """Central configuration for automation services"""
    
    # School Information
    SCHOOL_NAME = os.getenv('SCHOOL_NAME', 'School Administration')
    
    # Email Configuration (SendGrid or Gmail) - NO hardcoded defaults
    EMAIL_SERVICE = os.getenv('EMAIL_SERVICE', '')  # Will be detected from universal services
    # Generic from-address used across providers if available
    EMAIL_FROM = os.getenv('EMAIL_FROM', '')
    SENDGRID_API_KEY = os.getenv('SENDGRID_API_KEY', '')
    SENDGRID_FROM_EMAIL = os.getenv('SENDGRID_FROM_EMAIL', '')
    
    # Gmail Configuration (if using Gmail)
    GMAIL_USER = os.getenv('GMAIL_USER', '')
    GMAIL_APP_PASSWORD = os.getenv('GMAIL_APP_PASSWORD', '')
    
    # Twilio Configuration (Voice & SMS)
    TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID', '')
    TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN', '')
    TWILIO_PHONE_NUMBER = os.getenv('TWILIO_PHONE_NUMBER', '')
    TWILIO_VOICE_ENABLED = os.getenv('TWILIO_VOICE_ENABLED', 'false').lower() == 'true'
    
    # LLM Configuration (for AI suggestions) - NO hardcoded defaults
    LLM_PROVIDER = os.getenv('LLM_PROVIDER', '')  # Will be detected from universal services
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
    ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY', '')
    LLM_MODEL = os.getenv('LLM_MODEL', 'gpt-4o-mini')  # or 'claude-3-5-sonnet-20241022'
    
    # Scheduler Configuration
    SCHEDULER_ENABLED = os.getenv('SCHEDULER_ENABLED', 'true').lower() == 'true'
    BATCH_SCHEDULE_HOUR = int(os.getenv('BATCH_SCHEDULE_HOUR', '18'))  # 6 PM daily
    BATCH_SCHEDULE_MINUTE = int(os.getenv('BATCH_SCHEDULE_MINUTE', '0'))
    
    # Database Configuration
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///automation.db')
    
    # Automation Features Toggle
    AUTO_EMAIL_ENABLED = os.getenv('AUTO_EMAIL_ENABLED', 'true').lower() == 'true'
    AUTO_SMS_ENABLED = os.getenv('AUTO_SMS_ENABLED', 'false').lower() == 'true'
    AUTO_VOICE_ENABLED = os.getenv('AUTO_VOICE_ENABLED', 'false').lower() == 'true'
    AI_SUGGESTIONS_ENABLED = os.getenv('AI_SUGGESTIONS_ENABLED', 'true').lower() == 'true'
    
    # Notification Thresholds
    LOW_GRADE_THRESHOLD = float(os.getenv('LOW_GRADE_THRESHOLD', '70.0'))  # Below this = urgent
    WARNING_GRADE_THRESHOLD = float(os.getenv('WARNING_GRADE_THRESHOLD', '80.0'))  # Below this = warning
    
    # Rate Limiting
    MAX_EMAILS_PER_HOUR = int(os.getenv('MAX_EMAILS_PER_HOUR', '100'))
    MAX_SMS_PER_HOUR = int(os.getenv('MAX_SMS_PER_HOUR', '50'))
    MAX_CALLS_PER_HOUR = int(os.getenv('MAX_CALLS_PER_HOUR', '20'))
    
    @classmethod
    def validate(cls) -> Dict[str, bool]:
        """Validate configuration and return status of each service"""
        validation = {
            'email': False,
            'sms': False,
            'voice': False,
            'ai_suggestions': False,
            'database': True  # SQLite always works
        }
        
        # Email validation
        # Prefer universal service registry if available
        try:
            from universal_service_adapter import service_registry
            if service_registry.services.get('email'):
                validation['email'] = True
        except Exception:
            pass
        # Legacy fallbacks
        if not validation['email']:
            if cls.EMAIL_SERVICE == 'sendgrid' and cls.SENDGRID_API_KEY:
                validation['email'] = True
            elif cls.EMAIL_SERVICE == 'gmail' and cls.GMAIL_USER and cls.GMAIL_APP_PASSWORD:
                validation['email'] = True
        
        # SMS/Voice validation
        if cls.TWILIO_ACCOUNT_SID and cls.TWILIO_AUTH_TOKEN and cls.TWILIO_PHONE_NUMBER:
            validation['sms'] = True
            validation['voice'] = True
        
        # AI validation
        if cls.LLM_PROVIDER == 'openai' and cls.OPENAI_API_KEY:
            validation['ai_suggestions'] = True
        elif cls.LLM_PROVIDER == 'anthropic' and cls.ANTHROPIC_API_KEY:
            validation['ai_suggestions'] = True
        
        return validation
    
    @classmethod
    def get_status(cls) -> Dict[str, Any]:
        """Get current configuration status"""
        validation = cls.validate()
        
        # Import here to avoid circular dependency
        try:
            from universal_service_adapter import service_registry
            
            # Get actual service names from registry (dynamic!)
            email_service_name = 'None'
            sms_service_name = 'None'
            voice_service_name = 'None'
            ai_provider_name = 'None'
            
            # Priority: Universal service registry > Environment variables
            if service_registry.services.get('email'):
                email_service_name = list(service_registry.services['email'].values())[0].service_name
            elif cls.EMAIL_SERVICE:
                # Fallback to environment variable, but make it readable
                email_service_name = cls.EMAIL_SERVICE.replace('_', ' ').title()
            elif cls.SENDGRID_API_KEY:
                email_service_name = 'SendGrid'
            elif cls.GMAIL_USER:
                email_service_name = 'Gmail'
            
            if service_registry.services.get('sms'):
                sms_service_name = list(service_registry.services['sms'].values())[0].service_name
                voice_service_name = sms_service_name  # Same service for SMS and voice
            elif cls.TWILIO_ACCOUNT_SID:
                sms_service_name = 'Twilio'
                voice_service_name = 'Twilio'
            
            if service_registry.services.get('ai'):
                ai_provider_name = list(service_registry.services['ai'].values())[0].service_name
            elif cls.LLM_PROVIDER:
                # Fallback to environment variable, but make it readable
                ai_provider_name = cls.LLM_PROVIDER.replace('_', ' ').title()
            elif cls.OPENAI_API_KEY:
                ai_provider_name = 'OpenAI'
            elif cls.ANTHROPIC_API_KEY:
                ai_provider_name = 'Anthropic'
                
        except ImportError:
            # Fallback if service_registry not available
            email_service_name = cls.EMAIL_SERVICE.replace('_', ' ').title() if cls.EMAIL_SERVICE else 'None'
            sms_service_name = 'Twilio' if cls.TWILIO_ACCOUNT_SID else 'None'
            voice_service_name = 'Twilio' if cls.TWILIO_ACCOUNT_SID else 'None'
            ai_provider_name = cls.LLM_PROVIDER.replace('_', ' ').title() if cls.LLM_PROVIDER else 'None'
        
        return {
            'email_service': email_service_name,
            'sms_service': sms_service_name,
            'voice_service': voice_service_name,
            'email_configured': validation['email'],
            'sms_configured': validation['sms'],
            'voice_configured': validation['voice'],
            'ai_configured': validation['ai_suggestions'],
            'llm_provider': ai_provider_name,
            'llm_model': cls.LLM_MODEL,
            'scheduler_enabled': cls.SCHEDULER_ENABLED,
            'batch_time': f"{cls.BATCH_SCHEDULE_HOUR:02d}:{cls.BATCH_SCHEDULE_MINUTE:02d}",
            'features': {
                'auto_email': cls.AUTO_EMAIL_ENABLED,
                'auto_sms': cls.AUTO_SMS_ENABLED,
                'auto_voice': cls.AUTO_VOICE_ENABLED,
                'ai_suggestions': cls.AI_SUGGESTIONS_ENABLED
            },
            'thresholds': {
                'low_grade': cls.LOW_GRADE_THRESHOLD,
                'warning_grade': cls.WARNING_GRADE_THRESHOLD
            }
        }


# Export singleton config
config = AutomationConfig()
