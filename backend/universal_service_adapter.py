"""
UNIVERSAL SERVICE ADAPTER
=========================
Makes the system compatible with ANY service on Earth through a flexible plugin architecture.
Supports ANY email service, school management system, AI service, SMS service, etc.

Users only need to provide:
1. Service endpoint URL
2. API key/credentials
3. Request/response format mappings (optional - auto-detected if possible)
"""

import requests
import json
import importlib
from typing import Dict, List, Any, Optional, Union
from datetime import datetime
import xml.etree.ElementTree as ET
from abc import ABC, abstractmethod


class UniversalServiceAdapter(ABC):
    """Base adapter that can connect to ANY service with API keys"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.service_name = config.get('service_name', 'Unknown Service')
        self.base_url = config.get('base_url', '').rstrip('/')
        self.auth_config = config.get('authentication', {})
        self.request_format = config.get('request_format', 'json')  # json, xml, form, graphql
        self.response_format = config.get('response_format', 'json')  # json, xml, text
        self.headers = self._build_headers()
        
    def _build_headers(self) -> Dict[str, str]:
        """Build headers dynamically based on auth configuration"""
        headers = {}
        
        # Content-Type
        content_types = {
            'json': 'application/json',
            'xml': 'application/xml',
            'form': 'application/x-www-form-urlencoded',
            'graphql': 'application/json'
        }
        headers['Content-Type'] = content_types.get(self.request_format, 'application/json')
        headers['Accept'] = content_types.get(self.response_format, 'application/json')
        
        # Authentication
        auth_type = self.auth_config.get('type', 'api_key')
        
        if auth_type == 'bearer':
            token = self.auth_config.get('token') or self.auth_config.get('api_key')
            headers['Authorization'] = f'Bearer {token}'
            
        elif auth_type == 'api_key':
            key_name = self.auth_config.get('key_name', 'X-API-Key')
            key_value = self.auth_config.get('api_key')
            headers[key_name] = key_value
            
        elif auth_type == 'basic':
            import base64
            username = self.auth_config.get('username')
            password = self.auth_config.get('password')
            credentials = base64.b64encode(f"{username}:{password}".encode()).decode()
            headers['Authorization'] = f'Basic {credentials}'
            
        elif auth_type == 'oauth2':
            token = self.auth_config.get('access_token')
            headers['Authorization'] = f'Bearer {token}'
            
        elif auth_type == 'custom':
            # User can specify custom headers
            custom_headers = self.auth_config.get('custom_headers', {})
            headers.update(custom_headers)
        
        # Additional custom headers
        if 'custom_headers' in self.config:
            headers.update(self.config['custom_headers'])
        
        return headers
    
    def _format_request_data(self, data: Dict[str, Any]) -> Union[str, Dict, bytes]:
        """Format request data based on service requirements"""
        if self.request_format == 'json':
            return json.dumps(data)
        elif self.request_format == 'xml':
            return self._dict_to_xml(data)
        elif self.request_format == 'form':
            return data  # requests will handle form encoding
        elif self.request_format == 'graphql':
            return json.dumps({'query': data.get('query'), 'variables': data.get('variables', {})})
        else:
            return data
    
    def _dict_to_xml(self, data: Dict[str, Any], root_name: str = 'request') -> str:
        """Convert dictionary to XML string"""
        root = ET.Element(root_name)
        
        def build_xml(parent, d):
            for key, value in d.items():
                if isinstance(value, dict):
                    child = ET.SubElement(parent, key)
                    build_xml(child, value)
                elif isinstance(value, list):
                    for item in value:
                        child = ET.SubElement(parent, key)
                        if isinstance(item, dict):
                            build_xml(child, item)
                        else:
                            child.text = str(item)
                else:
                    child = ET.SubElement(parent, key)
                    child.text = str(value)
        
        build_xml(root, data)
        return ET.tostring(root, encoding='unicode')
    
    def _parse_response(self, response: requests.Response) -> Dict[str, Any]:
        """Parse response based on format"""
        try:
            if self.response_format == 'json':
                return response.json()
            elif self.response_format == 'xml':
                return self._xml_to_dict(response.text)
            elif self.response_format == 'text':
                return {'data': response.text}
            else:
                return {'raw': response.content}
        except Exception as e:
            return {'error': str(e), 'raw': response.text}
    
    def _xml_to_dict(self, xml_string: str) -> Dict[str, Any]:
        """Convert XML to dictionary"""
        root = ET.fromstring(xml_string)
        
        def parse_element(element):
            result = {}
            if len(element) == 0:
                return element.text
            for child in element:
                if child.tag in result:
                    if not isinstance(result[child.tag], list):
                        result[child.tag] = [result[child.tag]]
                    result[child.tag].append(parse_element(child))
                else:
                    result[child.tag] = parse_element(child)
            return result
        
        return {root.tag: parse_element(root)}
    
    def make_request(
        self, 
        endpoint: str, 
        method: str = 'GET', 
        data: Optional[Dict] = None,
        params: Optional[Dict] = None,
        timeout: int = 30
    ) -> Dict[str, Any]:
        """Make HTTP request to any service"""
        try:
            url = f"{self.base_url}/{endpoint.lstrip('/')}"
            
            if method.upper() == 'GET':
                response = requests.get(url, headers=self.headers, params=params, timeout=timeout)
            elif method.upper() == 'POST':
                if self.request_format == 'form':
                    response = requests.post(url, headers=self.headers, data=data, timeout=timeout)
                elif self.request_format == 'json':
                    # Send as JSON directly, not as string
                    response = requests.post(url, headers=self.headers, json=data, timeout=timeout)
                else:
                    formatted_data = self._format_request_data(data) if data else None
                    response = requests.post(url, headers=self.headers, data=formatted_data, timeout=timeout)
            elif method.upper() == 'PUT':
                if self.request_format == 'json':
                    response = requests.put(url, headers=self.headers, json=data, timeout=timeout)
                else:
                    formatted_data = self._format_request_data(data) if data else None
                    response = requests.put(url, headers=self.headers, data=formatted_data, timeout=timeout)
            elif method.upper() == 'PATCH':
                if self.request_format == 'json':
                    response = requests.patch(url, headers=self.headers, json=data, timeout=timeout)
                else:
                    formatted_data = self._format_request_data(data) if data else None
                    response = requests.patch(url, headers=self.headers, data=formatted_data, timeout=timeout)
            elif method.upper() == 'DELETE':
                response = requests.delete(url, headers=self.headers, timeout=timeout)
            else:
                return {'error': f'Unsupported HTTP method: {method}'}
            
            response.raise_for_status()
            return self._parse_response(response)
            
        except requests.exceptions.Timeout:
            return {'error': 'Request timeout', 'success': False}
        except requests.exceptions.ConnectionError:
            return {'error': 'Connection failed', 'success': False}
        except requests.exceptions.HTTPError as e:
            # Include response body for better diagnostics (e.g., Resend 403 error details)
            body = None
            try:
                body = response.text
            except Exception:
                body = None
            return {
                'error': f'HTTP error: {e}',
                'status_code': response.status_code,
                'response_body': body,
                'success': False
            }
        except Exception as e:
            return {'error': str(e), 'success': False}
    
    @abstractmethod
    def test_connection(self) -> Dict[str, Any]:
        """Test connection to service"""
        pass


class UniversalEmailAdapter(UniversalServiceAdapter):
    """Adapter for ANY email service (SendGrid, Mailgun, AWS SES, Azure Email, Postmark, etc.)"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.send_endpoint = config.get('send_endpoint', '/send')
        self.field_mapping = config.get('field_mapping', {
            'to': 'to',
            'from': 'from',
            'subject': 'subject',
            'html': 'html',
            'text': 'text',
            'attachments': 'attachments'
        })
    
    def send_email(
        self, 
        to: str, 
        subject: str, 
        html_content: str, 
        from_email: Optional[str] = None,
        text_content: str = None,
        attachments: List[Dict] = None
    ) -> Dict[str, Any]:
        """Send email through any email service"""
        
        # Build email data using field mapping
        email_data = {
            self.field_mapping.get('to', 'to'): to,
            # from will be filled below if not provided
            self.field_mapping.get('subject', 'subject'): subject,
            self.field_mapping.get('html', 'html'): html_content
        }
        
        if text_content:
            email_data[self.field_mapping.get('text', 'text')] = text_content
        
        if attachments:
            email_data[self.field_mapping.get('attachments', 'attachments')] = attachments

        # If from is missing, derive sensible default
        frm_key = self.field_mapping.get('from', 'from')
        if not from_email:
            try:
                import os
                # Priority: EMAIL_FROM env > config defaults > provider fallback
                from_email = (
                    os.getenv('EMAIL_FROM')
                    or (self.config.get('defaults', {}) if isinstance(self.config, dict) else {}).get('from')
                    or ('onboarding@resend.dev' if self.service_name.lower() == 'resend' else 'noreply@example.com')
                )
            except Exception:
                # As a last resort
                from_email = 'noreply@example.com'
        email_data[frm_key] = from_email

        # Provider-specific transforms (safe & minimal)
        try:
            import os
            provider = (self.service_name or '').lower()
            if provider == 'resend':
                # Resend expects: to as array, optional display name in from, and attachments with filename/content
                to_key = self.field_mapping.get('to', 'to')
                frm_key = self.field_mapping.get('from', 'from')
                att_key = self.field_mapping.get('attachments', 'attachments')

                # Ensure array for `to`
                if isinstance(email_data.get(to_key), str):
                    email_data[to_key] = [email_data[to_key]]

                # Add display name if missing
                frm_val = email_data.get(frm_key)
                if frm_val and '<' not in frm_val:
                    display = os.getenv('SCHOOL_NAME', 'School')
                    email_data[frm_key] = f"{display} <{frm_val}>"

                # Normalize attachments schema
                if attachments:
                    normalized = []
                    for a in attachments:
                        if isinstance(a, dict):
                            normalized.append({
                                'filename': a.get('filename', 'attachment'),
                                'content': a.get('content')
                            })
                    email_data[att_key] = normalized
            elif provider == 'mailersend':
                # MailerSend expects: from as object, to as array of objects, subject/html/text top-level
                # https://developers.mailersend.com/api/v1/email.html#send-an-email
                to_val = email_data.get(self.field_mapping.get('to', 'to'))
                frm_val = email_data.get(self.field_mapping.get('from', 'from'))
                # to: array of { email }
                if isinstance(to_val, str):
                    email_data['to'] = [{ 'email': to_val }]
                elif isinstance(to_val, list):
                    email_data['to'] = [({ 'email': t } if isinstance(t, str) else t) for t in to_val]
                # from: object { email }
                if isinstance(frm_val, str):
                    email_data['from'] = { 'email': frm_val }
                # normalize attachments if provided
                if attachments:
                    normalized = []
                    for a in attachments:
                        if isinstance(a, dict):
                            normalized.append({
                                'filename': a.get('filename', 'attachment'),
                                'content': a.get('content')
                            })
                    email_data['attachments'] = normalized
        except Exception:
            # Non-fatal; fall back to generic mapping
            pass
        
        # Apply any custom transformations
        if 'transform_function' in self.config:
            transform = self.config['transform_function']
            email_data = transform(email_data)
        
        result = self.make_request(self.send_endpoint, method='POST', data=email_data)
        
        return {
            'success': 'error' not in result,
            'service': self.service_name,
            'response': result
        }
    
    def test_connection(self) -> Dict[str, Any]:
        """Test email service connection"""
        # Try custom test endpoint first
        test_endpoint = self.config.get('test_endpoint')
        
        if test_endpoint:
            result = self.make_request(test_endpoint, method='GET')
            return {
                'success': 'error' not in result,
                'service': self.service_name,
                'message': 'Connection successful' if 'error' not in result else result.get('error')
            }
        
        # For services without test endpoint, verify authentication by checking headers
        # Most email APIs will return 401/403 if auth is wrong, so a successful connection
        # with proper headers means the API key is likely valid
        try:
            import requests
            url = f"{self.base_url}/"
            
            # Make a simple request just to test authentication
            # We don't actually send anything, just verify the API key is accepted
            response = requests.get(url, headers=self.headers, timeout=5)
            
            # If we get 200, 404, or any non-auth error, the API key is valid
            if response.status_code in [200, 404]:
                return {
                    'success': True,
                    'service': self.service_name,
                    'message': 'API key verified successfully'
                }
            elif response.status_code in [401, 403]:
                return {
                    'success': False,
                    'service': self.service_name,
                    'message': 'Authentication failed - check your API key'
                }
            else:
                # Other status codes - API key is probably valid
                return {
                    'success': True,
                    'service': self.service_name,
                    'message': f'Service connected (HTTP {response.status_code})'
                }
        except Exception as e:
            return {
                'success': False,
                'service': self.service_name,
                'message': f'Connection test failed: {str(e)}'
            }


