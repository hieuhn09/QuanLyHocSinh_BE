#!/usr/bin/env python3
"""
Demo test script - Simple examples of how to use the API
"""

import requests
import base64
import cv2
import json

def demo_api_usage():
    """Demonstrate basic API usage"""
    
    base_url = "http://localhost:5001"
    
    print("🎯 QuanLyHocSinh API Demo")
    print("=" * 40)
    
    # 1. Check server status
    print("\n1. Checking server status...")
    try:
        response = requests.get(f"{base_url}/students")
        print(f"✅ Server is running (Status: {response.status_code})")
    except:
        print("❌ Server is not running. Please start with: python3 app.py")
        return
    
    # 2. Get all students
    print("\n2. Getting all students...")
    response = requests.get(f"{base_url}/students")
    data = response.json()
    print(f"Found {data.get('total', 0)} students in database")
    
    # 3. Test with real image if available
    print("\n3. Testing with real image...")
    try:
        # Load test image
        image = cv2.imread('test.jpg')
        if image is not None:
            # Convert to base64
            _, buffer = cv2.imencode('.jpg', image)
            image_base64 = base64.b64encode(buffer).decode('utf-8')
            
            # Test embed face
            print("   Testing face embedding...")
            embed_response = requests.post(f"{base_url}/embed_face", 
                                         json={
                                             'image_base64': image_base64,
                                             'student_id': 12345,
                                             'full_name': 'Demo Student',
                                             'class_name': 'Demo Class'
                                         })
            
            if embed_response.json().get('success'):
                print("   ✅ Face embedding successful")
                
                # Test recognition
                print("   Testing face recognition...")
                recognize_response = requests.post(f"{base_url}/recognize_face",
                                                 json={
                                                     'image_base64': image_base64,
                                                     'student_id': 12345
                                                 })
                
                if recognize_response.json().get('success'):
                    similarity = recognize_response.json().get('similarity', 0)
                    is_match = recognize_response.json().get('is_match', False)
                    print(f"   ✅ Face recognition successful - Similarity: {similarity:.3f}, Match: {is_match}")
                else:
                    print("   ❌ Face recognition failed")
            else:
                print("   ❌ Face embedding failed")
        else:
            print("   ⚠️  No test image found (test.jpg)")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # 4. Test OCR
    print("\n4. Testing OCR functionality...")
    try:
        # Create a simple test image for OCR
        import numpy as np
        from PIL import Image, ImageDraw
        
        # Create a simple student card
        img = Image.new('RGB', (400, 250), color='white')
        draw = ImageDraw.Draw(img)
        draw.text((20, 20), "THẺ HỌC SINH", fill='black')
        draw.text((20, 60), "Họ và tên: Nguyễn Văn Demo", fill='black')
        draw.text((20, 90), "Mã số: 12345", fill='black')
        draw.text((20, 120), "Lớp: 10A1", fill='black')
        
        # Convert to base64
        img_cv = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
        _, buffer = cv2.imencode('.jpg', img_cv)
        image_base64 = base64.b64encode(buffer).decode('utf-8')
        
        ocr_response = requests.post(f"{base_url}/ocr_student_card",
                                   json={'image_base64': image_base64})
        
        if ocr_response.json().get('success'):
            student_info = ocr_response.json().get('student_info', {})
            print("   ✅ OCR successful")
            print(f"   📋 Extracted info: {json.dumps(student_info, indent=2, ensure_ascii=False)}")
        else:
            print("   ❌ OCR failed")
    except Exception as e:
        print(f"   ❌ OCR error: {e}")
    
    print("\n" + "=" * 40)
    print("🎉 Demo completed!")

if __name__ == "__main__":
    demo_api_usage()
