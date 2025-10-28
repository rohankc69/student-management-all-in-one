"""
External School Management System API Integration
Supports: PowerSchool, Infinite Campus, Google Classroom, Canvas, Blackboard, etc.
"""

import requests
import json
from typing import Dict, List, Any, Optional
from datetime import datetime
import pandas as pd


class SchoolAPIIntegration:
    """
    Base class for integrating with external school management systems.
    Fetches student data and converts it to prediction-ready format.
    """
    
    def __init__(self, api_type: str, api_url: str, api_key: str, api_secret: str = None):
        self.api_type = api_type.lower()
        self.api_url = api_url.rstrip('/')
        self.api_key = api_key
        self.api_secret = api_secret
        self.headers = self._build_headers()
        
    def _build_headers(self) -> Dict[str, str]:
        """Build authentication headers based on API type."""
        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
        
        if self.api_type in ['powerschool', 'infinite_campus', 'canvas']:
            headers['Authorization'] = f'Bearer {self.api_key}'
        elif self.api_type == 'google_classroom':
            headers['Authorization'] = f'Bearer {self.api_key}'
        elif self.api_type == 'custom':
            headers['X-API-Key'] = self.api_key
            if self.api_secret:
                headers['X-API-Secret'] = self.api_secret
        
        return headers
    
    def fetch_student_data(self, student_id: str = None, class_id: str = None) -> List[Dict[str, Any]]:
        """
        Fetch student data from external API.
        Returns list of students with their academic data.
        """
        try:
            if self.api_type == 'powerschool':
                return self._fetch_from_powerschool(student_id, class_id)
            elif self.api_type == 'infinite_campus':
                return self._fetch_from_infinite_campus(student_id, class_id)
            elif self.api_type == 'google_classroom':
                return self._fetch_from_google_classroom(student_id, class_id)
            elif self.api_type == 'canvas':
                return self._fetch_from_canvas(student_id, class_id)
            elif self.api_type == 'custom':
                return self._fetch_from_custom_api(student_id, class_id)
            else:
                raise ValueError(f"Unsupported API type: {self.api_type}")
        except Exception as e:
            print(f"Error fetching data from {self.api_type}: {e}")
            return []
    
    def _fetch_from_powerschool(self, student_id: str, class_id: str) -> List[Dict]:
        """Fetch from PowerSchool API."""
        endpoint = f"{self.api_url}/ws/v1/student/{student_id}" if student_id else f"{self.api_url}/ws/v1/students"
        response = requests.get(endpoint, headers=self.headers)
        
        if response.status_code == 200:
            data = response.json()
            return self._transform_powerschool_data(data)
        return []
    
    def _fetch_from_infinite_campus(self, student_id: str, class_id: str) -> List[Dict]:
        """Fetch from Infinite Campus API."""
        endpoint = f"{self.api_url}/api/students/{student_id}" if student_id else f"{self.api_url}/api/students"
        response = requests.get(endpoint, headers=self.headers)
        
        if response.status_code == 200:
            data = response.json()
            return self._transform_infinite_campus_data(data)
        return []
    
    def _fetch_from_google_classroom(self, student_id: str, class_id: str) -> List[Dict]:
        """Fetch from Google Classroom API."""
        endpoint = f"{self.api_url}/v1/courses/{class_id}/students" if class_id else f"{self.api_url}/v1/students"
        response = requests.get(endpoint, headers=self.headers)
        
        if response.status_code == 200:
            data = response.json()
            return self._transform_google_classroom_data(data)
        return []
    
    def _fetch_from_canvas(self, student_id: str, class_id: str) -> List[Dict]:
        """Fetch from Canvas LMS API."""
        endpoint = f"{self.api_url}/api/v1/courses/{class_id}/students" if class_id else f"{self.api_url}/api/v1/students"
        response = requests.get(endpoint, headers=self.headers)
        
        if response.status_code == 200:
            data = response.json()
            return self._transform_canvas_data(data)
        return []
    
    def _fetch_from_custom_api(self, student_id: str, class_id: str) -> List[Dict]:
        """Fetch from custom API endpoint."""
        params = {}
        if student_id:
            params['student_id'] = student_id
        if class_id:
            params['class_id'] = class_id
        
        response = requests.get(f"{self.api_url}/students", headers=self.headers, params=params)
        
        if response.status_code == 200:
            data = response.json()
            return self._transform_custom_data(data)
        return []
    
    def _transform_powerschool_data(self, data: Dict) -> List[Dict]:
        """Transform PowerSchool data to our format."""
        students = data.get('students', [data]) if 'students' in data else [data]
        transformed = []
        
        for student in students:
            transformed.append({
                'student_id': student.get('id'),
                'student_name': f"{student.get('first_name', '')} {student.get('last_name', '')}",
                'attendance_rate': student.get('attendance_rate', 85.0),
                'study_hours_per_week': student.get('study_hours', 10.0),
                'previous_grade': student.get('previous_gpa', 75.0) * 25,  # Convert GPA to percentage
                'assignment_completion': student.get('assignment_completion_rate', 85.0),
                'participation_score': student.get('participation', 80.0),
                'quiz_average': student.get('quiz_average', 75.0),
                'homework_average': student.get('homework_average', 80.0),
                'class_attendance': student.get('class_attendance', 90.0),
                'extra_credit_completed': student.get('extra_credit', 2),
                'tutoring_hours': student.get('tutoring_hours', 1.0)
            })
        
        return transformed
    
    def _transform_infinite_campus_data(self, data: Dict) -> List[Dict]:
        """Transform Infinite Campus data to our format."""
        students = data if isinstance(data, list) else [data]
        transformed = []
        
        for student in students:
            transformed.append({
                'student_id': student.get('personID'),
                'student_name': student.get('name'),
                'attendance_rate': student.get('attendancePercent', 85.0),
                'study_hours_per_week': 10.0,  # Default if not available
                'previous_grade': student.get('currentGPA', 3.0) * 25,
                'assignment_completion': student.get('assignmentCompletionRate', 85.0),
                'participation_score': student.get('participationGrade', 80.0),
                'quiz_average': student.get('assessmentAverage', 75.0),
                'homework_average': student.get('homeworkAverage', 80.0),
                'class_attendance': student.get('attendancePercent', 90.0),
                'extra_credit_completed': student.get('extraCreditPoints', 0),
                'tutoring_hours': 1.0
            })
        
        return transformed
    
    def _transform_google_classroom_data(self, data: Dict) -> List[Dict]:
        """Transform Google Classroom data to our format."""
        students = data.get('students', [])
        transformed = []
        
        for student in students:
            transformed.append({
                'student_id': student.get('userId'),
                'student_name': student.get('profile', {}).get('name', {}).get('fullName'),
                'attendance_rate': 90.0,  # Google Classroom doesn't track attendance
                'study_hours_per_week': 10.0,
                'previous_grade': 75.0,
                'assignment_completion': self._calculate_completion_rate(student),
                'participation_score': 80.0,
                'quiz_average': 75.0,
                'homework_average': 80.0,
                'class_attendance': 90.0,
                'extra_credit_completed': 0,
                'tutoring_hours': 1.0
            })
        
        return transformed
    
    def _transform_canvas_data(self, data: List) -> List[Dict]:
        """Transform Canvas LMS data to our format."""
        transformed = []
        
        for student in data:
            transformed.append({
                'student_id': student.get('id'),
                'student_name': student.get('name'),
                'attendance_rate': student.get('attendance', {}).get('percentage', 85.0),
                'study_hours_per_week': 10.0,
                'previous_grade': student.get('current_grade', 75.0),
                'assignment_completion': student.get('completion_rate', 85.0),
                'participation_score': student.get('participation_score', 80.0),
                'quiz_average': student.get('quiz_average', 75.0),
                'homework_average': student.get('homework_average', 80.0),
                'class_attendance': student.get('attendance', {}).get('percentage', 90.0),
                'extra_credit_completed': student.get('extra_credit_points', 0),
                'tutoring_hours': 1.0
            })
        
        return transformed
    
    def _transform_custom_data(self, data: Any) -> List[Dict]:
        """Transform custom API data to our format."""
        students = data.get('data', data) if isinstance(data, dict) else data
        if not isinstance(students, list):
            students = [students]
        
        transformed = []
        for student in students:
            # Try to map common field names
            transformed.append({
                'student_id': student.get('id') or student.get('student_id') or student.get('studentId'),
                'student_name': student.get('name') or student.get('student_name') or student.get('fullName'),
                'attendance_rate': float(student.get('attendance_rate', student.get('attendance', 85.0))),
                'study_hours_per_week': float(student.get('study_hours', student.get('study_hours_per_week', 10.0))),
                'previous_grade': float(student.get('previous_grade', student.get('previousGrade', 75.0))),
                'assignment_completion': float(student.get('assignment_completion', student.get('assignmentCompletion', 85.0))),
                'participation_score': float(student.get('participation_score', student.get('participation', 80.0))),
                'quiz_average': float(student.get('quiz_average', student.get('quizAverage', 75.0))),
                'homework_average': float(student.get('homework_average', student.get('homeworkAverage', 80.0))),
                'class_attendance': float(student.get('class_attendance', student.get('classAttendance', 90.0))),
                'extra_credit_completed': int(student.get('extra_credit_completed', student.get('extraCredit', 0))),
                'tutoring_hours': float(student.get('tutoring_hours', student.get('tutoringHours', 1.0)))
            })
        
        return transformed
    
    def _calculate_completion_rate(self, student: Dict) -> float:
        """Calculate assignment completion rate from student data."""
        submissions = student.get('submissions', [])
        if not submissions:
            return 85.0
        
        completed = sum(1 for s in submissions if s.get('state') == 'TURNED_IN')
        return (completed / len(submissions)) * 100 if submissions else 85.0
    
    def test_connection(self) -> Dict[str, Any]:
        """Test API connection and return status."""
        try:
            # Try to fetch a small amount of data
            response = requests.get(
                f"{self.api_url}/health" if self.api_type == 'custom' else self.api_url,
                headers=self.headers,
                timeout=5
            )
            
            return {
                'success': response.status_code in [200, 201],
                'status_code': response.status_code,
                'message': 'Connection successful' if response.status_code == 200 else 'Connection failed',
                'api_type': self.api_type
            }
        except Exception as e:
            return {
                'success': False,
                'status_code': 0,
                'message': str(e),
                'api_type': self.api_type
            }