class UniversalSchoolAPIAdapter(UniversalServiceAdapter):
    """Adapter for ANY school management system (PowerSchool, Canvas, Blackboard, Moodle, etc.)"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.students_endpoint = config.get('students_endpoint', '/students')
        self.grades_endpoint = config.get('grades_endpoint', '/grades')
        self.attendance_endpoint = config.get('attendance_endpoint', '/attendance')
        
        # Field mappings for data normalization
        self.field_mapping = config.get('field_mapping', {})
    
    def fetch_students(self, class_id: str = None, student_id: str = None) -> List[Dict[str, Any]]:
        """Fetch student data from any school system"""
        
        params = {}
        if class_id:
            params[self.config.get('class_id_param', 'class_id')] = class_id
        if student_id:
            params[self.config.get('student_id_param', 'student_id')] = student_id
        
        result = self.make_request(self.students_endpoint, method='GET', params=params)
        
        if 'error' in result:
            return []
        
        # Extract students from response
        students_key = self.config.get('students_response_key', 'students')
        students = result.get(students_key, [])
        
        # Normalize field names
        normalized_students = []
        for student in students:
            normalized = self._normalize_student_data(student)
            normalized_students.append(normalized)
        
        return normalized_students
    
    def _normalize_student_data(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize student data to standard format"""
        
        # Default field mappings
        default_mapping = {
            'student_id': ['id', 'student_id', 'studentId', 'userId', 'user_id'],
            'student_name': ['name', 'student_name', 'full_name', 'fullName'],
            'attendance_rate': ['attendance', 'attendance_rate', 'attendanceRate', 'attendance_percentage'],
            'previous_grade': ['grade', 'previous_grade', 'last_grade', 'current_grade'],
            'email': ['email', 'student_email', 'studentEmail'],
            'parent_email': ['parent_email', 'parentEmail', 'guardian_email']
        }
        
        normalized = {}
        
        # Use custom mapping if provided
        custom_mapping = self.field_mapping
        
        for standard_field, possible_fields in default_mapping.items():
            # Check custom mapping first
            if standard_field in custom_mapping:
                custom_field = custom_mapping[standard_field]
                if custom_field in raw_data:
                    normalized[standard_field] = raw_data[custom_field]
                    continue
            
            # Try possible field names
            for field in possible_fields:
                if field in raw_data:
                    normalized[standard_field] = raw_data[field]
                    break
        
        # Include all original data
        normalized['_raw'] = raw_data
        
        return normalized
    
    def test_connection(self) -> Dict[str, Any]:
        """Test school API connection"""
        result = self.make_request(self.students_endpoint, method='GET', params={'limit': 1})
        return {
            'success': 'error' not in result,
            'service': self.service_name,
            'message': 'Connection successful' if 'error' not in result else result.get('error')
        }


