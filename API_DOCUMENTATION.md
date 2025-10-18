# 📚 API Documentation - Hệ thống Face Recognition cho Học sinh

## 🚀 Base URL
```
http://103.112.211.148:5001
```

## 📋 Danh sách API Endpoints

### 1. **POST** `/embed_face` - Lưu face embedding cho học sinh

**Mô tả**: Phát hiện khuôn mặt từ ảnh và lưu embedding vào database

**Request**:
- **Content-Type**: `multipart/form-data` hoặc `application/json`
- **Parameters**:
  - `image` (file) hoặc `image_base64` (string): Ảnh chứa khuôn mặt
  - `student_id` (string/int): ID học sinh (bắt buộc)
  - `full_name` (string): Họ tên học sinh (tùy chọn)
  - `class_name` (string): Tên lớp (tùy chọn)

**Response**:
```json
{
  "success": true,
  "student_id": "1",
  "full_name": "Nguyễn Văn A",
  "class_name": "10A1",
  "action": "created",
  "embedding_dim": 512
}
```

**Example cURL**:
```bash
curl -X POST http://103.112.211.148:5001/embed_face \
  -F "image=@student_photo.jpg" \
  -F "student_id=1" \
  -F "full_name=Nguyễn Văn A" \
  -F "class_name=10A1"
```

**Example cURL với JSON**:
```bash
curl -X POST http://103.112.211.148:5001/embed_face \
  -H "Content-Type: application/json" \
  -d '{
    "image_base64": "base64_encoded_image_string",
    "student_id": "1",
    "full_name": "Nguyễn Văn A",
    "class_name": "10A1"
  }'
```

---

### 2. **POST** `/recognize_face` - So sánh 1-1 với học sinh

**Mô tả**: So sánh khuôn mặt trong ảnh với embedding của học sinh cụ thể

**Request**:
- **Content-Type**: `multipart/form-data` hoặc `application/json`
- **Parameters**:
  - `image` (file) hoặc `image_base64` (string): Ảnh chứa khuôn mặt
  - `student_id` (string/int): ID học sinh để so sánh (bắt buộc)

**Response**:
```json
{
  "success": true,
  "student_id": "1",
  "full_name": "Nguyễn Văn A",
  "class_name": "10A1",
  "similarity": 0.85,
  "is_match": true,
  "threshold": 0.6
}
```

**Example cURL**:
```bash
curl -X POST http://103.112.211.148:5001/recognize_face \
  -F "image=@test_photo.jpg" \
  -F "student_id=1"
```

**Example cURL với JSON**:
```bash
curl -X POST http://103.112.211.148:5001/recognize_face \
  -H "Content-Type: application/json" \
  -d '{
    "image_base64": "base64_encoded_image_string",
    "student_id": "1"
  }'
```

---

### 3. **GET** `/students` - Lấy danh sách tất cả học sinh

**Mô tả**: Lấy danh sách tất cả học sinh trong database

**Response**:
```json
{
  "success": true,
  "students": [
    {
      "student_id": 1,
      "full_name": "Nguyễn Văn A",
      "class_name": "10A1",
      "has_embedding": true
    }
  ],
  "total": 1
}
```

**Example cURL**:
```bash
curl -X GET http://103.112.211.148:5001/students
```

---

### 4. **GET** `/students/{student_id}` - Lấy thông tin học sinh theo ID

**Mô tả**: Lấy thông tin chi tiết của một học sinh

**Parameters**:
- `student_id` (int): ID học sinh

**Response**:
```json
{
  "success": true,
  "student": {
    "student_id": 1,
    "full_name": "Nguyễn Văn A",
    "class_name": "10A1",
    "has_embedding": true
  }
}
```

**Example cURL**:
```bash
curl -X GET http://103.112.211.148:5001/students/1
```

---

### 5. **GET** `/students/class/{class_name}` - Lấy học sinh theo lớp

**Mô tả**: Lấy danh sách học sinh trong một lớp cụ thể