def predict_for_students(students_data: List[Dict], predictor) -> List[Dict]:
    """
    Make predictions for multiple students from API data.
    
    Args:
        students_data: List of student dictionaries from API
        predictor: XGBoostGradePredictor instance
        
    Returns:
        List of predictions with student info
    """
    predictions = []
    
    for student in students_data:
        try:
            # Extract prediction features
            features = {
                'attendance_rate': student.get('attendance_rate', 85.0),
                'study_hours_per_week': student.get('study_hours_per_week', 10.0),
                'previous_grade': student.get('previous_grade', 75.0),
                'assignment_completion': student.get('assignment_completion', 85.0),
                'participation_score': student.get('participation_score', 80.0),
                'quiz_average': student.get('quiz_average', 75.0),
                'homework_average': student.get('homework_average', 80.0),
                'class_attendance': student.get('class_attendance', 90.0),
                'extra_credit_completed': student.get('extra_credit_completed', 0),
                'tutoring_hours': student.get('tutoring_hours', 1.0)
            }
            
            # Make prediction
            result = predictor.predict_single(features)
            
            # Add student info to result
            result['student_id'] = student.get('student_id')
            result['student_name'] = student.get('student_name')
            result['timestamp'] = datetime.now().isoformat()
            
            predictions.append(result)
            
        except Exception as e:
            print(f"Error predicting for student {student.get('student_id')}: {e}")
            continue
    
    return predictions


