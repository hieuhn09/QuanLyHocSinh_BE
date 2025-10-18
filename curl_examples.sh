#!/bin/bash
# QuanLyHocSinh API - Curl Examples
# Host: 103.112.211.148:5001

BASE_URL="http://103.112.211.148:5001"

echo "🚀 QuanLyHocSinh API - Curl Examples"
echo "Base URL: $BASE_URL"
echo "=================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_header() {
    echo -e "\n${BLUE}📋 $1${NC}"
    echo "----------------------------------------"
}

print_command() {
    echo -e "${YELLOW}Command:${NC}"
    echo "$1"
    echo ""
}

print_response() {
    echo -e "${GREEN}Expected Response:${NC}"
    echo "$1"
    echo ""
}

# 1. Get all students
print_header "1. GET /students - Lấy danh sách tất cả học sinh"
print_command "curl -X GET $BASE_URL/students"
print_response '{
  "success": true,
  "students": [...],
  "total": 0
}'

# 2. Embed face
print_header "2. POST /embed_face - Đăng ký face embedding"
print_command "curl -X POST $BASE_URL/embed_face \\
  -F \"image=@student_photo.jpg\" \\
  -F \"student_id=12345\" \\
  -F \"full_name=Nguyễn Văn A\" \\
  -F \"class_name=10A1\""
print_response '{
  "success": true,
  "student_id": "12345",
  "full_name": "Nguyễn Văn A",
  "class_name": "10A1",
  "action": "created",
  "embedding_dim": 512
}'

# 3. Recognize face
print_header "3. POST /recognize_face - Nhận diện học sinh"
print_command "curl -X POST $BASE_URL/recognize_face \\
  -F \"image=@test_photo.jpg\" \\
  -F \"student_id=12345\""
print_response '{
  "success": true,
  "student_id": "12345",
  "full_name": "Nguyễn Văn A",
  "class_name": "10A1",
  "similarity": 0.85,
  "is_match": true,
  "threshold": 0.6
}'

# 4. Get student by ID
print_header "4. GET /students/{id} - Lấy thông tin học sinh theo ID"
print_command "curl -X GET $BASE_URL/students/12345"
print_response '{
  "success": true,
  "student": {
    "student_id": 12345,
    "full_name": "Nguyễn Văn A",
    "class_name": "10A1",
    "has_embedding": true
  }
}'

# 5. Get students by class
print_header "5. GET /students/class/{class_name} - Lấy học sinh theo lớp"
print_command "curl -X GET $BASE_URL/students/class/10A1"
print_response '{
  "success": true,
  "class_name": "10A1",
  "students": [...],
  "total": 1
}'

# 6. Check student exists
print_header "6. GET /students/check/{id} - Kiểm tra học sinh tồn tại"
print_command "curl -X GET $BASE_URL/students/check/12345"
print_response '{
  "success": true,
  "student_id": 12345,
  "exists": true
}'

# 7. Update student embedding
print_header "7. PUT /students/{id}/embedding - Cập nhật face embedding"
print_command "curl -X PUT $BASE_URL/students/12345/embedding \\
  -F \"image=@new_photo.jpg\""
print_response '{
  "success": true,
  "student_id": 12345,
  "message": "Face embedding updated successfully",
  "embedding_dim": 512
}'

# 8. Delete student
print_header "8. DELETE /students/{id} - Xóa học sinh"
print_command "curl -X DELETE $BASE_URL/students/12345"
print_response '{
  "success": true,
  "message": "Student with ID 12345 deleted successfully"
}'

# 9. OCR student card
print_header "9. POST /ocr_student_card - OCR thẻ học sinh"
print_command "curl -X POST $BASE_URL/ocr_student_card \\
  -F \"image=@student_card.jpg\""
print_response '{
  "success": true,
  "student_info": {
    "full_name": "HOÀNG VĂN THỦY",
    "student_id": "2489045896",
    "class_name": "A",
    "birth_date": "19/10/2010",
    "year_of_study": "2025 - 2028"
  },
  "raw_ocr": "JSON response from AI"
}'

# 10. JSON Examples
print_header "10. JSON Examples - Sử dụng JSON thay vì form-data"

echo -e "${YELLOW}Embed Face với JSON:${NC}"
echo "curl -X POST $BASE_URL/embed_face \\"
echo "  -H \"Content-Type: application/json\" \\"
echo "  -d '{"
echo "    \"image_base64\": \"base64_encoded_image_string\","
echo "    \"student_id\": \"12345\","
echo "    \"full_name\": \"Nguyễn Văn A\","
echo "    \"class_name\": \"10A1\""
echo "  }'"
echo ""

echo -e "${YELLOW}Recognize Face với JSON:${NC}"
echo "curl -X POST $BASE_URL/recognize_face \\"
echo "  -H \"Content-Type: application/json\" \\"
echo "  -d '{"
echo "    \"image_base64\": \"base64_encoded_image_string\","
echo "    \"student_id\": \"12345\""
echo "  }'"
echo ""