**Parameters**:
- `class_name` (string): Tên lớp

**Response**:
```json
{
  "success": true,
  "class_name": "10A1",
  "students": [
    {
      "student_id": 1,
      "full_name": "Nguyễn Văn A",
      "class_name": "10A1",
      "has_embedding": true
    }
  ],
  "total": 1
}
```

**Example cURL**:
```bash
curl -X GET http://103.112.211.148:5001/students/class/10A1
```

---

### 6. **DELETE** `/students/{student_id}` - Xóa học sinh

**Mô tả**: Xóa học sinh khỏi database

**Parameters**:
- `student_id` (int): ID học sinh cần xóa

**Response**:
```json
{
  "success": true,
  "message": "Student with ID 1 deleted successfully"
}
```

**Example cURL**:
```bash
curl -X DELETE http://103.112.211.148:5001/students/1
```

---

### 7. **PUT** `/students/{student_id}/embedding` - Cập nhật face embedding

**Mô tả**: Cập nhật face embedding cho học sinh đã tồn tại

**Request**:
- **Content-Type**: `multipart/form-data` hoặc `application/json`
- **Parameters**:
  - `image` (file) hoặc `image_base64` (string): Ảnh chứa khuôn mặt mới
  - `student_id` (int): ID học sinh (trong URL)

**Response**:
```json
{
  "success": true,
  "student_id": 1,
  "message": "Face embedding updated successfully",
  "embedding_dim": 512
}
```

**Example cURL**:
```bash
curl -X PUT http://103.112.211.148:5001/students/1/embedding \
  -F "image=@new_photo.jpg"
```

**Example cURL với JSON**:
```bash
curl -X PUT http://103.112.211.148:5001/students/1/embedding \
  -H "Content-Type: application/json" \
  -d '{
    "image_base64": "base64_encoded_image_string"
  }'
```

---

### 8. **GET** `/students/check/{student_id}` - Kiểm tra học sinh tồn tại

**Mô tả**: Kiểm tra học sinh có tồn tại trong database không

**Parameters**:
- `student_id` (int): ID học sinh

**Response**:
```json
{
  "success": true,
  "student_id": 1,
  "exists": true
}
```

**Example cURL**:
```bash
curl -X GET http://103.112.211.148:5001/students/check/1
```

---

### 9. **POST** `/ocr_student_card` - OCR thẻ sinh viên

**Mô tả**: Trích xuất thông tin từ thẻ sinh viên bằng AI

**Request**:
- **Content-Type**: `multipart/form-data` hoặc `application/json`
- **Parameters**:
  - `image` (file) hoặc `image_base64` (string): Ảnh thẻ sinh viên

**Response**:
```json
{
  "success": true,
  "student_info": {
    "full_name": "Nguyễn Văn A",
    "student_id": "SV001",
    "class_name": "10A1",
    "birth_date": "01/01/2000",
    "faculty": "Công nghệ thông tin"
  },
  "raw_ocr": "JSON response from AI"
}
```

**Example cURL**:
```bash
curl -X POST http://103.112.211.148:5001/ocr_student_card \
  -F "image=@student_card.jpg"
```

**Example cURL với JSON**:
```bash
curl -X POST http://103.112.211.148:5001/ocr_student_card \
  -H "Content-Type: application/json" \
  -d '{
    "image_base64": "base64_encoded_image_string"
  }'
```

---

### 10. **POST** `/ocr_and_register` - OCR và đăng ký tự động

**Mô tả**: OCR thẻ sinh viên và tự động đăng ký face embedding

**Request**:
- **Content-Type**: `multipart/form-data` hoặc `application/json`
- **Parameters**:
  - `image` (file) hoặc `image_base64` (string): Ảnh thẻ sinh viên
  - `face_image_base64` (string): Ảnh khuôn mặt (base64, tùy chọn)