# Example usage and testing
if __name__ == '__main__':
    print("=" * 70)
    print(" School Management System API Integration - Test")
    print("=" * 70)
    
    # Example: Custom API integration
    print("\n1. Testing Custom API Integration:")
    api = SchoolAPIIntegration(
        api_type='custom',
        api_url='https://your-school-api.com',
        api_key='your-api-key-here'
    )
    
    # Test connection
    result = api.test_connection()
    print(f"   Connection: {'✓ Success' if result['success'] else '✗ Failed'}")
    print(f"   Message: {result['message']}")
    
    # Example student data (simulating API response)
    print("\n2. Example Data Transformation:")
    mock_data = {
        'data': [
            {
                'id': 'STU001',
                'name': 'John Doe',
                'attendance': 92.5,
                'study_hours': 15,
                'previousGrade': 88,
                'assignmentCompletion': 95,
                'participation': 85,
                'quizAverage': 87,
                'homeworkAverage': 90,
                'classAttendance': 94,
                'extraCredit': 5,
                'tutoringHours': 3
            }
        ]
    }
    
    transformed = api._transform_custom_data(mock_data)
    print(f"   Transformed {len(transformed)} student(s)")
    if transformed:
        print(f"   Sample: {transformed[0]['student_name']}")
        print(f"   Features: attendance={transformed[0]['attendance_rate']:.1f}%, "
              f"previous_grade={transformed[0]['previous_grade']:.1f}")
    
    print("\n" + "=" * 70)
    print(" Integration Ready! Add to Flask API to enable automated predictions")
    print("=" * 70)
