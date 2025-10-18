from flask import Flask, request, jsonify
from flask_cors import CORS
import base64
import io
import numpy as np
import cv2
from openai import OpenAI
from dotenv import load_dotenv
import os
load_dotenv()

api_key = os.getenv('OPENAI_API_KEY')

# Local modules
from modules.face_detection import FaceDetection
from modules.face_recognition import FaceRecognition
from dal.HocSinhDal import HocSinhDal


app = Flask(__name__)
CORS(app)  # Enable CORS for all routes


def decode_image_from_request() -> np.ndarray:
    """
    Decode an image from either multipart form-data (field 'image')
    or JSON/base64 (field 'image_base64'). Returns BGR np.ndarray.
    """
    if 'image' in request.files:
        file_storage = request.files['image']
        file_bytes = np.frombuffer(file_storage.read(), dtype=np.uint8)
        image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
        return image

    data = request.get_json(silent=True) or {}
    image_b64 = data.get('image_base64')
    if image_b64:
        try:
            decoded = base64.b64decode(image_b64)
            file_bytes = np.frombuffer(decoded, dtype=np.uint8)
            image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
            return image
        except Exception:
            return None
    return None


# Initialize models/DAL once
face_detector = FaceDetection()
face_recognizer = FaceRecognition()
hoc_sinh_dal = HocSinhDal()


@app.route('/embed_face', methods=['POST'])
def embed_face():
    """
    1) Detect face from input image
    2) Compute embedding
    3) Save embedding to SQLite with provided student id (and optional name, class)
    """
    image = decode_image_from_request()
    if image is None:
        return jsonify({"success": False, "message": "Image not provided or invalid"}), 400

    # Get parameters from form or JSON
    data = request.get_json(silent=True) or {}
    student_id = request.form.get('student_id') or data.get('student_id')
    full_name = request.form.get('full_name') or data.get('full_name') or ''
    class_name = request.form.get('class_name') or data.get('class_name')

    if not student_id:
        return jsonify({"success": False, "message": "Missing student_id"}), 400

    detection = face_detector.detect(image)
    faces = detection.get('faces', [])
    if not faces:
        return jsonify({"success": False, "message": "No face detected"}), 422

    face_img = faces[0]
    emb = face_recognizer.get_embed(face_img)

    # Save to HocSinh table
    try:
        # Check if student already exists, if yes update, if no insert
        if hoc_sinh_dal.check_student_exists(student_id):
            success = hoc_sinh_dal.update(full_name, student_id, emb, class_name)
            action = "updated"
        else:
            success = hoc_sinh_dal.insert(full_name, student_id, emb, class_name)
            action = "created"
            
        if not success:
            return jsonify({"success": False, "message": "Failed to save embedding"}), 500
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

    return jsonify({
        "success": True,
        "student_id": student_id,
        "full_name": full_name,
        "class_name": class_name,
        "action": action,
        "embedding_dim": int(emb.size)
    })


@app.route('/recognize_face', methods=['POST'])
def recognize_face():
    """
    1) Detect face from input image
    2) Compute embedding
    3) Compare with specific student_id (1-1 comparison)
    """
    image = decode_image_from_request()
    if image is None:
        return jsonify({"success": False, "message": "Image not provided or invalid"}), 400

    # Get student_id from request
    data = request.get_json(silent=True) or {}
    student_id = request.form.get('student_id') or data.get('student_id')
    
    if not student_id:
        return jsonify({"success": False, "message": "Missing student_id"}), 400

    detection = face_detector.detect(image)
    faces = detection.get('faces', [])
    if not faces:
        return jsonify({"success": False, "message": "No face detected"}), 422

    face_img = faces[0]
    current_emb = face_recognizer.get_embed(face_img)

    # Get specific student's embedding
    try:
        student_emb = hoc_sinh_dal.get_face_embedding_by_id(student_id)
        if student_emb is None:
            return jsonify({"success": False, "message": f"Student with ID {student_id} not found"}), 404
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

    # Compute similarity score (cosine similarity)
    try:
        a = current_emb.reshape(1, -1).astype(np.float32)
        b = student_emb.reshape(1, -1).astype(np.float32)
        
        # Cosine similarity
        dot_product = np.dot(a, b.T)[0][0]
        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)
        
        if norm_a == 0 or norm_b == 0:
            similarity = 0.0
        else:
            similarity = float(dot_product / (norm_a * norm_b))
            
    except Exception as e:
        return jsonify({"success": False, "message": f"Error computing similarity: {str(e)}"}), 500

    # Get student info for response
    try:
        student_info = hoc_sinh_dal.get_by_id(student_id)
        student_name = student_info.HoTen if student_info else "Unknown"
        student_class = student_info.Lop if student_info else None
    except Exception:
        student_name = "Unknown"
        student_class = None

    # Determine if it's a match (threshold can be adjusted)
    threshold = 0.5  # Adjust this threshold as needed
    is_match = similarity >= threshold

    return jsonify({
        "success": True,
        "student_id": student_id,
        "full_name": student_name,
        "class_name": student_class,
        "similarity": similarity,
        "is_match": is_match,
        "threshold": threshold
    })