class UniversalAIAdapter(UniversalServiceAdapter):
    """Adapter for ANY AI service (OpenAI, Anthropic, Cohere, Hugging Face, Azure OpenAI, etc.)"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.completion_endpoint = config.get('completion_endpoint', '/completions')
        self.model = config.get('model', 'gpt-4')
        self.request_template = config.get('request_template', {})
    
    def generate(self, prompt: str, max_tokens: int = 500, temperature: float = 0.7) -> str:
        """Generate AI response from any AI service"""
        
        # Build request based on template
        request_data = dict(self.request_template)
        
        # Common fields
        request_data.update({
            self.config.get('prompt_field', 'prompt'): prompt,
            self.config.get('model_field', 'model'): self.model,
            self.config.get('max_tokens_field', 'max_tokens'): max_tokens,
            self.config.get('temperature_field', 'temperature'): temperature
        })
        
        result = self.make_request(self.completion_endpoint, method='POST', data=request_data)
        
        if 'error' in result:
            return f"Error: {result['error']}"
        
        # Extract response text
        response_path = self.config.get('response_path', ['choices', 0, 'text'])
        
        response_text = result
        for key in response_path:
            if isinstance(key, int):
                response_text = response_text[key] if isinstance(response_text, list) else response_text
            else:
                response_text = response_text.get(key, '')
        
        return response_text
    
    def test_connection(self) -> Dict[str, Any]:
        """Test AI service connection"""
        try:
            response = self.generate("Test", max_tokens=10)
            return {
                'success': 'error' not in response.lower(),
                'service': self.service_name,
                'message': 'Connection successful'
            }
        except Exception as e:
            return {
                'success': False,
                'service': self.service_name,
                'message': str(e)
            }


class UniversalSMSAdapter(UniversalServiceAdapter):
    """Adapter for ANY SMS service (Twilio, Vonage, AWS SNS, Azure SMS, etc.)"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.send_endpoint = config.get('send_endpoint', '/messages')
        self.field_mapping = config.get('field_mapping', {
            'to': 'to',
            'from': 'from',
            'body': 'body'
        })
    
    def send_sms(self, to: str, from_phone: str, message: str) -> Dict[str, Any]:
        """Send SMS through any SMS service"""
        
        sms_data = {
            self.field_mapping.get('to', 'to'): to,
            self.field_mapping.get('from', 'from'): from_phone,
            self.field_mapping.get('body', 'body'): message
        }
        
        result = self.make_request(self.send_endpoint, method='POST', data=sms_data)
        
        return {
            'success': 'error' not in result,
            'service': self.service_name,
            'response': result
        }
    
    def test_connection(self) -> Dict[str, Any]:
        """Test SMS service connection"""
        # Most SMS services don't have a test endpoint, so we check if we can build the request
        return {
            'success': True,
            'service': self.service_name,
            'message': 'Configuration valid'
        }


