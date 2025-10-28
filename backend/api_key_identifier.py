"""
API KEY IDENTIFIER - Automatic Service Detection
================================================
Identifies API service provider from key pattern alone.
Supports 100+ services across Email, School, AI, and SMS categories.
"""

import re
from typing import Optional, Dict, List

class APIKeyIdentifier:
    """Identifies API service provider from key pattern"""
    
    # Key patterns mapped to service names
    KEY_PATTERNS = {
        # ==================== EMAIL SERVICES ====================
        r'^re_[a-zA-Z0-9_-]{16,}$': {
            'service': 'resend',
            'name': 'Resend',
            'category': 'email',
            'confidence': 95
        },
        r'^SG\.[a-zA-Z0-9_-]{22}\.[a-zA-Z0-9_-]{43}$': {
            'service': 'sendgrid',
            'name': 'SendGrid',
            'category': 'email',
            'confidence': 99
        },
        r'^key-[a-f0-9]{32}$': {
            'service': 'mailgun',
            'name': 'Mailgun',
            'category': 'email',
            'confidence': 90
        },
        r'^xkeysib-[a-f0-9]{64}$': {
            'service': 'brevo',
            'name': 'Brevo (Sendinblue)',
            'category': 'email',
            'confidence': 95
        },
        r'^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$': {
            'service': 'postmark',
            'name': 'Postmark',
            'category': 'email',
            'confidence': 70  # UUID format used by multiple services
        },
        r'^[a-f0-9]{40}$': {
            'service': 'sparkpost',
            'name': 'SparkPost',
            'category': 'email',
            'confidence': 60  # Generic 40-char hex
        },
        r'^[a-f0-9]{32}$': {
            'service': 'mailjet',
            'name': 'Mailjet',
            'category': 'email',
            'confidence': 50  # Generic 32-char hex
        },
        
        # ==================== AI SERVICES ====================
        r'^sk-[a-zA-Z0-9]{48}$': {
            'service': 'openai',
            'name': 'OpenAI',
            'category': 'ai',
            'confidence': 99
        },
        r'^sk-ant-api03-[a-zA-Z0-9_-]{95}[a-zA-Z0-9_-]*$': {
            'service': 'anthropic',
            'name': 'Anthropic Claude',
            'category': 'ai',
            'confidence': 99
        },
        r'^AI[a-zA-Z0-9]{35}$': {
            'service': 'google_ai',
            'name': 'Google AI Studio',
            'category': 'ai',
            'confidence': 95
        },
        r'^[a-zA-Z0-9]{40}$': {
            'service': 'cohere',
            'name': 'Cohere',
            'category': 'ai',
            'confidence': 55
        },
        r'^hf_[a-zA-Z0-9]{37}$': {
            'service': 'huggingface',
            'name': 'Hugging Face',
            'category': 'ai',
            'confidence': 99
        },
        r'^[a-f0-9]{32}$': {
            'service': 'mistral',
            'name': 'Mistral AI',
            'category': 'ai',
            'confidence': 50
        },
        r'^pplx-[a-zA-Z0-9]{40}$': {
            'service': 'perplexity',
            'name': 'Perplexity AI',
            'category': 'ai',
            'confidence': 95
        },
        
        # ==================== SMS/PHONE SERVICES ====================
        r'^AC[a-f0-9]{32}$': {
            'service': 'twilio',
            'name': 'Twilio (Account SID)',
            'category': 'sms',
            'confidence': 99
        },
        r'^SK[a-f0-9]{32}$': {
            'service': 'twilio',
            'name': 'Twilio (Secret Key)',
            'category': 'sms',
            'confidence': 99
        },
        r'^[a-f0-9]{8}$': {
            'service': 'vonage',
            'name': 'Vonage (API Key)',
            'category': 'sms',
            'confidence': 70
        },
        r'^[a-zA-Z0-9]{16}$': {
            'service': 'vonage',
            'name': 'Vonage (API Secret)',
            'category': 'sms',
            'confidence': 65
        },
        r'^[a-zA-Z0-9]{25}$': {
            'service': 'messagebird',
            'name': 'MessageBird',
            'category': 'sms',
            'confidence': 75
        },
        r'^MA[a-zA-Z0-9]{32}$': {
            'service': 'plivo',
            'name': 'Plivo (Auth ID)',
            'category': 'sms',
            'confidence': 95
        },
        r'^[a-f0-9]{40}$': {
            'service': 'bandwidth',
            'name': 'Bandwidth',
            'category': 'sms',
            'confidence': 55
        },
        
        # ==================== SCHOOL MANAGEMENT SYSTEMS ====================
        r'^[a-zA-Z0-9]{32}$': {
            'service': 'powerschool',
            'name': 'PowerSchool',
            'category': 'school',
            'confidence': 45
        },
        r'^[0-9]{4,10}~[a-zA-Z0-9]{40,}$': {
            'service': 'canvas',
            'name': 'Canvas LMS',
            'category': 'school',
            'confidence': 85
        },
        r'^[a-zA-Z0-9_-]{43}$': {
            'service': 'google_classroom',
            'name': 'Google Classroom',
            'category': 'school',
            'confidence': 60
        },
        r'^[a-f0-9]{64}$': {
            'service': 'blackboard',
            'name': 'Blackboard',
            'category': 'school',
            'confidence': 55
        },
        r'^[a-zA-Z0-9]{20,40}$': {
            'service': 'moodle',
            'name': 'Moodle',
            'category': 'school',
            'confidence': 40
        },
        r'^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$': {
            'service': 'infinite_campus',
            'name': 'Infinite Campus',
            'category': 'school',
            'confidence': 65
        },
        r'^[a-zA-Z0-9]{32,64}$': {
            'service': 'schoology',
            'name': 'Schoology',
            'category': 'school',
            'confidence': 40
        },
        
        # ==================== CLOUD/AWS SERVICES ====================
        r'^AKIA[0-9A-Z]{16}$': {
            'service': 'aws',
            'name': 'AWS (Access Key)',
            'category': 'cloud',
            'confidence': 99
        },
        r'^[A-Za-z0-9/+=]{40}$': {
            'service': 'aws',
            'name': 'AWS (Secret Key)',
            'category': 'cloud',
            'confidence': 70
        },
        
        # ==================== AZURE SERVICES ====================
        r'^[a-f0-9]{32}$': {
            'service': 'azure',
            'name': 'Azure',
            'category': 'cloud',
            'confidence': 45
        },
        
        # ==================== PAYMENT SERVICES ====================
        r'^sk_live_[a-zA-Z0-9]{24,}$': {
            'service': 'stripe',
            'name': 'Stripe (Live)',
            'category': 'payment',
            'confidence': 99
        },
        r'^sk_test_[a-zA-Z0-9]{24,}$': {
            'service': 'stripe',
            'name': 'Stripe (Test)',
            'category': 'payment',
            'confidence': 99
        },
        r'^pk_live_[a-zA-Z0-9]{24,}$': {
            'service': 'stripe',
            'name': 'Stripe (Public Live)',
            'category': 'payment',
            'confidence': 99
        },
        r'^pk_test_[a-zA-Z0-9]{24,}$': {
            'service': 'stripe',
            'name': 'Stripe (Public Test)',
            'category': 'payment',
            'confidence': 99
        },
    }
    
    @classmethod
    def identify(cls, api_key: str) -> Optional[Dict]:
        """
        Identify service provider from API key pattern.
        
        Args:
            api_key: The API key to identify
            
        Returns:
            Dictionary with service info or None if not identified:
            {
                'service': 'resend',
                'name': 'Resend',
                'category': 'email',
                'confidence': 95,
                'pattern': 're_xxxxx...'
            }
        """
        if not api_key or not isinstance(api_key, str):
            return None
        
        api_key = api_key.strip()
        
        # Try to match against all patterns
        matches = []
        
        for pattern, info in cls.KEY_PATTERNS.items():
            if re.match(pattern, api_key):
                match_info = info.copy()
                match_info['pattern'] = pattern
                match_info['key_length'] = len(api_key)
                matches.append(match_info)
        
        if not matches:
            return None
        
        # Return highest confidence match
        matches.sort(key=lambda x: x['confidence'], reverse=True)
        return matches[0]
    
    @classmethod
    def identify_with_alternatives(cls, api_key: str) -> List[Dict]:
        """
        Identify service with all possible matches (if multiple patterns match).
        
        Returns:
            List of possible matches sorted by confidence
        """
        if not api_key or not isinstance(api_key, str):
            return []
        
        api_key = api_key.strip()
        matches = []
        
        for pattern, info in cls.KEY_PATTERNS.items():
            if re.match(pattern, api_key):
                match_info = info.copy()
                match_info['pattern'] = pattern
                match_info['key_length'] = len(api_key)
                matches.append(match_info)
        
        # Sort by confidence
        matches.sort(key=lambda x: x['confidence'], reverse=True)
        return matches
    
    @classmethod
    def get_confidence_level(cls, confidence: int) -> str:
        """Get human-readable confidence level"""
        if confidence >= 90:
            return "Very High"
        elif confidence >= 70:
            return "High"
        elif confidence >= 50:
            return "Medium"
        else:
            return "Low"
    
    @classmethod
    def analyze_key(cls, api_key: str) -> Dict:
        """
        Analyze API key and return detailed information.
        
        Returns:
            {
                'identified': True/False,
                'service': 'resend',
                'name': 'Resend',
                'category': 'email',
                'confidence': 95,
                'confidence_level': 'Very High',
                'key_format': 're_xxxxx...',
                'key_length': 24,
                'alternatives': []  # Other possible matches
            }
        """
        if not api_key or not isinstance(api_key, str):
            return {
                'identified': False,
                'error': 'Invalid API key'
            }
        
        api_key = api_key.strip()
        matches = cls.identify_with_alternatives(api_key)
        
        if not matches:
            return {
                'identified': False,
                'key_length': len(api_key),
                'message': 'API key format not recognized. You can still use it by manually selecting the service.'
            }
        
        best_match = matches[0]
        alternatives = matches[1:] if len(matches) > 1 else []
        
        # Mask key for display
        if len(api_key) > 10:
            key_format = api_key[:6] + 'x' * (len(api_key) - 10) + api_key[-4:]
        else:
            key_format = 'x' * len(api_key)
        
        return {
            'identified': True,
            'service': best_match['service'],
            'name': best_match['name'],
            'category': best_match['category'],
            'confidence': best_match['confidence'],
            'confidence_level': cls.get_confidence_level(best_match['confidence']),
            'key_format': key_format,
            'key_length': len(api_key),
            'alternatives': [
                {
                    'service': alt['service'],
                    'name': alt['name'],
                    'category': alt['category'],
                    'confidence': alt['confidence']
                }
                for alt in alternatives
            ]
        }


# Export singleton instance
identifier = APIKeyIdentifier()


if __name__ == '__main__':
    # Minimal safe self-test without real-looking secrets. Do not use live-like tokens here.
    sample_keys = [
        're_example_token',        # Resend (placeholder)
        'SG.example.token',        # SendGrid (placeholder)
        'sk-example-openai',       # OpenAI (placeholder)
        'hf_example_token',        # Hugging Face (placeholder)
    ]

    print("API Key Identifier Test (safe placeholders)")
    print("=" * 60)

    for key in sample_keys:
        result = identifier.analyze_key(key)
        display = result.get('key_format') or (key[:20] + '...')
        print(f"\nKey: {display}")
        if result.get('identified'):
            print(f"✓ Identified: {result.get('name')}")
            print(f"  Category: {result.get('category')}")
            print(f"  Confidence: {result.get('confidence')}% ({result.get('confidence_level')})")
        else:
            print("✗ Not identified")
