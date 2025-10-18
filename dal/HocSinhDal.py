import sqlite3
import os
from objects.HocSinh import HocSinh
from config import config
import pickle
import numpy as np

class HocSinhDal:
    def __init__(self):
        self._check_config()
        self._ensure_database_exists()
        self._create_table_if_not_exists()

    def _check_config(self):
        """Kiểm tra và tạo config nếu chưa tồn tại"""
        try:
            # Kiểm tra xem config.DATABASE có tồn tại không
            if not hasattr(config, 'DATABASE'):
                # Nếu chưa có, tạo giá trị mặc định
                config.DATABASE = 'database/database.sqlite'
                print("Warning: config.DATABASE not found, using default: database/database.sqlite")
        except Exception as e:
            print(f"Error checking config: {e}")
            # Fallback nếu có lỗi
            config.DATABASE = 'database/database.sqlite'

    def _ensure_database_exists(self):
        """Đảm bảo thư mục database tồn tại"""
        try:
            # Tạo thư mục database nếu chưa tồn tại
            db_dir = os.path.dirname(config.DATABASE)
            if db_dir and not os.path.exists(db_dir):
                os.makedirs(db_dir)
                print(f"Created database directory: {db_dir}")
        except Exception as e:
            print(f"Error creating database directory: {e}")

    def _create_table_if_not_exists(self):
        """Tạo bảng HocSinh nếu chưa tồn tại"""
        try:
            conn = sqlite3.connect(config.DATABASE)
            cursor = conn.cursor()
            
            # Tạo bảng HocSinh
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS HocSinh (
                    Id TEXT PRIMARY KEY,
                    HoTen TEXT NOT NULL,
                    Emb BLOB NOT NULL,
                    Lop TEXT
                )
            ''')
            
            # Tạo index để tăng tốc độ tìm kiếm
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_hocsinh_id ON HocSinh(Id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_hocsinh_lop ON HocSinh(Lop)')
            
            conn.commit()
            conn.close()
            print("HocSinh table created/verified successfully")
        except Exception as e:
            print(f"Error creating HocSinh table: {e}")

    def insert(self, hoten, id, emb: np.ndarray, lop=None):
        """
        Thêm học sinh mới với face embedding
        Args:
            hoten: Họ tên học sinh
            id: ID học sinh
            emb: Face embedding vector
            lop: Lớp học (optional)
        """
        vector_blob = pickle.dumps(emb)
        try:
            print(f"Inserting embedding for student {hoten}: {emb.shape}")
            conn = sqlite3.connect(config.DATABASE)
            conn.execute(
                "INSERT INTO HocSinh(HoTen, Id, Emb, Lop) values(?,?,?,?)", 
                (hoten, id, vector_blob, lop)
            )
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print('Error inserting student: ', e)
            return False

    def update(self, hoten, id, emb, lop=None):
        """
        Cập nhật thông tin học sinh và face embedding
        Args:
            hoten: Họ tên học sinh
            id: ID học sinh
            emb: Face embedding vector
            lop: Lớp học (optional)
        """
        vector_blob = pickle.dumps(emb)
        try:
            conn = sqlite3.connect(config.DATABASE)
            conn.execute(
                "UPDATE HocSinh SET HoTen = ?, Emb = ?, Lop = ? WHERE Id = ?", 
                (hoten, vector_blob, lop, id)
            )
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print('Error updating student: ', e)
            return False

    def delete(self, id):
        """
        Xóa học sinh theo ID
        Args:
            id: ID học sinh cần xóa
        """
        try:
            conn = sqlite3.connect(config.DATABASE)
            conn.execute("DELETE FROM HocSinh WHERE Id = ?", (id,))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print('Error deleting student: ', e)
            return False

    def get_all(self):
        """
        Lấy tất cả học sinh
        Returns:
            List[HocSinh]: Danh sách tất cả học sinh
        """
        hoc_sinhs = []
        try:
            conn = sqlite3.connect(config.DATABASE)
            cur = conn.cursor()
            cur.execute("SELECT * FROM HocSinh")
            rows = cur.fetchall()
            for row in rows:
                hs = HocSinh()
                hs.Id = row[0]
                hs.HoTen = row[1]
                hs.Emb = pickle.loads(row[2])
                hs.Lop = row[3] if len(row) > 3 else None
                print(f"Loaded embedding for student {hs.HoTen}: {hs.Emb.shape}")
                hoc_sinhs.append(hs)
            conn.close()
            return hoc_sinhs
        except Exception as e:
            print('Error getting all students: ', e)
            return hoc_sinhs

    def get_by_id(self, id):
        """
        Lấy học sinh theo ID
        Args:
            id: ID học sinh
        Returns:
            HocSinh: Thông tin học sinh hoặc None nếu không tìm thấy
        """
        try:
            conn = sqlite3.connect(config.DATABASE)
            cur = conn.cursor()
            cur.execute("SELECT * FROM HocSinh WHERE Id = ?", (id,))
            row = cur.fetchone()
            conn.close()
            
            if row:
                hs = HocSinh()
                hs.Id = row[0]
                hs.HoTen = row[1]
                hs.Emb = pickle.loads(row[2])
                hs.Lop = row[3] if len(row) > 3 else None
                return hs
            return None
        except Exception as e:
            print('Error getting student by ID: ', e)
            return None

    def get_face_embedding_by_id(self, id):
        """
        Lấy face embedding của học sinh theo ID (phục vụ checkin/checkout)
        Args:
            id: ID học sinh
        Returns:
            np.ndarray: Face embedding vector hoặc None nếu không tìm thấy
        """
        try:
            conn = sqlite3.connect(config.DATABASE)
            cur = conn.cursor()
            cur.execute("SELECT Emb FROM HocSinh WHERE Id = ?", (id,))
            row = cur.fetchone()
            conn.close()
            
            if row:
                emb = pickle.loads(row[0])
                print(f"Loaded face embedding for student ID {id}: {emb.shape}")
                return emb
            return None
        except Exception as e:
            print('Error getting face embedding by ID: ', e)
            return None

    def get_by_class(self, lop):
        """
        Lấy danh sách học sinh theo lớp
        Args:
            lop: Tên lớp
        Returns:
            List[HocSinh]: Danh sách học sinh trong lớp
        """
        hoc_sinhs = []
        try:
            conn = sqlite3.connect(config.DATABASE)
            cur = conn.cursor()
            cur.execute("SELECT * FROM HocSinh WHERE Lop = ?", (lop,))
            rows = cur.fetchall()
            for row in rows:
                hs = HocSinh()
                hs.Id = row[0]
                hs.HoTen = row[1]
                hs.Emb = pickle.loads(row[2])
                hs.Lop = row[3] if len(row) > 3 else None
                hoc_sinhs.append(hs)
            conn.close()
            return hoc_sinhs
        except Exception as e:
            print('Error getting students by class: ', e)
            return hoc_sinhs

    def update_face_embedding(self, id, emb: np.ndarray):
        """
        Cập nhật face embedding cho học sinh theo ID
        Args:
            id: ID học sinh
            emb: Face embedding vector mới
        """
        vector_blob = pickle.dumps(emb)
        try:
            conn = sqlite3.connect(config.DATABASE)
            conn.execute(
                "UPDATE HocSinh SET Emb = ? WHERE Id = ?", 
                (vector_blob, id)
            )
            conn.commit()
            conn.close()
            print(f"Updated face embedding for student ID {id}: {emb.shape}")
            return True
        except Exception as e:
            print('Error updating face embedding: ', e)
            return False

    def check_student_exists(self, id):
        """
        Kiểm tra học sinh có tồn tại trong database không
        Args:
            id: ID học sinh
        Returns:
            bool: True nếu tồn tại, False nếu không
        """
        try:
            conn = sqlite3.connect(config.DATABASE)
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) FROM HocSinh WHERE Id = ?", (id,))
            count = cur.fetchone()[0]
            conn.close()
            return count > 0
        except Exception as e:
            print('Error checking student existence: ', e)
            return False
