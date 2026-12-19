# Harness² cho vas-blog-writer

Thử nghiệm độc lập với bản build Vercel. Dùng [Google Harness²](https://github.com/google-research/harness2) để chọn checklist kiểm tra HTML sau build. Xem [nghiên cứu](https://arxiv.org/abs/2610.14224) để hiểu cách chuyển kinh nghiệm giữa các nhiệm vụ.

## Kế hoạch và cách đo

1. Chạy riêng hàm audit của check_article.py trên bản sao tạm của từng cặp VI/EN. Mỗi ca lỗi thay đúng một chi tiết ở một ngôn ngữ. Lưu kết quả để các ứng viên dùng chung dữ liệu.
2. Chạy bộ lập lịch Harness² với k=2 ở hai chế độ agg và seq trên Popost rồi OpenTV. Mỗi chế độ có thư viện riêng. Bộ đề xuất xác định chọn trong ba câu viết sẵn. Trình mô phỏng nhận diện từng câu trong bản sao SKILL.md và bật kiểm tra tương ứng cho lang, liên kết # và alt ảnh bìa.
3. Sau khi chọn xong mới chấm C++ 3D Styles, Explainer Video và NB3 Pixel Character Craft. Mỗi bài có một cặp sạch và 10 cặp lỗi. Canonical là đối chứng đã có trong checker. Thiếu og:title chỉ xuất hiện ở bước này.

## Chạy lại từ thư mục gốc VAS

Cần Git, Python 3.12 hoặc 3.13 và một bản sao mã nguồn Google. Chỉ bước lấy mã lần đầu cần mạng. Có thể dùng lại thư mục upstream đúng commit. Không cần cài gói Python hay cấu hình model.

```sh
LAB=$(mktemp -d)
git clone --no-checkout https://github.com/google-research/harness2.git "$LAB/up"
git -C "$LAB/up" checkout --detach 6868817518876de8fd170c6a8354daca273b6191
python3 scripts/build_pages.py
python3.12 -IB tools/blog_lab/run.py --upstream "$LAB/up" --output "$LAB/run"
VAS_LAB_REPORT="$LAB/run/report.json" python3 -B -m unittest discover -s tools/blog_lab
cat "$LAB/run/candidate.diff"
```

Mỗi lần chạy cần đường dẫn đầu ra mới ngoài repo. Runner xóa biến môi trường và chặn kết nối socket cùng tiến trình con thông dụng bằng audit hook khi chạy engine. Đây chỉ là biện pháp phòng ngừa trong Python. Chỉ dùng kho mã tin cậy.

## Mốc so sánh

[results.json](results.json) ghi kết quả trên VAS 7ae2fd8f với 28 lượt thực thi mô phỏng. Cả hai chế độ phát hiện 24/30 lỗi, so với 6/30 của checker riêng. Cả ba chấp nhận 3/3 cặp sạch và bỏ sót cả 6 ca thiếu og:title. Bản diff lấy từ agg. Test mặc định đọc mốc này, biến VAS_LAB_REPORT chuyển sang kiểm tra báo cáo mới. Nếu checker thay đổi, xem lại từng ca trước khi đổi mốc.

Các bài cùng khuôn HTML và ba kiểm tra được lập trình trước. Kết quả chỉ đo lựa chọn quy tắc trên lỗi tổng hợp. Chưa đo khả năng agent làm theo checklist, chất lượng viết, thứ hạng Google hay toàn bộ pipeline xuất bản. Không tự áp dụng diff vào skill.
