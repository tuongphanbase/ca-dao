# Ca dao tục ngữ

Trang tra cứu ca dao, tục ngữ, đồng dao theo chủ đề, trò **đoán vế sau** chơi được
trên Kindle, và bot gửi một câu mỗi sáng qua email.

- Trang: https://tuongphanbase.github.io/ca-dao/
- Trò chơi: https://tuongphanbase.github.io/ca-dao/doan.html

## Dữ liệu

`data/cadao.json` có 152 câu, 13 chủ đề. Mỗi câu có `cau` (lời, xuống dòng bằng `\n`),
`ve_dau` (phần đầu cho trò đoán), `loai`, `chu_de`, `nghia` (lời giải thích ngắn của
người soạn, không phải lời gốc). Câu có nhiều bản khác nhau mang `di_ban: true` và
`ghi_chu` nói chỗ khác.

Nguồn: ca dao, tục ngữ dân gian, truyền miệng, không có tác giả, thuộc phạm vi công cộng.
Lời chép theo cách đọc phổ biến và **chưa đối chiếu từng câu với một sách in**, nên nếu thấy
chữ nào khác bản bạn biết, sửa trong `data/cadao.json` hoặc thêm `ghi_chu`.

Sửa dữ liệu xong thì chạy `python tools/build_data.py` để tạo lại `data.js`
(trang đọc `data.js` để chạy được cả trên Kindle và khi mở file trực tiếp).

## Bot email

`.github/workflows/send-ca-dao.yml` chạy vài lượt mỗi sáng; lượt đầu tiên từ 6:00 giờ
Việt Nam gửi email, các lượt sau trong ngày bỏ qua (`state/daily_done.json`).
Câu trong email là "Câu hôm nay" trên trang (cùng công thức trong `cadao.py` và `lib.js`).

Cần thêm 3 secrets ở **Settings → Secrets and variables → Actions**:

| Secret | Giá trị |
| --- | --- |
| `GMAIL_ADDRESS` | địa chỉ Gmail gửi |
| `GMAIL_APP_PASSWORD` | mật khẩu ứng dụng của Gmail đó |
| `CA_DAO_RECIPIENT` | người nhận, nhiều địa chỉ thì cách nhau bằng dấu phẩy |

Chưa có secrets thì workflow vẫn chạy xanh, chỉ cảnh báo là chưa gửi.

`botkit.py` là bản sao từ `tuongphanbase/emailer-dashboard`; đừng sửa tay, sửa bản gốc
rồi chạy `python tools/sync_botkit.py .. --add ca-dao` ở emailer-dashboard.

## Test

```
python -m unittest discover tests
node --test tests/lib.test.js
```