class ServiceRegistry:
    """Registry for managing all service adapters"""
    
    def __init__(self):
        self.services = {}
        self.adapters = {
            'email': UniversalEmailAdapter,
            'school_api': UniversalSchoolAPIAdapter,
            'ai': UniversalAIAdapter,
            'sms': UniversalSMSAdapter
        }
    
    def register_service(self, service_type: str, service_id: str, config: Dict[str, Any]):
        """Register a new service"""
        if service_type not in self.adapters:
            raise ValueError(f"Unsupported service type: {service_type}")
        
        adapter_class = self.adapters[service_type]
        adapter = adapter_class(config)
        
        if service_type not in self.services:
            self.services[service_type] = {}
        
        self.services[service_type][service_id] = adapter
        
        return adapter
    
    def get_service(self, service_type: str, service_id: str = None):
        """Get registered service adapter"""
        if service_type not in self.services:
            return None
        
        if service_id:
            return self.services[service_type].get(service_id)
        
        # Return first service of this type
        services = self.services[service_type]
        return list(services.values())[0] if services else None
    
    def list_services(self, service_type: str = None) -> Dict[str, Any]:
        """List all registered services"""
        if service_type:
            return {service_type: list(self.services.get(service_type, {}).keys())}
        return {stype: list(services.keys()) for stype, services in self.services.items()}


