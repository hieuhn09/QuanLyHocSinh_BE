# 🎓 QuanLyHocSinh API

Hệ thống Face Recognition và OCR cho quản lý học sinh sử dụng AI.

## 🚀 Quick Start

### API Base URL
```
http://103.112.211.148:5001
```

### Test API
```bash
# Kiểm tra server hoạt động
curl -X GET http://103.112.211.148:5001/students

# Xem tất cả examples
./curl_examples.sh
```

## 📚 Documentation

- **[API Documentation](API_DOCUMENTATION.md)** - Chi tiết đầy đủ về tất cả endpoints
- **[Curl Examples](curl_examples.sh)** - Các lệnh curl mẫu
- **[Test Suite](test_app.py)** - Test cases đầy đủ
- **[Quick Test](quick_test.py)** - Test nhanh API

## 🔧 Main Features

### 1. Face Recognition
- **Embed Face**: Lưu face embedding cho học sinh
- **Recognize Face**: Nhận diện học sinh từ ảnh
- **Update Embedding**: Cập nhật face embedding

### 2. Student Management
- **Get Students**: Lấy danh sách học sinh
- **Get by ID**: Lấy thông tin học sinh theo ID
- **Get by Class**: Lấy học sinh theo lớp
- **Delete Student**: Xóa học sinh

### 3. OCR Student Card
- **OCR**: Trích xuất thông tin từ thẻ học sinh
- **Auto Register**: OCR và đăng ký tự động

## 🎯 Quick Examples

### Đăng ký học sinh mới
```bash
curl -X POST http://103.112.211.148:5001/embed_face \
  -F "image=@student_photo.jpg" \
  -F "student_id=12345" \
  -F "full_name=Nguyễn Văn A" \
  -F "class_name=10A1"
```

### Nhận diện học sinh
```bash
curl -X POST http://103.112.211.148:5001/recognize_face \
  -F "image=@test_photo.jpg" \
  -F "student_id=12345"
```

### OCR thẻ học sinh
```bash
curl -X POST http://103.112.211.148:5001/ocr_student_card \
  -F "image=@student_card.jpg"
```

## 🧪 Testing

### Quick Test
```bash
python3 quick_test.py
```

### Full Test Suite
```bash
python3 test_app.py
```

## 📱 Integration

### Mobile Apps
- **Android**: OkHttp, Retrofit
- **iOS**: URLSession, Alamofire
- **Flutter**: http package

### Web Apps
- **JavaScript**: Fetch API, Axios
- **React**: axios, fetch
- **Vue**: axios

## ⚠️ Requirements

### Images
- **Format**: JPG, PNG
- **Size**: Max 10MB
- **Quality**: Clear, well-lit
- **Face**: Must be visible and clear

### API Key
- **OpenAI API Key** required for OCR functionality
- Set in `.env` file: `OPENAI_API_KEY=your_key`

## 🛠️ Troubleshooting

### Common Issues
1. **No face detected**: Use clear photos with visible faces
2. **OCR inaccurate**: Use high-quality student card images
3. **Server timeout**: Check network connection
4. **API key error**: Verify OpenAI API key configuration

### Error Codes
- **400**: Bad Request (missing parameters, invalid image)
- **404**: Not Found (student doesn't exist)
- **422**: Unprocessable Entity (no face detected)
- **500**: Internal Server Error (server issues)

## 📊 Response Format

All responses follow this format:
```json
{
  "success": true/false,
  "message": "Description",
  "data": {...}
}
```

## 🔒 Security

- Use HTTPS in production
- Validate image uploads
- Implement rate limiting
- Secure API keys
- Regular backups

## 📞 Support

- **API Host**: 103.112.211.148:5001
- **Documentation**: See API_DOCUMENTATION.md
- **Test Suite**: See test files

---

**Version**: 1.0.0  
**Last Updated**: $(date)  
**API Host**: 103.112.211.148:5001

