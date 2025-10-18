#!/usr/bin/env python3
"""
Comprehensive test suite for QuanLyHocSinh_be app.py
Tests all API endpoints with various scenarios
"""

import unittest
import json
import base64
import cv2
import numpy as np
import os
import tempfile
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
import requests

# Import the Flask app
from app import app, decode_image_from_request


class TestQuanLyHocSinhAPI(unittest.TestCase):
    """Test class for QuanLyHocSinh API endpoints"""
    
    @classmethod
    def setUpClass(cls):
        """Set up test environment"""
        cls.app = app
        cls.app.config['TESTING'] = True
        cls.client = cls.app.test_client()
        
        # Test data
        cls.test_student_id = "S12345"
        cls.test_student_name = "Nguyễn Văn Test"
        cls.test_class_name = "10A1"
        
        # Create test images
        cls.create_test_images()
        
    @classmethod
    def create_test_images(cls):
        """Create test images for various test cases"""
        
        # 1. Create a simple face image (for face detection tests)
        cls.face_image = cls.create_face_image()
        cls.face_image_base64 = cls.image_to_base64(cls.face_image)
        
        # 2. Create a student card image (for OCR tests)
        cls.student_card_image = cls.create_student_card_image()
        cls.student_card_base64 = cls.image_to_base64(cls.student_card_image)
        
        # 3. Create a non-face image (for negative tests)
        cls.non_face_image = cls.create_non_face_image()
        cls.non_face_base64 = cls.image_to_base64(cls.non_face_image)
        
        # 4. Create a corrupted image (for error tests)
        cls.corrupted_image_base64 = "invalid_base64_string"
    
    @classmethod
    def create_face_image(cls):
        """Create a simple face-like image for testing"""
        # Create a 200x200 image with a simple face
        img = Image.new('RGB', (200, 200), color='white')
        draw = ImageDraw.Draw(img)
        
        # Draw a simple face
        # Face outline
        draw.ellipse([50, 50, 150, 150], outline='black', width=2)
        
        # Eyes
        draw.ellipse([70, 80, 85, 95], fill='black')
        draw.ellipse([115, 80, 130, 95], fill='black')
        
        # Nose
        draw.polygon([(100, 100), (95, 110), (105, 110)], fill='black')
        
        # Mouth
        draw.arc([80, 120, 120, 140], 0, 180, fill='black', width=2)
        
        # Convert PIL to OpenCV format
        img_cv = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
        return img_cv
    
    @classmethod
    def create_student_card_image(cls):
        """Create a mock student card image for OCR testing"""
        img = Image.new('RGB', (400, 250), color='white')
        draw = ImageDraw.Draw(img)
        
        # Try to use a font, fallback to default if not available
        try:
            font_large = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
            font_medium = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
            font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
        except:
            font_large = ImageFont.load_default()
            font_medium = ImageFont.load_default()
            font_small = ImageFont.load_default()
        
        # Draw student card content
        draw.text((20, 20), "THẺ HỌC SINH", fill='black', font=font_large)
        draw.text((20, 60), f"Họ và tên: {cls.test_student_name}", fill='black', font=font_medium)
        draw.text((20, 90), f"Mã số: {cls.test_student_id}", fill='black', font=font_medium)
        draw.text((20, 120), f"Lớp: {cls.test_class_name}", fill='black', font=font_medium)
        draw.text((20, 150), "Ngày sinh: 01/01/2005", fill='black', font=font_medium)
        draw.text((20, 180), "Niên khóa: 2023-2026", fill='black', font=font_medium)
        
        # Add a simple face area
        draw.rectangle([280, 50, 370, 180], outline='black', width=2)
        draw.text((300, 190), "Ảnh", fill='black', font=font_small)
        
        # Convert PIL to OpenCV format
        img_cv = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
        return img_cv
    
    @classmethod
    def create_non_face_image(cls):
        """Create a non-face image for negative testing"""
        img = Image.new('RGB', (200, 200), color='blue')
        draw = ImageDraw.Draw(img)
        
        # Draw some random shapes
        draw.rectangle([50, 50, 150, 150], fill='red')
        draw.ellipse([75, 75, 125, 125], fill='yellow')
        
        # Convert PIL to OpenCV format
        img_cv = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
        return img_cv
    
    @classmethod
    def image_to_base64(cls, image):
        """Convert OpenCV image to base64 string"""
        _, buffer = cv2.imencode('.jpg', image)
        return base64.b64encode(buffer).decode('utf-8')
    
    def setUp(self):
        """Set up before each test"""
        # Clear any existing test data
        pass
    
    def tearDown(self):
        """Clean up after each test"""
        # Clean up test data if needed
        pass

    # ==================== FACE EMBEDDING TESTS ====================
    
    def test_embed_face_success(self):
        """Test successful face embedding"""
        response = self.client.post('/embed_face', 
                                  json={
                                      'image_base64': self.face_image_base64,
                                      'student_id': self.test_student_id,
                                      'full_name': self.test_student_name,
                                      'class_name': self.test_class_name
                                  })
        
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data['success'])
        self.assertEqual(data['student_id'], self.test_student_id)
        self.assertEqual(data['full_name'], self.test_student_name)
        self.assertEqual(data['class_name'], self.test_class_name)
        self.assertIn('embedding_dim', data)
    
    def test_embed_face_missing_image(self):
        """Test face embedding with missing image"""
        response = self.client.post('/embed_face', 
                                  json={
                                      'student_id': self.test_student_id,
                                      'full_name': self.test_student_name
                                  })
        
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertFalse(data['success'])
        self.assertIn('Image not provided', data['message'])
    
    def test_embed_face_missing_student_id(self):
        """Test face embedding with missing student_id"""
        response = self.client.post('/embed_face', 
                                  json={
                                      'image_base64': self.face_image_base64,
                                      'full_name': self.test_student_name
                                  })
        
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertFalse(data['success'])
        self.assertIn('Missing student_id', data['message'])
    
    def test_embed_face_no_face_detected(self):
        """Test face embedding with image containing no face"""
        response = self.client.post('/embed_face', 
                                  json={
                                      'image_base64': self.non_face_base64,
                                      'student_id': self.test_student_id,
                                      'full_name': self.test_student_name
                                  })
        
        self.assertEqual(response.status_code, 422)
        data = response.get_json()
        self.assertFalse(data['success'])
        self.assertIn('No face detected', data['message'])
    
    def test_embed_face_invalid_image(self):
        """Test face embedding with invalid image"""
        response = self.client.post('/embed_face', 
                                  json={
                                      'image_base64': self.corrupted_image_base64,
                                      'student_id': self.test_student_id,
                                      'full_name': self.test_student_name
                                  })
        
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertFalse(data['success'])
        self.assertIn('Image not provided', data['message'])

    # ==================== FACE RECOGNITION TESTS ====================
    
    def test_recognize_face_success(self):
        """Test successful face recognition"""
        # First embed a face
        self.client.post('/embed_face', 
                        json={
                            'image_base64': self.face_image_base64,
                            'student_id': self.test_student_id,
                            'full_name': self.test_student_name,
                            'class_name': self.test_class_name
                        })
        
        # Then try to recognize
        response = self.client.post('/recognize_face', 
                                  json={
                                      'image_base64': self.face_image_base64,
                                      'student_id': self.test_student_id
                                  })
        
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data['success'])
        self.assertEqual(data['student_id'], self.test_student_id)
        self.assertIn('similarity', data)
        self.assertIn('is_match', data)
        self.assertIn('threshold', data)
    
    def test_recognize_face_student_not_found(self):
        """Test face recognition with non-existent student"""
        response = self.client.post('/recognize_face', 
                                  json={
                                      'image_base64': self.face_image_base64,
                                      'student_id': 99999
                                  })
        
        self.assertEqual(response.status_code, 404)
        data = response.get_json()
        self.assertFalse(data['success'])
        self.assertIn('not found', data['message'])
    
    def test_recognize_face_missing_student_id(self):
        """Test face recognition with missing student_id"""
        response = self.client.post('/recognize_face', 
                                  json={
                                      'image_base64': self.face_image_base64
                                  })
        
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertFalse(data['success'])
        self.assertIn('Missing student_id', data['message'])

    # ==================== STUDENT MANAGEMENT TESTS ====================
    
    def test_get_all_students(self):
        """Test getting all students"""
        response = self.client.get('/students')
        
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data['success'])
        self.assertIn('students', data)
        self.assertIn('total', data)
        self.assertIsInstance(data['students'], list)
    
    def test_get_student_by_id(self):
        """Test getting student by ID"""
        # First create a student
        self.client.post('/embed_face', 
                        json={
                            'image_base64': self.face_image_base64,
                            'student_id': self.test_student_id,
                            'full_name': self.test_student_name,
                            'class_name': self.test_class_name
                        })
        
        response = self.client.get(f'/students/{self.test_student_id}')
        
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data['success'])
        self.assertEqual(data['student']['student_id'], self.test_student_id)
        self.assertEqual(data['student']['full_name'], self.test_student_name)
        self.assertEqual(data['student']['class_name'], self.test_class_name)
    
    def test_get_student_by_id_not_found(self):
        """Test getting non-existent student by ID"""
        response = self.client.get('/students/99999')
        
        self.assertEqual(response.status_code, 404)
        data = response.get_json()
        self.assertFalse(data['success'])
        self.assertIn('not found', data['message'])
    
    def test_get_students_by_class(self):
        """Test getting students by class"""
        # First create a student
        self.client.post('/embed_face', 
                        json={
                            'image_base64': self.face_image_base64,
                            'student_id': self.test_student_id,
                            'full_name': self.test_student_name,
                            'class_name': self.test_class_name
                        })
        
        response = self.client.get(f'/students/class/{self.test_class_name}')
        
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data['success'])
        self.assertEqual(data['class_name'], self.test_class_name)
        self.assertIn('students', data)
        self.assertIn('total', data)
    
    def test_check_student_exists(self):
        """Test checking if student exists"""
        # First create a student
        self.client.post('/embed_face', 
                        json={
                            'image_base64': self.face_image_base64,
                            'student_id': self.test_student_id,
                            'full_name': self.test_student_name,
                            'class_name': self.test_class_name
                        })
        
        response = self.client.get(f'/students/check/{self.test_student_id}')
        
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data['success'])
        self.assertTrue(data['exists'])
    
    def test_check_student_not_exists(self):
        """Test checking if non-existent student exists"""
        response = self.client.get('/students/check/99999')
        
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data['success'])
        self.assertFalse(data['exists'])
    
    def test_delete_student(self):
        """Test deleting a student"""
        # First create a student
        self.client.post('/embed_face', 
                        json={
                            'image_base64': self.face_image_base64,
                            'student_id': self.test_student_id,
                            'full_name': self.test_student_name,
                            'class_name': self.test_class_name
                        })
        
        response = self.client.delete(f'/students/{self.test_student_id}')
        
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data['success'])
        self.assertIn('deleted successfully', data['message'])
    
    def test_delete_student_not_found(self):
        """Test deleting non-existent student"""
        response = self.client.delete('/students/99999')
        
        self.assertEqual(response.status_code, 404)
        data = response.get_json()
        self.assertFalse(data['success'])
        self.assertIn('not found', data['message'])
    
    def test_update_student_embedding(self):
        """Test updating student embedding"""
        # First create a student
        self.client.post('/embed_face', 
                        json={
                            'image_base64': self.face_image_base64,
                            'student_id': self.test_student_id,
                            'full_name': self.test_student_name,
                            'class_name': self.test_class_name
                        })
        
        response = self.client.put(f'/students/{self.test_student_id}/embedding',
                                 json={'image_base64': self.face_image_base64})
        
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data['success'])
        self.assertEqual(data['student_id'], self.test_student_id)
        self.assertIn('embedding_dim', data)
    
    def test_update_student_embedding_not_found(self):
        """Test updating embedding for non-existent student"""
        response = self.client.put('/students/99999/embedding',
                                 json={'image_base64': self.face_image_base64})
        
        self.assertEqual(response.status_code, 404)
        data = response.get_json()
        self.assertFalse(data['success'])
        self.assertIn('not found', data['message'])

    # ==================== OCR TESTS ====================
    
    def test_ocr_student_card_success(self):
        """Test successful OCR of student card"""
        response = self.client.post('/ocr_student_card',
                                  json={'image_base64': self.student_card_base64})
        
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data['success'])
        self.assertIn('student_info', data)
        self.assertIn('raw_ocr', data)
        
        # Check if student info contains expected fields
        student_info = data['student_info']
        self.assertIn('full_name', student_info)
        self.assertIn('student_id', student_info)
        self.assertIn('class_name', student_info)
        self.assertIn('birth_date', student_info)
        self.assertIn('year_of_study', student_info)
    
    def test_ocr_student_card_missing_image(self):
        """Test OCR with missing image"""
        response = self.client.post('/ocr_student_card', json={})
        
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertFalse(data['success'])
        self.assertIn('Image not provided', data['message'])
    
    def test_ocr_student_card_invalid_image(self):
        """Test OCR with invalid image"""
        response = self.client.post('/ocr_student_card',
                                  json={'image_base64': self.corrupted_image_base64})
        
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertFalse(data['success'])
        self.assertIn('Image not provided', data['message'])

    # ==================== INTEGRATION TESTS ====================
    
    def test_full_workflow(self):
        """Test complete workflow: OCR -> Embed -> Recognize"""
        # Step 1: OCR student card
        ocr_response = self.client.post('/ocr_student_card',
                                      json={'image_base64': self.student_card_base64})
        self.assertEqual(ocr_response.status_code, 200)
        ocr_data = ocr_response.get_json()
        self.assertTrue(ocr_data['success'])
        
        # Step 2: Embed face using OCR data
        student_info = ocr_data['student_info']
        embed_response = self.client.post('/embed_face',
                                        json={
                                            'image_base64': self.face_image_base64,
                                            'student_id': student_info.get('student_id', self.test_student_id),
                                            'full_name': student_info.get('full_name', self.test_student_name),
                                            'class_name': student_info.get('class_name', self.test_class_name)
                                        })
        self.assertEqual(embed_response.status_code, 200)
        
        # Step 3: Recognize face
        recognize_response = self.client.post('/recognize_face',
                                            json={
                                                'image_base64': self.face_image_base64,
                                                'student_id': student_info.get('student_id', self.test_student_id)
                                            })
        self.assertEqual(recognize_response.status_code, 200)
        recognize_data = recognize_response.get_json()
        self.assertTrue(recognize_data['success'])
    
    def test_multipart_form_data(self):
        """Test endpoints with multipart form data instead of JSON"""
        # Create a temporary file
        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as tmp_file:
            cv2.imwrite(tmp_file.name, self.face_image)
            tmp_file_path = tmp_file.name
        
        try:
            with open(tmp_file_path, 'rb') as f:
                response = self.client.post('/embed_face',
                                          data={
                                              'image': f,
                                              'student_id': self.test_student_id,
                                              'full_name': self.test_student_name,
                                              'class_name': self.test_class_name
                                          },
                                          content_type='multipart/form-data')
            
            self.assertEqual(response.status_code, 200)
            data = response.get_json()
            self.assertTrue(data['success'])
        finally:
            os.unlink(tmp_file_path)

    # ==================== ERROR HANDLING TESTS ====================
    
    def test_invalid_json(self):
        """Test with invalid JSON"""
        response = self.client.post('/embed_face',
                                  data='invalid json',
                                  content_type='application/json')
        
        self.assertEqual(response.status_code, 400)
    
    def test_unsupported_method(self):
        """Test unsupported HTTP methods"""
        response = self.client.put('/students')
        self.assertEqual(response.status_code, 405)  # Method Not Allowed
        
        response = self.client.post('/students')
        self.assertEqual(response.status_code, 405)  # Method Not Allowed