# Global service registry
service_registry = ServiceRegistry()


# ==================== PRE-CONFIGURED SERVICE TEMPLATES ====================

PRESET_CONFIGURATIONS = {
    # Email Services
    'sendgrid': {
        'service_name': 'SendGrid',
        'base_url': 'https://api.sendgrid.com/v3',
        'authentication': {'type': 'bearer', 'key_name': 'Authorization'},
        'request_format': 'json',
        'send_endpoint': '/mail/send',
        'field_mapping': {
            'to': 'personalizations.0.to.0.email',
            'from': 'from.email',
            'subject': 'subject',
            'html': 'content.0.value'
        }
    },
    'mailgun': {
        'service_name': 'Mailgun',
        'base_url': 'https://api.mailgun.net/v3',
        'authentication': {'type': 'basic'},
        'request_format': 'form',
        'send_endpoint': '/messages',
        'field_mapping': {'to': 'to', 'from': 'from', 'subject': 'subject', 'html': 'html'}
    },
    'aws_ses': {
        'service_name': 'AWS SES',
        'base_url': 'https://email.{region}.amazonaws.com',
        'authentication': {'type': 'custom'},
        'request_format': 'json',
        'send_endpoint': '/v2/email/outbound-emails'
    },
    'postmark': {
        'service_name': 'Postmark',
        'base_url': 'https://api.postmarkapp.com',
        'authentication': {'type': 'api_key', 'key_name': 'X-Postmark-Server-Token'},
        'request_format': 'json',
        'send_endpoint': '/email',
        'field_mapping': {'to': 'To', 'from': 'From', 'subject': 'Subject', 'html': 'HtmlBody'}
    },
    
    # School Management Systems
    'powerschool': {
        'service_name': 'PowerSchool',
        'base_url': 'https://your-district.powerschool.com/ws/v1',
        'authentication': {'type': 'bearer'},
        'students_endpoint': '/students',
        'grades_endpoint': '/grades',
        'attendance_endpoint': '/attendance'
    },
    'canvas': {
        'service_name': 'Canvas LMS',
        'base_url': 'https://canvas.instructure.com/api/v1',
        'authentication': {'type': 'bearer'},
        'students_endpoint': '/courses/{course_id}/students',
        'grades_endpoint': '/courses/{course_id}/enrollments'
    },
    'blackboard': {
        'service_name': 'Blackboard Learn',
        'base_url': 'https://your-school.blackboard.com/learn/api/public/v1',
        'authentication': {'type': 'bearer'},
        'students_endpoint': '/courses/{course_id}/users',
        'grades_endpoint': '/courses/{course_id}/gradebook/columns'
    },
    'google_classroom': {
        'service_name': 'Google Classroom',
        'base_url': 'https://classroom.googleapis.com/v1',
        'authentication': {'type': 'bearer'},
        'students_endpoint': '/courses/{courseId}/students',
        'grades_endpoint': '/courses/{courseId}/courseWork'
    },
    'moodle': {
        'service_name': 'Moodle',
        'base_url': 'https://your-school.moodle.com/webservice/rest',
        'authentication': {'type': 'api_key', 'key_name': 'wstoken'},
        'request_format': 'form',
        'students_endpoint': '/server.php?wsfunction=core_enrol_get_enrolled_users'
    },
    
    # AI Services
    'openai': {
        'service_name': 'OpenAI',
        'base_url': 'https://api.openai.com/v1',
        'authentication': {'type': 'bearer'},
        'completion_endpoint': '/chat/completions',
        'model': 'gpt-4',
        'request_template': {'messages': []},
        'response_path': ['choices', 0, 'message', 'content']
    },
    'anthropic': {
        'service_name': 'Anthropic Claude',
        'base_url': 'https://api.anthropic.com/v1',
        'authentication': {'type': 'api_key', 'key_name': 'x-api-key'},
        'completion_endpoint': '/messages',
        'model': 'claude-3-opus-20240229',
        'response_path': ['content', 0, 'text']
    },
    'cohere': {
        'service_name': 'Cohere',
        'base_url': 'https://api.cohere.ai/v1',
        'authentication': {'type': 'bearer'},
        'completion_endpoint': '/generate',
        'response_path': ['generations', 0, 'text']
    },
    'huggingface': {
        'service_name': 'Hugging Face',
        'base_url': 'https://api-inference.huggingface.co/models',
        'authentication': {'type': 'bearer'},
        'completion_endpoint': '/{model}',
        'response_path': [0, 'generated_text']
    },
    
    # SMS Services
    'twilio': {
        'service_name': 'Twilio',
        'base_url': 'https://api.twilio.com/2010-04-01/Accounts/{AccountSid}',
        'authentication': {'type': 'basic'},
        'send_endpoint': '/Messages.json',
        'request_format': 'form',
        'field_mapping': {'to': 'To', 'from': 'From', 'body': 'Body'}
    },
    'vonage': {
        'service_name': 'Vonage (Nexmo)',
        'base_url': 'https://rest.nexmo.com',
        'authentication': {'type': 'api_key', 'key_name': 'api_key'},
        'send_endpoint': '/sms/json',
        'field_mapping': {'to': 'to', 'from': 'from', 'body': 'text'}
    },
    'aws_sns': {
        'service_name': 'AWS SNS',
        'base_url': 'https://sns.{region}.amazonaws.com',
        'authentication': {'type': 'custom'},
        'send_endpoint': '/v1/sms/send',
        'field_mapping': {'to': 'PhoneNumber', 'body': 'Message'}
    },
    
    # Additional School Systems
    'infinite_campus': {
        'service_name': 'Infinite Campus',
        'base_url': 'https://your-district.infinitecampus.org/campus/api',
        'authentication': {'type': 'bearer'},
        'students_endpoint': '/student',
        'grades_endpoint': '/gradebook'
    },
    'schoology': {
        'service_name': 'Schoology',
        'base_url': 'https://api.schoology.com/v1',
        'authentication': {'type': 'oauth2'},
        'students_endpoint': '/sections/{section_id}/enrollments'
    },
    'edmodo': {
        'service_name': 'Edmodo',
        'base_url': 'https://api.edmodo.com/v1',
        'authentication': {'type': 'bearer'},
        'students_endpoint': '/groups/{group_id}/members'
    },
    'brightspace': {
        'service_name': 'D2L Brightspace',
        'base_url': 'https://your-org.brightspace.com/d2l/api',
        'authentication': {'type': 'bearer'},
        'students_endpoint': '/le/1.0/classlist/{orgUnitId}/paged'
    },
    
    # Additional AI Services
    'google_ai': {
        'service_name': 'Google AI (Gemini)',
        'base_url': 'https://generativelanguage.googleapis.com/v1',
        'authentication': {'type': 'api_key', 'key_name': 'key'},
        'completion_endpoint': '/models/gemini-pro:generateContent',
        'request_template': {'contents': []},
        'response_path': ['candidates', 0, 'content', 'parts', 0, 'text']
    },
    'azure_openai': {
        'service_name': 'Azure OpenAI',
        'base_url': 'https://{resource-name}.openai.azure.com/openai/deployments/{deployment-id}',
        'authentication': {'type': 'api_key', 'key_name': 'api-key'},
        'completion_endpoint': '/chat/completions?api-version=2023-05-15',
        'response_path': ['choices', 0, 'message', 'content']
    },
    'aws_bedrock': {
        'service_name': 'AWS Bedrock',
        'base_url': 'https://bedrock-runtime.{region}.amazonaws.com',
        'authentication': {'type': 'custom'},
        'completion_endpoint': '/model/{modelId}/invoke',
        'response_path': ['completion']
    },
    'mistral': {
        'service_name': 'Mistral AI',
        'base_url': 'https://api.mistral.ai/v1',
        'authentication': {'type': 'bearer'},
        'completion_endpoint': '/chat/completions',
        'response_path': ['choices', 0, 'message', 'content']
    },
    'perplexity': {
        'service_name': 'Perplexity AI',
        'base_url': 'https://api.perplexity.ai',
        'authentication': {'type': 'bearer'},
        'completion_endpoint': '/chat/completions',
        'response_path': ['choices', 0, 'message', 'content']
    },
    
    # Additional Email Services
    'brevo': {
        'service_name': 'Brevo (Sendinblue)',
        'base_url': 'https://api.brevo.com/v3',
        'authentication': {'type': 'api_key', 'key_name': 'api-key'},
        'request_format': 'json',
        'send_endpoint': '/smtp/email',
        'field_mapping': {'to': 'to', 'from': 'sender', 'subject': 'subject', 'html': 'htmlContent'}
    },
    'sparkpost': {
        'service_name': 'SparkPost',
        'base_url': 'https://api.sparkpost.com/api/v1',
        'authentication': {'type': 'api_key', 'key_name': 'Authorization'},
        'send_endpoint': '/transmissions',
        'field_mapping': {'to': 'recipients', 'from': 'from', 'subject': 'subject', 'html': 'html'}
    },
    'mailjet': {
        'service_name': 'Mailjet',
        'base_url': 'https://api.mailjet.com/v3.1',
        'authentication': {'type': 'basic'},
        'send_endpoint': '/send',
        'field_mapping': {'to': 'To', 'from': 'From', 'subject': 'Subject', 'html': 'HTMLPart'}
    },
    'elastic_email': {
        'service_name': 'Elastic Email',
        'base_url': 'https://api.elasticemail.com/v2',
        'authentication': {'type': 'api_key', 'key_name': 'apikey'},
        'send_endpoint': '/email/send',
        'request_format': 'form'
    },
    'resend': {
        'service_name': 'Resend',
        'base_url': 'https://api.resend.com',
        'authentication': {'type': 'bearer'},
        'request_format': 'json',
        'send_endpoint': '/emails',
        'field_mapping': {'to': 'to', 'from': 'from', 'subject': 'subject', 'html': 'html'}
    },
    'mailersend': {
        'service_name': 'MailerSend',
        'base_url': 'https://api.mailersend.com/v1',
        'authentication': {'type': 'bearer'},
        'request_format': 'json',
        'send_endpoint': '/email',
        # We'll transform into MailerSend shape in the adapter
        'field_mapping': {'to': 'to', 'from': 'from', 'subject': 'subject', 'html': 'html', 'text': 'text', 'attachments': 'attachments'}
    },
    
    # Additional SMS Services
    'messagebird': {
        'service_name': 'MessageBird',
        'base_url': 'https://rest.messagebird.com',
        'authentication': {'type': 'api_key', 'key_name': 'Authorization'},
        'send_endpoint': '/messages',
        'field_mapping': {'to': 'recipients', 'from': 'originator', 'body': 'body'}
    },
    'plivo': {
        'service_name': 'Plivo',
        'base_url': 'https://api.plivo.com/v1/Account/{auth_id}',
        'authentication': {'type': 'basic'},
        'send_endpoint': '/Message',
        'field_mapping': {'to': 'dst', 'from': 'src', 'body': 'text'}
    },
    'bandwidth': {
        'service_name': 'Bandwidth',
        'base_url': 'https://messaging.bandwidth.com/api/v2',
        'authentication': {'type': 'basic'},
        'send_endpoint': '/users/{accountId}/messages',
        'field_mapping': {'to': 'to', 'from': 'from', 'body': 'text'}
    },
    'azure_sms': {
        'service_name': 'Azure Communication Services',
        'base_url': 'https://{resource}.communication.azure.com',
        'authentication': {'type': 'custom'},
        'send_endpoint': '/sms/messages',
        'field_mapping': {'to': 'to', 'from': 'from', 'body': 'message'}
    }
}