**Response**:
```json
{
  "success": true,
  "student_info": {
    "full_name": "Nguyễn Văn A",
    "student_id": "SV001",
    "class_name": "10A1"
  },
  "face_registration": {
    "action": "created",
    "embedding_dim": 512
  },
  "message": "OCR thành công và đăng ký face embedding created"
}
```

**Example cURL**:
```bash
curl -X POST http://103.112.211.148:5001/ocr_and_register \
  -F "image=@student_card.jpg" \
  -F "face_image_base64=base64_encoded_face_image"
```

**Example cURL với JSON**:
```bash
curl -X POST http://103.112.211.148:5001/ocr_and_register \
  -H "Content-Type: application/json" \
  -d '{
    "image_base64": "base64_encoded_image_string",
    "face_image_base64": "base64_encoded_face_image_string"
  }'
```

---

## 🚀 Quick Start Examples

### 1. Workflow đầy đủ: Đăng ký học sinh mới

```bash
# Bước 1: Lấy danh sách học sinh hiện tại
curl -X GET http://103.112.211.148:5001/students

# Bước 2: Đăng ký face embedding cho học sinh mới
curl -X POST http://103.112.211.148:5001/embed_face \
  -F "image=@student_photo.jpg" \
  -F "student_id=12345" \
  -F "full_name=Nguyễn Văn A" \
  -F "class_name=10A1"

# Bước 3: Kiểm tra học sinh đã được tạo
curl -X GET http://103.112.211.148:5001/students/12345
```

### 2. Workflow: OCR thẻ học sinh và đăng ký tự động

```bash
# OCR thẻ học sinh để lấy thông tin
curl -X POST http://103.112.211.148:5001/ocr_student_card \
  -F "image=@student_card.jpg"

# Đăng ký face embedding với thông tin từ OCR
curl -X POST http://103.112.211.148:5001/embed_face \
  -F "image=@student_face.jpg" \
  -F "student_id=2489045896" \
  -F "full_name=HOÀNG VĂN THỦY" \
  -F "class_name=A"
```

### 3. Workflow: Nhận diện học sinh

```bash
# Nhận diện học sinh từ ảnh chụp
curl -X POST http://103.112.211.148:5001/recognize_face \
  -F "image=@test_photo.jpg" \
  -F "student_id=12345"

# Kiểm tra kết quả
# Response sẽ chứa similarity score và is_match
```

### 4. Quản lý học sinh theo lớp

```bash
# Lấy tất cả học sinh lớp 10A1
curl -X GET http://103.112.211.148:5001/students/class/10A1

# Cập nhật face embedding cho học sinh
curl -X PUT http://103.112.211.148:5001/students/12345/embedding \
  -F "image=@new_photo.jpg"

# Xóa học sinh
curl -X DELETE http://103.112.211.148:5001/students/12345
```

## 📱 Mobile App Integration Examples

### Android (Java/Kotlin)
```java
// Upload image và nhận diện
OkHttpClient client = new OkHttpClient();
RequestBody requestBody = new MultipartBody.Builder()
    .setType(MultipartBody.FORM)
    .addFormDataPart("image", "photo.jpg", 
        RequestBody.create(MediaType.parse("image/*"), imageFile))
    .addFormDataPart("student_id", "12345")
    .build();

Request request = new Request.Builder()
    .url("http://103.112.211.148:5001/recognize_face")
    .post(requestBody)
    .build();
```

### iOS (Swift)
```swift
// Upload image và nhận diện
let url = URL(string: "http://103.112.211.148:5001/recognize_face")!
var request = URLRequest(url: url)
request.httpMethod = "POST"

let boundary = UUID().uuidString
request.setValue("multipart/form-data; boundary=\(boundary)", forHTTPHeaderField: "Content-Type")

var body = Data()
body.append("--\(boundary)\r\n".data(using: .utf8)!)
body.append("Content-Disposition: form-data; name=\"image\"; filename=\"photo.jpg\"\r\n".data(using: .utf8)!)
body.append("Content-Type: image/jpeg\r\n\r\n".data(using: .utf8)!)
body.append(imageData)
body.append("\r\n--\(boundary)--\r\n".data(using: .utf8)!)
```

