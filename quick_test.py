#!/usr/bin/env python3
"""
Quick test script for QuanLyHocSinh_be API
Simple tests to verify basic functionality
"""

import requests
import base64
import cv2
import numpy as np
from PIL import Image, ImageDraw
import json
import time

class QuickAPITester:
    def __init__(self, base_url="http://103.112.211.148:5001"):
        self.base_url = base_url
        self.test_student_id = 99999
        self.test_student_name = "Test Student"
        self.test_class_name = "TestClass"
        
    def create_test_image(self):
        """Create a simple test image"""
        # Create a larger, more detailed face-like image
        img = Image.new('RGB', (400, 400), color='white')
        draw = ImageDraw.Draw(img)
        
        # Draw a more detailed face
        # Face outline (larger)
        draw.ellipse([100, 100, 300, 300], outline='black', width=3)
        
        # Eyes (larger and more prominent)
        draw.ellipse([140, 160, 180, 200], fill='black')  # Left eye
        draw.ellipse([220, 160, 260, 200], fill='black')  # Right eye
        
        # Eyebrows
        draw.arc([130, 140, 190, 170], 0, 180, fill='black', width=3)  # Left eyebrow
        draw.arc([210, 140, 270, 170], 0, 180, fill='black', width=3)  # Right eyebrow
        
        # Nose
        draw.polygon([(200, 200), (190, 230), (210, 230)], fill='black')
        
        # Mouth (more prominent)
        draw.arc([160, 240, 240, 280], 0, 180, fill='black', width=4)
        
        # Add some skin tone
        draw.ellipse([110, 110, 290, 290], fill='#FFDBAC')
        
        # Convert to OpenCV format
        img_cv = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
        return img_cv
    
    def image_to_base64(self, image):
        """Convert image to base64"""
        _, buffer = cv2.imencode('.jpg', image)
        return base64.b64encode(buffer).decode('utf-8')
    
    def test_server_connection(self):
        """Test if server is running"""
        try:
            response = requests.get(f"{self.base_url}/students", timeout=5)
            print(f"✅ Server connection: {response.status_code}")
            return True
        except requests.exceptions.RequestException as e:
            print(f"❌ Server connection failed: {e}")
            return False
    
    def test_get_students(self):
        """Test GET /students endpoint"""
        try:
            response = requests.get(f"{self.base_url}/students")
            data = response.json()
            print(f"✅ GET /students: {response.status_code} - Found {data.get('total', 0)} students")
            return True
        except Exception as e:
            print(f"❌ GET /students failed: {e}")
            return False
    
    def test_embed_face(self):
        """Test face embedding"""
        try:
            # Try to use real test image first
            try:
                test_image = cv2.imread('test.jpg')
                if test_image is None:
                    raise FileNotFoundError("test.jpg not found")
            except:
                # Fallback to generated image
                test_image = self.create_test_image()
            
            image_base64 = self.image_to_base64(test_image)
            
            response = requests.post(f"{self.base_url}/embed_face", 
                                   json={
                                       'image_base64': image_base64,
                                       'student_id': self.test_student_id,
                                       'full_name': self.test_student_name,
                                       'class_name': self.test_class_name
                                   })
            
            data = response.json()
            if data.get('success'):
                print(f"✅ POST /embed_face: {response.status_code} - Student {self.test_student_id} created")
                return True
            else:
                print(f"❌ POST /embed_face failed: {data.get('message', 'Unknown error')}")
                return False
        except Exception as e:
            print(f"❌ POST /embed_face failed: {e}")
            return False
    
    def test_recognize_face(self):
        """Test face recognition"""
        try:
            # Try to use real test image first
            try:
                test_image = cv2.imread('test.jpg')
                if test_image is None:
                    raise FileNotFoundError("test.jpg not found")
            except:
                # Fallback to generated image
                test_image = self.create_test_image()
            
            image_base64 = self.image_to_base64(test_image)
            
            response = requests.post(f"{self.base_url}/recognize_face",
                                   json={
                                       'image_base64': image_base64,
                                       'student_id': self.test_student_id
                                   })
            
            data = response.json()
            if data.get('success'):
                similarity = data.get('similarity', 0)
                is_match = data.get('is_match', False)
                print(f"✅ POST /recognize_face: {response.status_code} - Similarity: {similarity:.3f}, Match: {is_match}")
                return True
            else:
                print(f"❌ POST /recognize_face failed: {data.get('message', 'Unknown error')}")
                return False
        except Exception as e:
            print(f"❌ POST /recognize_face failed: {e}")
            return False
    
    def test_get_student_by_id(self):
        """Test getting student by ID"""
        try:
            response = requests.get(f"{self.base_url}/students/{self.test_student_id}")
            data = response.json()
            if data.get('success'):
                student = data.get('student', {})
                print(f"✅ GET /students/{self.test_student_id}: {response.status_code} - {student.get('full_name', 'Unknown')}")
                return True
            else:
                print(f"❌ GET /students/{self.test_student_id} failed: {data.get('message', 'Unknown error')}")
                return False
        except Exception as e:
            print(f"❌ GET /students/{self.test_student_id} failed: {e}")
            return False
    
    def test_ocr_student_card(self):
        """Test OCR functionality"""
        try:
            # Create a simple student card image
            img = Image.new('RGB', (400, 250), color='white')
            draw = ImageDraw.Draw(img)
            
            # Add some text
            draw.text((20, 20), "THẺ HỌC SINH", fill='black')
            draw.text((20, 60), f"Họ và tên: {self.test_student_name}", fill='black')
            draw.text((20, 90), f"Mã số: {self.test_student_id}", fill='black')
            draw.text((20, 120), f"Lớp: {self.test_class_name}", fill='black')
            
            # Convert to base64
            img_cv = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
            image_base64 = self.image_to_base64(img_cv)
            
            response = requests.post(f"{self.base_url}/ocr_student_card",
                                   json={'image_base64': image_base64})
            
            data = response.json()
            if data.get('success'):
                student_info = data.get('student_info', {})
                print(f"✅ POST /ocr_student_card: {response.status_code} - OCR successful")
                return True
            else:
                print(f"❌ POST /ocr_student_card failed: {data.get('message', 'Unknown error')}")
                return False
        except Exception as e:
            print(f"❌ POST /ocr_student_card failed: {e}")
            return False
    
    def test_delete_student(self):
        """Test deleting student"""
        try:
            response = requests.delete(f"{self.base_url}/students/{self.test_student_id}")
            data = response.json()
            if data.get('success'):
                print(f"✅ DELETE /students/{self.test_student_id}: {response.status_code} - Student deleted")
                return True
            else:
                print(f"❌ DELETE /students/{self.test_student_id} failed: {data.get('message', 'Unknown error')}")
                return False
        except Exception as e:
            print(f"❌ DELETE /students/{self.test_student_id} failed: {e}")
            return False
    
    def run_all_tests(self):
        """Run all tests"""
        print("🚀 Starting Quick API Tests...")
        print("=" * 50)
        
        tests = [
            ("Server Connection", self.test_server_connection),
            ("Get Students", self.test_get_students),
            ("Embed Face", self.test_embed_face),
            ("Recognize Face", self.test_recognize_face),
            ("Get Student by ID", self.test_get_student_by_id),
            ("OCR Student Card", self.test_ocr_student_card),
            ("Delete Student", self.test_delete_student),
        ]
        
        results = []
        for test_name, test_func in tests:
            print(f"\n🧪 Testing: {test_name}")
            try:
                result = test_func()
                results.append((test_name, result))
                time.sleep(0.5)  # Small delay between tests
            except Exception as e:
                print(f"❌ {test_name} crashed: {e}")
                results.append((test_name, False))
        
        # Summary
        print("\n" + "=" * 50)
        print("📊 TEST SUMMARY")
        print("=" * 50)
        
        passed = sum(1 for _, result in results if result)
        total = len(results)
        
        for test_name, result in results:
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"{status} - {test_name}")
        
        print(f"\nResults: {passed}/{total} tests passed ({passed/total*100:.1f}%)")
        
        if passed == total:
            print("🎉 All tests passed!")
        else:
            print("⚠️  Some tests failed. Check the output above for details.")
        
        return passed == total


def main():
    """Main function"""
    import sys
    
    # Get base URL from command line argument or use default
    base_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:5001"
    
    print(f"Testing API at: {base_url}")
    print("Make sure the server is running with: python3 app.py")
    print()
    
    tester = QuickAPITester(base_url)
    success = tester.run_all_tests()
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