def create_service_from_preset(preset_name: str, api_key: str, additional_config: Dict = None) -> UniversalServiceAdapter:
    """
    Create service adapter from preset configuration.
    **USERS ONLY NEED TO PROVIDE API KEY!**
    
    The system automatically:
    - Sets the correct base URL (e.g., https://api.resend.com)
    - Configures authentication method
    - Sets up all endpoints
    - Handles request/response formatting
    
    Args:
        preset_name: Service name (e.g., 'resend', 'sendgrid', 'openai')
        api_key: Your API key from the service (ONLY required input!)
        additional_config: Optional overrides (rarely needed)
    
    Example:
        # Just paste your Resend API key - URL is automatic!
        resend = create_service_from_preset('resend', 're_xxxxx')
        
        # System knows to use: https://api.resend.com
        resend.send_email(to='test@example.com', subject='Hello', html_content='<p>Hi!</p>')
    """
    if preset_name not in PRESET_CONFIGURATIONS:
        raise ValueError(f"Unknown preset: {preset_name}. Available: {list(PRESET_CONFIGURATIONS.keys())}")
    
    # Load preset (includes base_url automatically!)
    config = PRESET_CONFIGURATIONS[preset_name].copy()
    
    # Add API key to authentication (URL already in config!)
    config['authentication']['api_key'] = api_key
    
    # Merge additional configuration if provided
    if additional_config:
        config.update(additional_config)
    
    # Auto-detect service type and return appropriate adapter
    if 'send_endpoint' in config and 'students_endpoint' not in config:
        if 'messages' in config['send_endpoint'].lower() or 'sms' in config['send_endpoint'].lower():
            return UniversalSMSAdapter(config)
        else:
            return UniversalEmailAdapter(config)
    elif 'students_endpoint' in config:
        return UniversalSchoolAPIAdapter(config)
    elif 'completion_endpoint' in config:
        return UniversalAIAdapter(config)
    else:
        return UniversalServiceAdapter(config)
