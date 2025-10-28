"""
API Adapters for External School Management Systems
===================================================

Adapters for different school management systems:
- Google Classroom
- Canvas LMS
- Moodle
- PowerSchool
- And more...

Each adapter implements a standard interface for data fetching.
"""

from typing import Dict, List, Any, Optional
from abc import ABC, abstractmethod
import requests
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class BaseAPIAdapter(ABC):
    """Base class for all API adapters"""
    
    def __init__(self, connection):
        """
        Initialize adapter with connection details.
        
        Args:
            connection: ExternalSystemConnection instance
        """
        self.connection = connection
        self.base_url = connection.base_url
        self.api_key = connection.decrypt_api_key()
        self.config = connection.additional_config or {}
    
    @abstractmethod
    def test_connection(self) -> bool:
        """Test if API connection is working"""
        pass
    
    @abstractmethod
    def fetch_student_grades(self, student_id: str) -> Dict[str, Any]:
        """Fetch student grades/scores"""
        pass
    
    @abstractmethod
    def fetch_student_attendance(self, student_id: str) -> Dict[str, Any]:
        """Fetch attendance records"""
        pass
    
    @abstractmethod
    def fetch_student_assignments(self, student_id: str) -> Dict[str, Any]:
        """Fetch assignment submissions"""
        pass
    
    def fetch_student_data(self, student_id: str) -> Dict[str, Any]:
        """
        Fetch all data for a student.
        
        Returns:
            {
                'success': bool,
                'data': {
                    'grades': [...],
                    'attendance': [...],
                    'assignments': [...]
                },
                'error': str (if failed)
            }
        """
        result = {
            'success': True,
            'data': {},
            'error': ''
        }
        
        try:
            if self.connection.fetch_grades:
                result['data']['grades'] = self.fetch_student_grades(student_id)
            
            if self.connection.fetch_attendance:
                result['data']['attendance'] = self.fetch_student_attendance(student_id)
            
            if self.connection.fetch_assignments:
                result['data']['assignments'] = self.fetch_student_assignments(student_id)
            
        except Exception as e:
            result['success'] = False
            result['error'] = str(e)
            logger.error(f"Error fetching data for student {student_id}: {e}")
        
        return result
    
    def _make_request(self, method: str, endpoint: str, **kwargs) -> requests.Response:
        """
        Make HTTP request with rate limiting and error handling.
        
        Args:
            method: HTTP method (get, post, etc.)
            endpoint: API endpoint
            **kwargs: Additional request parameters
        
        Returns:
            Response object
        """
        # Check rate limit
        if not self.connection.check_rate_limit():
            raise Exception("Rate limit exceeded. Please try again later.")
        
        # Build full URL
        url = f"{self.base_url.rstrip('/')}/{endpoint.lstrip('/')}"
        
        # Make request
        response = requests.request(method, url, timeout=30, **kwargs)
        
        # Increment request count
        self.connection.increment_request_count()
        
        # Check response
        response.raise_for_status()
        
        return response


# ============================================================================
# GOOGLE CLASSROOM ADAPTER
# ============================================================================

class GoogleClassroomAdapter(BaseAPIAdapter):
    """Adapter for Google Classroom API"""
    
    def test_connection(self) -> bool:
        """Test Google Classroom API connection"""
        try:
            headers = {'Authorization': f'Bearer {self.api_key}'}
            response = self._make_request('GET', '/v1/courses', headers=headers)
            return response.status_code == 200
        except:
            return False
    
    def fetch_student_grades(self, student_id: str) -> Dict[str, Any]:
        """
        Fetch grades from Google Classroom.
        
        Returns:
            {
                'courses': [
                    {
                        'course_name': 'Mathematics',
                        'scores': [85, 90, 88],
                        'dates': ['2024-10-01', '2024-10-08', '2024-10-15']
                    }
                ]
            }
        """
        headers = {'Authorization': f'Bearer {self.api_key}'}
        
        # Get student's courses
        courses_response = self._make_request(
            'GET',
            f'/v1/courses?studentId={student_id}',
            headers=headers
        )
        courses = courses_response.json().get('courses', [])
        
        grades_data = {'courses': []}
        
        for course in courses:
            course_id = course['id']
            
            # Get coursework (assignments/tests)
            coursework_response = self._make_request(
                'GET',
                f'/v1/courses/{course_id}/courseWork',
                headers=headers
            )
            
            # Get student submissions
            submissions_response = self._make_request(
                'GET',
                f'/v1/courses/{course_id}/courseWork/-/studentSubmissions?userId={student_id}',
                headers=headers
            )
            
            submissions = submissions_response.json().get('studentSubmissions', [])
            
            # Extract scores
            scores = []
            dates = []
            for sub in submissions:
                if 'assignedGrade' in sub:
                    scores.append(float(sub['assignedGrade']))
                    dates.append(sub.get('updateTime', '').split('T')[0])
            
            grades_data['courses'].append({
                'course_name': course.get('name', 'Unknown'),
                'course_id': course_id,
                'scores': scores,
                'dates': dates
            })
        
        return grades_data
    
    def fetch_student_attendance(self, student_id: str) -> Dict[str, Any]:
        """Google Classroom doesn't have attendance API"""
        return {'message': 'Attendance not available in Google Classroom'}
    
    def fetch_student_assignments(self, student_id: str) -> Dict[str, Any]:
        """Fetch assignment completion data"""
        headers = {'Authorization': f'Bearer {self.api_key}'}
        
        courses_response = self._make_request(
            'GET',
            f'/v1/courses?studentId={student_id}',
            headers=headers
        )
        courses = courses_response.json().get('courses', [])
        
        assignments_data = {'courses': []}
        
        for course in courses:
            course_id = course['id']
            
            submissions_response = self._make_request(
                'GET',
                f'/v1/courses/{course_id}/courseWork/-/studentSubmissions?userId={student_id}',
                headers=headers
            )
            
            submissions = submissions_response.json().get('studentSubmissions', [])
            
            total = len(submissions)
            completed = sum(1 for s in submissions if s.get('state') == 'TURNED_IN')
            on_time = sum(1 for s in submissions if s.get('late') == False)
            
            assignments_data['courses'].append({
                'course_name': course.get('name'),
                'total_assignments': total,
                'completed': completed,
                'on_time': on_time,
                'completion_rate': (completed / total * 100) if total > 0 else 0,
                'on_time_rate': (on_time / total * 100) if total > 0 else 0
            })
        
        return assignments_data