### Web (JavaScript)
```javascript
// Upload image và nhận diện
const formData = new FormData();
formData.append('image', imageFile);
formData.append('student_id', '12345');

fetch('http://103.112.211.148:5001/recognize_face', {
    method: 'POST',
    body: formData
})
.then(response => response.json())
.then(data => {
    console.log('Recognition result:', data);
    if (data.success && data.is_match) {
        console.log(`Student ${data.full_name} recognized!`);
    }
});
```

## 🔧 Cấu hình

### Threshold cho Face Recognition
- **Mặc định**: 0.6
- **Có thể điều chỉnh** trong code tại dòng 161 của `api/app.py`
- **Khuyến nghị**: 0.5-0.7 tùy thuộc vào độ chính xác mong muốn

## ⚠️ Error Handling

### Common Error Responses

#### 1. **400 Bad Request**
```json
{
  "success": false,
  "message": "Image not provided or invalid"
}
```
**Nguyên nhân**: Không có ảnh hoặc ảnh không hợp lệ
**Giải pháp**: Kiểm tra file ảnh và format

#### 2. **400 Bad Request**
```json
{
  "success": false,
  "message": "Missing student_id"
}
```
**Nguyên nhân**: Thiếu tham số student_id
**Giải pháp**: Thêm student_id vào request

#### 3. **422 Unprocessable Entity**
```json
{
  "success": false,
  "message": "No face detected"
}
```
**Nguyên nhân**: Không phát hiện được khuôn mặt trong ảnh
**Giải pháp**: Sử dụng ảnh có khuôn mặt rõ ràng, đủ ánh sáng

#### 4. **404 Not Found**
```json
{
  "success": false,
  "message": "Student with ID 12345 not found"
}
```
**Nguyên nhân**: Học sinh không tồn tại trong database
**Giải pháp**: Kiểm tra student_id hoặc tạo học sinh mới

#### 5. **500 Internal Server Error**
```json
{
  "success": false,
  "message": "OCR processing failed: API key not found"
}
```
**Nguyên nhân**: Thiếu OpenAI API key
**Giải pháp**: Cấu hình OPENAI_API_KEY trong .env file

## 🛠️ Troubleshooting

### 1. Server không phản hồi
```bash
# Kiểm tra server có đang chạy không
curl -X GET http://103.112.211.148:5001/students

# Nếu không phản hồi, kiểm tra:
# - Server có đang chạy không
# - Port 5001 có bị block không
# - Firewall có cho phép kết nối không
```

### 2. Face detection không hoạt động
```bash
# Test với ảnh đơn giản
curl -X POST http://103.112.211.148:5001/embed_face \
  -F "image=@test.jpg" \
  -F "student_id=99999" \
  -F "full_name=Test User"

# Yêu cầu ảnh:
# - Kích thước tối thiểu: 200x200 pixels
# - Khuôn mặt rõ ràng, đủ ánh sáng
# - Format: JPG, PNG
# - Không bị mờ, không bị che khuất
```

### 3. OCR không chính xác
```bash
# Test OCR với thẻ học sinh rõ ràng
curl -X POST http://103.112.211.148:5001/ocr_student_card \
  -F "image=@clear_student_card.jpg"

# Yêu cầu ảnh thẻ:
# - Chất lượng cao, không bị mờ
# - Text rõ ràng, không bị che khuất
# - Đủ ánh sáng, không bị phản quang
# - Format: JPG, PNG
```

### 4. Performance Issues
```bash
# Kiểm tra response time
time curl -X GET http://103.112.211.148:5001/students

# Nếu chậm, có thể do:
# - Model AI đang load lần đầu
# - Ảnh quá lớn
# - Network latency
```

## 📊 Testing & Validation

