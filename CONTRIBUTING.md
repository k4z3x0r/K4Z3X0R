# Đóng góp cho K4Z3X0R

Tạo nhánh riêng từ nhánh mặc định đã cập nhật. Ghi lại mã commit bằng `git rev-parse HEAD` và phiên bản công cụ để người khác chạy lại. Tách thay đổi theo từng lỗi và kèm ca thử tái hiện.

Dùng Python 3.12. Bảng trong README do GitHub Actions sinh tự động. Sửa mã nguồn tạo bảng và thử bằng dữ liệu giả trước. Không sửa số liệu lịch sử để làm đẹp biểu đồ.

## Kiểm tra từ thư mục gốc

```sh
python -B .github/dashboard/test_refresh.py
```

Trong đề nghị hợp nhất, ghi kết quả trước và sau, điều chưa kiểm chứng và nguồn của thư viện mới kèm giấy phép tương thích. Giữ nguyên các thông báo bản quyền. Khi cần hoàn tác, dùng `git revert <commit>` trên một nhánh mới và chạy lại các kiểm tra trên.

Đọc [hướng dẫn bảo mật](SECURITY.md) trước khi gửi dữ liệu chẩn đoán.