# ============================================================================
# CANVAS LMS ADAPTER
# ============================================================================

class CanvasAdapter(BaseAPIAdapter):
    """Adapter for Canvas LMS API"""
    
    def test_connection(self) -> bool:
        """Test Canvas API connection"""
        try:
            headers = {'Authorization': f'Bearer {self.api_key}'}
            response = self._make_request('GET', '/api/v1/users/self', headers=headers)
            return response.status_code == 200
        except:
            return False
    
    def fetch_student_grades(self, student_id: str) -> Dict[str, Any]:
        """Fetch grades from Canvas"""
        headers = {'Authorization': f'Bearer {self.api_key}'}
        
        # Get enrollments
        enrollments_response = self._make_request(
            'GET',
            f'/api/v1/users/{student_id}/enrollments',
            headers=headers
        )
        enrollments = enrollments_response.json()
        
        grades_data = {'courses': []}
        
        for enrollment in enrollments:
            course_id = enrollment['course_id']
            
            # Get assignments with grades
            assignments_response = self._make_request(
                'GET',
                f'/api/v1/courses/{course_id}/assignments',
                headers=headers,
                params={'include': ['submission']}
            )
            
            assignments = assignments_response.json()
            
            scores = []
            dates = []
            for assignment in assignments:
                submission = assignment.get('submission', {})
                if 'score' in submission and submission['score'] is not None:
                    scores.append(float(submission['score']))
                    dates.append(submission.get('submitted_at', '').split('T')[0])
            
            grades_data['courses'].append({
                'course_name': enrollment.get('course', {}).get('name', 'Unknown'),
                'course_id': course_id,
                'current_grade': enrollment.get('grades', {}).get('current_score'),
                'scores': scores,
                'dates': dates
            })
        
        return grades_data
    
    def fetch_student_attendance(self, student_id: str) -> Dict[str, Any]:
        """Fetch attendance from Canvas"""
        headers = {'Authorization': f'Bearer {self.api_key}'}
        
        enrollments_response = self._make_request(
            'GET',
            f'/api/v1/users/{student_id}/enrollments',
            headers=headers
        )
        enrollments = enrollments_response.json()
        
        attendance_data = {'courses': []}
        
        for enrollment in enrollments:
            course_id = enrollment['course_id']
            
            # Canvas attendance is tracked via Roll Call Attendance tool
            try:
                attendance_response = self._make_request(
                    'GET',
                    f'/api/v1/courses/{course_id}/attendance/{student_id}',
                    headers=headers
                )
                
                attendance = attendance_response.json()
                
                attendance_data['courses'].append({
                    'course_name': enrollment.get('course', {}).get('name'),
                    'attendance_rate': attendance.get('attendance_rate', 100),
                    'absences': attendance.get('absences', 0)
                })
            except:
                # Attendance not configured for this course
                pass
        
        return attendance_data
    
    def fetch_student_assignments(self, student_id: str) -> Dict[str, Any]:
        """Fetch assignment data from Canvas"""
        headers = {'Authorization': f'Bearer {self.api_key}'}
        
        enrollments_response = self._make_request(
            'GET',
            f'/api/v1/users/{student_id}/enrollments',
            headers=headers
        )
        enrollments = enrollments_response.json()
        
        assignments_data = {'courses': []}
        
        for enrollment in enrollments:
            course_id = enrollment['course_id']
            
            assignments_response = self._make_request(
                'GET',
                f'/api/v1/courses/{course_id}/assignments',
                headers=headers,
                params={'include': ['submission']}
            )
            
            assignments = assignments_response.json()
            
            total = len(assignments)
            submitted = sum(1 for a in assignments if a.get('submission', {}).get('workflow_state') == 'submitted')
            late = sum(1 for a in assignments if a.get('submission', {}).get('late', False))
            
            assignments_data['courses'].append({
                'course_name': enrollment.get('course', {}).get('name'),
                'total_assignments': total,
                'submitted': submitted,
                'late': late,
                'on_time': submitted - late,
                'completion_rate': (submitted / total * 100) if total > 0 else 0
            })
        
        return assignments_data