### Test API Health
```bash
# Test cơ bản
curl -X GET http://103.112.211.148:5001/students

# Test face detection
curl -X POST http://103.112.211.148:5001/embed_face \
  -F "image=@test.jpg" \
  -F "student_id=99999" \
  -F "full_name=Test User"

# Test OCR
curl -X POST http://103.112.211.148:5001/ocr_student_card \
  -F "image=@test_card.jpg"
```

### Load Testing
```bash
# Test với nhiều requests
for i in {1..10}; do
  curl -X GET http://103.112.211.148:5001/students &
done
wait
```

### Database
- **SQLite**: `database/database.sqlite`
- **Tự động tạo** bảng và thư mục nếu chưa tồn tại

## 🔒 Security & Best Practices

### 1. API Security
```bash
# Sử dụng HTTPS trong production
# Thêm authentication nếu cần
# Rate limiting để tránh spam
```

### 2. Image Handling
```bash
# Validate image size (max 10MB)
# Validate image format (JPG, PNG only)
# Sanitize file names
# Store images securely
```

### 3. Data Privacy
```bash
# Không log ảnh cá nhân
# Encrypt sensitive data
# Regular backup database
# GDPR compliance
```

### 4. Performance Optimization
```bash
# Compress images trước khi upload
# Cache face embeddings
# Use CDN cho static files
# Monitor API response times
```

## 📈 Monitoring & Analytics

### Health Check Endpoint
```bash
# Kiểm tra server health
curl -X GET http://103.112.211.148:5001/students

# Response time monitoring
time curl -X GET http://103.112.211.148:5001/students
```

### Logging
```bash
# Server logs
tail -f /var/log/quanlyhocsinh.log

# Error monitoring
grep "ERROR" /var/log/quanlyhocsinh.log
```

## 🚀 Deployment

### Production Setup
```bash
# 1. Install dependencies
pip3 install -r requirements.txt

# 2. Configure environment
cp .env.example .env
# Edit .env with your settings

# 3. Start server
python3 app.py

# 4. Use process manager (PM2, systemd)
pm2 start app.py --name "quanlyhocsinh-api"
```

### Docker Deployment
```dockerfile
FROM python:3.8-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5001
CMD ["python", "app.py"]
```

## 📞 Support

### Contact Information
- **API Base URL**: `http://103.112.211.148:5001`
- **Documentation**: This file
- **Test Suite**: `test_app.py`, `quick_test.py`

### Common Issues
1. **Face detection fails**: Use clear, well-lit photos
2. **OCR inaccurate**: Use high-quality student card images
3. **Server timeout**: Check network connection and server status
4. **API key errors**: Verify OpenAI API key configuration

---

**Last Updated**: $(date)
**Version**: 1.0.0
**API Host**: 103.112.211.148:5001

### OpenAI Configuration
- **Model**: `gpt-4o` (có thể thay đổi trong code)
- **API Key**: Cần set environment variable `OPENAI_API_KEY`
- **Installation**: `pip install openai>=1.0.0`

## 📝 Error Codes

| Code | Mô tả |
|------|-------|
| 400 | Bad Request - Thiếu tham số hoặc dữ liệu không hợp lệ |
| 404 | Not Found - Không tìm thấy học sinh hoặc không có kết quả |
| 422 | Unprocessable Entity - Không phát hiện được khuôn mặt |
| 500 | Internal Server Error - Lỗi server |

## 🚀 Khởi chạy Server

```bash
cd /Volumes/Ổ\ của\ Hiếu/WORK/Backend/MbfW600kInference
python api/app.py
```

Server sẽ chạy tại: `http://localhost:5001`

## 📊 Workflow sử dụng

1. **Đăng ký học sinh**: Sử dụng `/embed_face` để lưu face embedding
2. **Checkin/Checkout**: Sử dụng `/recognize_face` để xác thực học sinh
3. **Quản lý**: Sử dụng các API `/students/*` để quản lý dữ liệu

## 🔍 Testing

Sử dụng Postman hoặc cURL để test các API endpoints. Đảm bảo có ảnh chứa khuôn mặt rõ ràng để test.
