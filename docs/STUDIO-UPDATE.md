# FX Studio trên Windows · 26/12/2026

> Tài liệu của bản trước. Xem [hướng dẫn mới](HUONG-DAN-STUDIO.md) và [kết quả thử trên Windows](HUONG-DAN-STUDIO.md#test).

## Mở Studio

- Chạy **START-STUDIO.bat** và truy cập http://127.0.0.1:8765. Đóng bằng Ctrl+C trong cửa sổ máy chủ. Nếu đã có phiên mở, dùng lại phiên đó.
- Để tạo tài nguyên AI trên máy này, chạy thêm **START-COMFY.bat**. Chờ ComfyUI sẵn sàng, sau đó chọn **Trạng thái engine → Kiểm tra lại**. Batch dùng môi trường Conda fx-comfy của người dùng, chỉ nghe ở 127.0.0.1:8188, chạy CPU ngoại tuyến và tắt node tùy chỉnh. Nếu đã chạy ComfyUI riêng thì không mở thêm. Dùng cấu hình riêng cho workflow cần node tùy chỉnh.
- **DOCTOR.bat** kiểm tra kết nối. **SELF-TEST.bat** chạy bộ kiểm thử offline và 9 bài hồi quy trong thư mục tạm. FFmpeg được tìm theo đường dẫn tương đối từ Studio. Giữ nhánh FFmpeg và FX-Designer-Studio-2.0 cùng cấp.

## Thiết kế và xuất

Studio mở ở VFX Designer với mẫu Vòng lửa. Chọn một trong tám mẫu nhanh hoặc tự đặt hiệu ứng, màu, cường độ và seed. Mẫu Vòng lửa chỉ dùng cho ảnh VFX tĩnh. Khung xem trước dùng tối đa 512 px. Khi lấy màu từ ảnh hoặc bật Codex, kết quả có thể thay đổi sau khi tạo. Dùng các nút phía trên để bật lưới, đổi nền hoặc phóng to. Esc thoát khung lớn. Sau khi tạo, bấm hình thu nhỏ để xem, bấm tên để tải. Tab Thiết kế đưa bạn về mẫu.

- Combo giới hạn 512 px và 12 khung mỗi nhịp. Các nhịp cuối tự giảm số khung để kết thúc trong timeline. Sprite trên 16 khung giới hạn 384 px. Với Music, giá trị nhập là số giây cho một trong bốn ô nhịp. Thông số đầu ra nằm trong trường effective của manifest cho tác vụ mới.
- Nếu tải lại trang khi đang tạo, Studio tiếp tục theo dõi mã tác vụ trong cùng tab. Nếu máy chủ đã dừng, mở Thư viện. Nút **Khôi phục** hiện với PNG chưa đóng gói có mã, tiền tố và metadata khớp workflow ở thư mục ComfyUI đã cấu hình. Studio tạo thư mục khác, giữ bản cũ và bỏ qua mục đã phục hồi. Tính năng này không tiếp tục tính toán AI hoặc tự phục hồi video, GLB hay âm thanh.
- **ZIP đầy đủ** giữ thông tin dự án và có thể chứa mô tả, metadata, log. **Chia sẻ** tải tệp ZIP về máy, không gửi cho người khác. Gói này loại cấu hình, log, file tham chiếu riêng, BLEND và GLB bên ngoài. Ảnh được mã hóa lại để loại metadata, FFmpeg chép luồng âm thanh và video không kèm metadata nguồn. Nội dung nhìn thấy hoặc nghe thấy vẫn còn. GLB thủ tục có thể kèm tên vật liệu và mesh.

## Workflow tùy chỉnh

Bộ lọc dựa trên node lưu đầu ra. Với node lưu tùy chỉnh, khai báo khóa workflow_modules trong config.json. Nếu bản SD 1.x hoặc SDXL dùng tên khác quy ước, bổ sung tên đúng như ComfyUI trả về vào sd_checkpoints. Ví dụ chỉ minh họa cho hai khóa tùy chọn, giữ nguyên các khóa cấu hình hiện có.

```json
{
  "workflow_modules": {"my-video.json": ["aivfx"]},
  "sd_checkpoints": ["my-approved-sdxl-model.safetensors"]
}
```

Các mã hỗ trợ là image, ai3d, aisfx và aivfx. Chỉ thêm checkpoint đã xác nhận tương thích. Bộ lọc không chứng minh model sẽ chạy đủ bộ nhớ. Máy hiện dùng CPU, nên thử ảnh nhỏ bằng SD 1.5 trước. Codex là tùy chọn, không bật nếu không muốn gửi mô tả hoặc ảnh.

## Kết quả kiểm tra

| Hạng mục | Kết quả |
|---|---|
| Bộ kiểm thử nguyên bản | Đạt 10 mô-đun offline, mẫu VFX, vật liệu, mô hình, GLB và WAV |
| 9 bài hồi quy | Đạt lọc workflow, hướng mặt khiên, thời lượng, OGG, khôi phục và chia sẻ, đối chiếu Vòng lửa |
| Tạo bằng HTTP | Combo có 4 OGG, SFX có 1 OGG, SFX Advanced 1 biến thể có cả WAV và OGG trong sfx-render/master. ZIP đầy đủ và chia sẻ đều qua CRC |
| ComfyUI tạm | API /api nhận 4 checkpoint, chọn đúng 2 model cho SD, thử được gửi ảnh local và đọc lịch sử |
| Chromium 160 | Chuyển 15 công cụ, mở ảnh khôi phục, tải ZIP chia sẻ, đổi kích thước, phát combo và GLB, tải lại khi tạo, mở đóng trình xem 3 lượt. Không còn canvas sau khi rời trình xem |
| Kích thước | 1440 × 900, 1366 × 768, 768 × 1024, 390 × 844 trên trình duyệt mô phỏng |
| Giới hạn | Chưa thử thiết bị di động vật lý, suy luận model mới, Blender render, tài khoản Codex hoặc chất lượng âm thanh bằng tai |