class TestUtilityFunctions(unittest.TestCase):
    """Test utility functions"""
    
    def setUp(self):
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
    
    def test_decode_image_from_request_json(self):
        """Test decode_image_from_request with JSON data"""
        with self.app.test_request_context('/test', 
                                         method='POST',
                                         json={'image_base64': 'invalid_base64'}):
            result = decode_image_from_request()
            self.assertIsNone(result)
    
    def test_decode_image_from_request_no_data(self):
        """Test decode_image_from_request with no data"""
        with self.app.test_request_context('/test', method='POST'):
            result = decode_image_from_request()
            self.assertIsNone(result)


def run_tests():
    """Run all tests with detailed output"""
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add test classes
    test_suite.addTest(unittest.makeSuite(TestQuanLyHocSinhAPI))
    test_suite.addTest(unittest.makeSuite(TestUtilityFunctions))
    
    # Run tests with detailed output
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Print summary
    print(f"\n{'='*50}")
    print(f"TEST SUMMARY")
    print(f"{'='*50}")
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Success rate: {((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100):.1f}%")
    
    if result.failures:
        print(f"\nFAILURES:")
        for test, traceback in result.failures:
            print(f"- {test}: {traceback}")
    
    if result.errors:
        print(f"\nERRORS:")
        for test, traceback in result.errors:
            print(f"- {test}: {traceback}")
    
    return result.wasSuccessful()


if __name__ == '__main__':
    print("Starting QuanLyHocSinh API Tests...")
    print("="*50)
    
    success = run_tests()
    
    if success:
        print("\n✅ All tests passed!")
        exit(0)
    else:
        print("\n❌ Some tests failed!")
        exit(1)
