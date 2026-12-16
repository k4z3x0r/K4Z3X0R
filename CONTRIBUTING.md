# Đóng góp cho K4Z3X0R

Tạo nhánh riêng từ nhánh mặc định đã cập nhật. Ghi lại mã commit bằng `git rev-parse HEAD` và phiên bản công cụ để người khác chạy lại. Tách thay đổi theo từng lỗi và kèm ca thử tái hiện.

Dùng Python 3.12. Bảng trong README do GitHub Actions sinh tự động. Sửa mã nguồn tạo bảng và thử bằng dữ liệu giả trước. Không sửa số liệu lịch sử để làm đẹp biểu đồ.

## Kiểm tra từ thư mục gốc

```sh
python -B .github/dashboard/test_refresh.py
```

Trong đề nghị hợp nhất, ghi kết quả trước và sau, điều chưa kiểm chứng và nguồn của thư viện mới kèm giấy phép tương thích. Giữ nguyên các thông báo bản quyền. Khi cần hoàn tác, dùng `git revert <commit>` trên một nhánh mới và chạy lại các kiểm tra trên.

Đọc [hướng dẫn bảo mật](SECURITY.md) trước khi gửi dữ liệu chẩn đoán.

## Tự cập nhật hồ sơ

[Quy trình tổng hợp](https://github.com/k4z3x0r/K4Z3X0R/actions/workflows/dashboard.yml) được lên lịch vào phút 11 và 41 mỗi giờ. GitHub có thể đưa lần chạy vào hàng đợi. Dùng **Run workflow** trên nhánh `main` để làm mới ngay. Mốc giờ trong README tính theo UTC+7 và cho biết lần ghi dữ liệu gần nhất. Khi chỉ có giờ thay đổi, lịch chạy giữ nguyên nội dung hiện tại.

Giữ đúng một cặp mốc `featured` ở phần đầu và một cặp mốc `dashboard` trong phần chi tiết của README. Dữ liệu của hai vùng lấy từ cùng một lần đọc sáu kho. Lịch sử giữ tối đa 91 ngày có số liệu, mỗi ngày một dòng dữ liệu tổng hợp. Không sửa số liệu bằng tay.

Chạy `python .github/dashboard/test_refresh.py` và `python .github/check_public_docs.py` trước khi đẩy thay đổi. Ảnh bìa chính là `assets/cybersecurity.svg`. Ảnh động và các thẻ dự án trong mục mở rộng được làm mới qua [quy trình hình ảnh](https://github.com/k4z3x0r/K4Z3X0R/actions/workflows/refresh-stats.yml).