@app.route('/students', methods=['GET'])
def get_all_students():
    """
    Lấy danh sách tất cả học sinh
    """
    try:
        students = hoc_sinh_dal.get_all()
        student_list = []
        
        for student in students:
            student_list.append({
                "student_id": student.Id,
                "full_name": student.HoTen,
                "class_name": student.Lop,
                "has_embedding": student.Emb is not None
            })
        
        return jsonify({
            "success": True,
            "students": student_list,
            "total": len(student_list)
        })
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/students/<student_id>', methods=['GET'])
def get_student(student_id):
    """
    Lấy thông tin học sinh theo ID
    """
    try:
        student = hoc_sinh_dal.get_by_id(student_id)
        if not student:
            return jsonify({"success": False, "message": f"Student with ID {student_id} not found"}), 404
        
        return jsonify({
            "success": True,
            "student": {
                "student_id": student.Id,
                "full_name": student.HoTen,
                "class_name": student.Lop,
                "has_embedding": student.Emb is not None
            }
        })
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/students/class/<class_name>', methods=['GET'])
def get_students_by_class(class_name):
    """
    Lấy danh sách học sinh theo lớp
    """
    try:
        students = hoc_sinh_dal.get_by_class(class_name)
        student_list = []
        
        for student in students:
            student_list.append({
                "student_id": student.Id,
                "full_name": student.HoTen,
                "class_name": student.Lop,
                "has_embedding": student.Emb is not None
            })
        
        return jsonify({
            "success": True,
            "class_name": class_name,
            "students": student_list,
            "total": len(student_list)
        })
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/students/<student_id>', methods=['DELETE'])
def delete_student(student_id):
    """
    Xóa học sinh theo ID
    """
    try:
        # Check if student exists
        if not hoc_sinh_dal.check_student_exists(student_id):
            return jsonify({"success": False, "message": f"Student with ID {student_id} not found"}), 404
        
        success = hoc_sinh_dal.delete(student_id)
        if not success:
            return jsonify({"success": False, "message": "Failed to delete student"}), 500
        
        return jsonify({
            "success": True,
            "message": f"Student with ID {student_id} deleted successfully"
        })
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/students/<student_id>/embedding', methods=['PUT'])
def update_student_embedding(student_id):
    """
    Cập nhật face embedding cho học sinh
    """
    image = decode_image_from_request()
    if image is None:
        return jsonify({"success": False, "message": "Image not provided or invalid"}), 400

    # Check if student exists
    if not hoc_sinh_dal.check_student_exists(student_id):
        return jsonify({"success": False, "message": f"Student with ID {student_id} not found"}), 404

    detection = face_detector.detect(image)
    faces = detection.get('faces', [])
    if not faces:
        return jsonify({"success": False, "message": "No face detected"}), 422

    face_img = faces[0]
    emb = face_recognizer.get_embed(face_img)

    try:
        success = hoc_sinh_dal.update_face_embedding(student_id, emb)
        if not success:
            return jsonify({"success": False, "message": "Failed to update embedding"}), 500
        
        return jsonify({
            "success": True,
            "student_id": student_id,
            "message": "Face embedding updated successfully",
            "embedding_dim": int(emb.size)
        })
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/students/check/<student_id>', methods=['GET'])
def check_student_exists(student_id):
    """
    Kiểm tra học sinh có tồn tại không
    """
    try:
        exists = hoc_sinh_dal.check_student_exists(student_id)
        return jsonify({
            "success": True,
            "student_id": student_id,
            "exists": exists
        })
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@app.route('/ocr_student_card', methods=['POST'])
def ocr_student_card():
    """
    OCR thẻ học sinh để trích xuất thông tin
    """
    PROMPT = """Hãy phân tích thẻ học sinh trong ảnh này và trích xuất thông tin sau:
                            - Họ và tên (full_name)
                            - Mã số học sinh (student_id) 
                            - Lớp (class_name)
                            - Ngày sinh (birth_date)
                            - Niên khoá (year_of_study)
                            
                            Trả về kết quả dưới dạng JSON với format, không có text khác, không cần thêm ```json ```:
                            {
                                "full_name": "Họ và tên",
                                "student_id": "Mã số học sinh", 
                                "class_name": "Lớp",
                                "birth_date": "Ngày sinh",
                                "year_of_study": "Niên khoá"
                            }
                            
                            Nếu không tìm thấy thông tin nào, để trống string "". 
                            
                            """

    
    image = decode_image_from_request()
    if image is None:
        return jsonify({"success": False, "message": "Image not provided or invalid"}), 400

    try:
        # Encode image to base64
        _, buffer = cv2.imencode('.jpg', image)
        image_base64 = base64.b64encode(buffer).decode('utf-8')
        
        # Initialize OpenAI client
        client = OpenAI(api_key=api_key)
        
        # Create OCR request
        response = client.chat.completions.create(
            model="gpt-4.1-mini",  # Using gpt-4o instead of gpt-4.1
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": PROMPT
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_base64}"
                            }
                        }
                    ]
                }   
            ],
            max_tokens=500
        )
        
        # Extract response text
        ocr_result = response.choices[0].message.content.strip()
        
        # Try to parse JSON response
        try:
            import json
            student_info = json.loads(ocr_result)

            # Validate required fields
            if not student_info.get('student_id'):
                return jsonify({
                    "success": False, 
                    "message": "Không tìm thấy mã số sinh viên trong thẻ"
                }), 422
            
            return jsonify({
                "success": True,
                "student_info": student_info,
                "raw_ocr": ocr_result
            })
            
        except json.JSONDecodeError:
            # If JSON parsing fails, return raw text
            return jsonify({
                "success": True,
                "student_info": {
                    "full_name": "",
                    "student_id": "",
                    "class_name": "",
                    "birth_date": "",
                    "year_of_study": ""
                },
                "raw_ocr": ocr_result,
                "note": "Không thể parse JSON, trả về raw text"
            })
            
    except ImportError:
        return jsonify({
            "success": False, 
            "message": "OpenAI library not installed. Please install: pip install openai"
        }), 500
    except Exception as e:
        return jsonify({
            "success": False, 
            "message": f"OCR processing failed: {str(e)}"
        }), 500

def create_app():
    return app


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)


