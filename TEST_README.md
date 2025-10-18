# QuanLyHocSinh API Testing Guide

## Tổng quan

Dự án này có 2 loại test chính:

1. **`test_app.py`** - Test suite đầy đủ với unittest framework
2. **`quick_test.py`** - Test nhanh để kiểm tra API cơ bản

## Cài đặt Dependencies

```bash
# Cài đặt dependencies cho testing
pip3 install -r test_requirements.txt

# Hoặc cài đặt thủ công
pip3 install pytest pytest-flask pytest-cov pillow requests
```

## Chạy Tests

### 1. Quick Test (Khuyến nghị cho test nhanh)

```bash
# Đảm bảo server đang chạy
python3 app.py &

# Chạy quick test
python3 quick_test.py

# Hoặc test với server khác
python3 quick_test.py http://localhost:5001
```

### 2. Full Test Suite

```bash
# Chạy tất cả tests với unittest
python3 test_app.py

# Hoặc sử dụng pytest (nếu đã cài đặt)
pytest test_app.py -v
```

## Các Test Cases

### Face Detection & Recognition Tests
- ✅ Embed face thành công
- ✅ Embed face với ảnh không có khuôn mặt
- ✅ Embed face thiếu thông tin
- ✅ Recognize face thành công
- ✅ Recognize face với student không tồn tại

### Student Management Tests
- ✅ Lấy danh sách tất cả học sinh
- ✅ Lấy thông tin học sinh theo ID
- ✅ Lấy học sinh theo lớp
- ✅ Kiểm tra học sinh có tồn tại
- ✅ Xóa học sinh
- ✅ Cập nhật face embedding

### OCR Tests
- ✅ OCR thẻ học sinh thành công
- ✅ OCR với ảnh không hợp lệ
- ✅ OCR thiếu ảnh

### Integration Tests
- ✅ Workflow đầy đủ: OCR → Embed → Recognize
- ✅ Test với multipart form data
- ✅ Test error handling

## Test Data

Tests tự động tạo:
- **Face Image**: Ảnh khuôn mặt đơn giản để test face detection
- **Student Card Image**: Ảnh thẻ học sinh mẫu để test OCR
- **Non-face Image**: Ảnh không có khuôn mặt để test negative cases
- **Corrupted Image**: Dữ liệu ảnh không hợp lệ để test error handling

## Expected Results

### Quick Test
```
🚀 Starting Quick API Tests...
==================================================

🧪 Testing: Server Connection
✅ Server connection: 200

🧪 Testing: Get Students
✅ GET /students: 200 - Found 0 students

🧪 Testing: Embed Face
✅ POST /embed_face: 200 - Student 99999 created

🧪 Testing: Recognize Face
✅ POST /recognize_face: 200 - Similarity: 0.850, Match: True

🧪 Testing: Get Student by ID
✅ GET /students/99999: 200 - Test Student

🧪 Testing: OCR Student Card
✅ POST /ocr_student_card: 200 - OCR successful

🧪 Testing: Delete Student
✅ DELETE /students/99999: 200 - Student deleted

==================================================
📊 TEST SUMMARY
==================================================
✅ PASS - Server Connection
✅ PASS - Get Students
✅ PASS - Embed Face
✅ PASS - Recognize Face
✅ PASS - Get Student by ID
✅ PASS - OCR Student Card
✅ PASS - Delete Student

Results: 7/7 tests passed (100.0%)
🎉 All tests passed!
```

## Troubleshooting

### Lỗi thường gặp:

1. **Server không chạy**
   ```
   ❌ Server connection failed: Connection refused
   ```
   **Giải pháp**: Chạy `python3 app.py` trước khi test

2. **Thiếu dependencies**
   ```
   ModuleNotFoundError: No module named 'PIL'
   ```
   **Giải pháp**: Cài đặt `pip3 install pillow`

3. **OpenAI API Key không có**
   ```
   OCR processing failed: API key not found
   ```
   **Giải pháp**: Tạo file `.env` với `OPENAI_API_KEY=your_key`

4. **Face detection không hoạt động**
   ```
   No face detected
   ```
   **Giải pháp**: Kiểm tra ảnh test có khuôn mặt rõ ràng không

## Customization

### Thay đổi test data:
```python
# Trong test_app.py hoặc quick_test.py
cls.test_student_id = 12345  # Thay đổi ID học sinh test
cls.test_student_name = "Tên khác"  # Thay đổi tên
cls.test_class_name = "Lớp khác"  # Thay đổi lớp
```

### Thêm test cases mới:
```python
def test_new_feature(self):
    """Test new feature"""
    response = self.client.post('/new_endpoint', json={...})
    self.assertEqual(response.status_code, 200)
    # Add assertions here
```

## Performance Testing

Để test performance, có thể chạy:
```bash
# Test với nhiều requests
for i in {1..10}; do python3 quick_test.py; done
```

## Continuous Integration

Để tích hợp với CI/CD:
```bash
# Chạy tests và tạo coverage report
pytest test_app.py --cov=app --cov-report=html
```