# ============================================================================
# MOODLE ADAPTER
# ============================================================================

class MoodleAdapter(BaseAPIAdapter):
    """Adapter for Moodle API"""
    
    def test_connection(self) -> bool:
        """Test Moodle API connection"""
        try:
            response = self._make_request(
                'GET',
                '/webservice/rest/server.php',
                params={
                    'wstoken': self.api_key,
                    'wsfunction': 'core_webservice_get_site_info',
                    'moodlewsrestformat': 'json'
                }
            )
            return 'sitename' in response.json()
        except:
            return False
    
    def fetch_student_grades(self, student_id: str) -> Dict[str, Any]:
        """Fetch grades from Moodle"""
        response = self._make_request(
            'GET',
            '/webservice/rest/server.php',
            params={
                'wstoken': self.api_key,
                'wsfunction': 'gradereport_user_get_grade_items',
                'userid': student_id,
                'moodlewsrestformat': 'json'
            }
        )
        
        data = response.json()
        grades_data = {'courses': []}
        
        if 'usergrades' in data:
            for course in data['usergrades']:
                scores = []
                dates = []
                
                for item in course.get('gradeitems', []):
                    if 'graderaw' in item:
                        scores.append(float(item['graderaw']))
                        dates.append(item.get('gradedategraded', ''))
                
                grades_data['courses'].append({
                    'course_name': course.get('coursename', 'Unknown'),
                    'course_id': course.get('courseid'),
                    'scores': scores,
                    'dates': dates
                })
        
        return grades_data
    
    def fetch_student_attendance(self, student_id: str) -> Dict[str, Any]:
        """Fetch attendance from Moodle"""
        # Moodle attendance module
        response = self._make_request(
            'GET',
            '/webservice/rest/server.php',
            params={
                'wstoken': self.api_key,
                'wsfunction': 'mod_attendance_get_sessions',
                'userid': student_id,
                'moodlewsrestformat': 'json'
            }
        )
        
        # Process attendance data
        return response.json()
    
    def fetch_student_assignments(self, student_id: str) -> Dict[str, Any]:
        """Fetch assignments from Moodle"""
        response = self._make_request(
            'GET',
            '/webservice/rest/server.php',
            params={
                'wstoken': self.api_key,
                'wsfunction': 'mod_assign_get_assignments',
                'userid': student_id,
                'moodlewsrestformat': 'json'
            }
        )
        
        return response.json()


# ============================================================================
# POWERSCHOOL ADAPTER
# ============================================================================

class PowerSchoolAdapter(BaseAPIAdapter):
    """Adapter for PowerSchool API"""
    
    def test_connection(self) -> bool:
        """Test PowerSchool API connection"""
        try:
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Accept': 'application/json'
            }
            response = self._make_request('GET', '/ws/v1/district', headers=headers)
            return response.status_code == 200
        except:
            return False
    
    def fetch_student_grades(self, student_id: str) -> Dict[str, Any]:
        """Fetch grades from PowerSchool"""
        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Accept': 'application/json'
        }
        
        response = self._make_request(
            'GET',
            f'/ws/v1/student/{student_id}/finalgrade',
            headers=headers
        )
        
        return response.json()
    
    def fetch_student_attendance(self, student_id: str) -> Dict[str, Any]:
        """Fetch attendance from PowerSchool"""
        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Accept': 'application/json'
        }
        
        response = self._make_request(
            'GET',
            f'/ws/v1/student/{student_id}/attendance',
            headers=headers
        )
        
        return response.json()
    
    def fetch_student_assignments(self, student_id: str) -> Dict[str, Any]:
        """Fetch assignments from PowerSchool"""
        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Accept': 'application/json'
        }
        
        response = self._make_request(
            'GET',
            f'/ws/v1/student/{student_id}/assignment',
            headers=headers
        )
        
        return response.json()


# ============================================================================
# ADAPTER FACTORY
# ============================================================================

def get_adapter(system_type: str, connection) -> BaseAPIAdapter:
    """
    Get appropriate API adapter for system type.
    
    Args:
        system_type: Type of school management system
        connection: ExternalSystemConnection instance
    
    Returns:
        Appropriate adapter instance
    """
    adapters = {
        'google_classroom': GoogleClassroomAdapter,
        'canvas': CanvasAdapter,
        'moodle': MoodleAdapter,
        'powerschool': PowerSchoolAdapter,
    }
    
    adapter_class = adapters.get(system_type)
    if not adapter_class:
        raise ValueError(f"No adapter found for system type: {system_type}")
    
    return adapter_class(connection)