echo -e "${YELLOW}OCR với JSON:${NC}"
echo "curl -X POST $BASE_URL/ocr_student_card \\"
echo "  -H \"Content-Type: application/json\" \\"
echo "  -d '{"
echo "    \"image_base64\": \"base64_encoded_image_string\""
echo "  }'"
echo ""

# 11. Test Commands
print_header "11. Test Commands - Kiểm tra API hoạt động"

echo -e "${YELLOW}Test server connection:${NC}"
echo "curl -X GET $BASE_URL/students"
echo ""

echo -e "${YELLOW}Test với ảnh có sẵn:${NC}"
echo "curl -X POST $BASE_URL/embed_face \\"
echo "  -F \"image=@test.jpg\" \\"
echo "  -F \"student_id=99999\" \\"
echo "  -F \"full_name=Test User\" \\"
echo "  -F \"class_name=TestClass\""
echo ""

echo -e "${YELLOW}Load test (10 requests):${NC}"
echo "for i in {1..10}; do"
echo "  curl -X GET $BASE_URL/students &"
echo "done"
echo "wait"
echo ""

# 12. Error Examples
print_header "12. Error Examples - Các lỗi thường gặp"

echo -e "${RED}Missing image:${NC}"
echo "curl -X POST $BASE_URL/embed_face \\"
echo "  -F \"student_id=12345\""
echo "Response: {\"success\": false, \"message\": \"Image not provided or invalid\"}"
echo ""

echo -e "${RED}Missing student_id:${NC}"
echo "curl -X POST $BASE_URL/embed_face \\"
echo "  -F \"image=@test.jpg\""
echo "Response: {\"success\": false, \"message\": \"Missing student_id\"}"
echo ""

echo -e "${RED}No face detected:${NC}"
echo "curl -X POST $BASE_URL/embed_face \\"
echo "  -F \"image=@no_face_image.jpg\" \\"
echo "  -F \"student_id=12345\""
echo "Response: {\"success\": false, \"message\": \"No face detected\"}"
echo ""

echo -e "${RED}Student not found:${NC}"
echo "curl -X GET $BASE_URL/students/99999"
echo "Response: {\"success\": false, \"message\": \"Student with ID 99999 not found\"}"
echo ""

# 13. Workflow Examples
print_header "13. Complete Workflows - Quy trình hoàn chỉnh"

echo -e "${YELLOW}Workflow 1: Đăng ký học sinh mới${NC}"
echo "# Bước 1: Kiểm tra học sinh đã tồn tại chưa"
echo "curl -X GET $BASE_URL/students/check/12345"
echo ""
echo "# Bước 2: Đăng ký face embedding"
echo "curl -X POST $BASE_URL/embed_face \\"
echo "  -F \"image=@student_photo.jpg\" \\"
echo "  -F \"student_id=12345\" \\"
echo "  -F \"full_name=Nguyễn Văn A\" \\"
echo "  -F \"class_name=10A1\""
echo ""
echo "# Bước 3: Xác nhận đăng ký thành công"
echo "curl -X GET $BASE_URL/students/12345"
echo ""

echo -e "${YELLOW}Workflow 2: OCR và đăng ký tự động${NC}"
echo "# Bước 1: OCR thẻ học sinh"
echo "curl -X POST $BASE_URL/ocr_student_card \\"
echo "  -F \"image=@student_card.jpg\""
echo ""
echo "# Bước 2: Đăng ký với thông tin từ OCR"
echo "curl -X POST $BASE_URL/embed_face \\"
echo "  -F \"image=@student_face.jpg\" \\"
echo "  -F \"student_id=2489045896\" \\"
echo "  -F \"full_name=HOÀNG VĂN THỦY\" \\"
echo "  -F \"class_name=A\""
echo ""

echo -e "${YELLOW}Workflow 3: Nhận diện và điểm danh${NC}"
echo "# Bước 1: Nhận diện học sinh"
echo "curl -X POST $BASE_URL/recognize_face \\"
echo "  -F \"image=@attendance_photo.jpg\" \\"
echo "  -F \"student_id=12345\""
echo ""
echo "# Bước 2: Kiểm tra kết quả"
echo "# Nếu is_match = true, ghi nhận điểm danh"
echo ""

echo -e "\n${GREEN}✅ Tất cả examples đã sẵn sàng!${NC}"
echo -e "${BLUE}💡 Tip: Thay thế @filename.jpg bằng đường dẫn ảnh thực tế${NC}"
echo -e "${BLUE}💡 Tip: Sử dụng -v flag để xem chi tiết request/response${NC}"
echo -e "${BLUE}💡 Tip: Thêm | jq để format JSON response đẹp hơn${NC}"
echo ""
echo "Example: curl -X GET $BASE_URL/students | jq"

