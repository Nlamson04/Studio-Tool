# Cài toàn bộ FX Studio trên Windows 10/11 x64

**Chỉ chạy `INSTALL-ALL.bat` một lần trong thư mục vừa clone hoặc giải nén.** Giữ nguyên thư mục `installer`, `docs`, các tệp .bat và mã nguồn. File .bat dùng các tệp này để cài đặt. Có thể clone bằng GitHub Desktop hoặc dùng Download ZIP trên GitHub.

## Máy mới

1. Chọn đường dẫn ngắn, ghi được, ví dụ `D:\Studio`. Nên để trống 65–80 GiB, nhiều hơn khi dùng ROCm. Giữ thêm chỗ trống trên ổ Windows cho bộ nhớ ảo và tệp tạm. Cần Internet và driver đồ họa chính thức. Không cần cài Git nếu tải ZIP, không cần Python hệ thống hoặc Conda. Nếu Windows thiếu DLL như MSVCP140, cài [Microsoft Visual C++ x64](https://aka.ms/vc14/vc_redist.x64.exe) rồi chạy lại.
2. Nhấp đúp **INSTALL-ALL.bat**. Cho phép tải hết các tệp và giữ máy thức. Trình cài lấy Python riêng bằng uv, kiểm tra SHA-256 của các gói, cài ứng dụng, kiểm tra thiết bị bằng PyTorch, chạy thử ComfyUI rồi lần lượt tải 8 tệp model. Riêng model khoảng 39,54 GiB. Không có thao tác đăng nhập hay gửi nội dung của bạn lên Git.
3. Khi thấy **ĐÃ CÀI XONG**, đọc dòng tên card và backend. Chạy **START-ALL.bat** khi muốn sử dụng. Nó mở ComfyUI và website ở [8765](http://127.0.0.1:8765). Nếu ComfyUI chưa sẵn sàng, chờ [8188](http://127.0.0.1:8188) mở được rồi bấm **Trạng thái engine → Kiểm tra lại**. Không đóng hai cửa sổ máy chủ khi còn tác vụ.
4. Thử Tạo ảnh → SD 1.5 ở 256 px, 6 bước. Sau đó thử Combo Designer. Xem [sổ tay từng chức năng](HUONG-DAN-STUDIO.md). Không cần chạy INSTALL.bat, FETCH-TOOLS.bat hay cài lại mỗi lần sử dụng.

## Nội dung đã cài

- Studio trong `.venv`, Python và môi trường AI riêng ở `.runtime`. Tệp `.runtime/device.json` ghi thiết bị đã kiểm tra. FFmpeg, FFprobe, FFplay và Material Maker bản Windows nằm trong `.runtime`. Nếu có sẵn bản FFmpeg phù hợp đúng cấu trúc của Studio thì dùng lại. Blender 5.3.1 được dùng lại ở vị trí chuẩn của máy cũ hoặc tải bản ZIP vào `.runtime/blender`.
- Năm thư mục trong `engines` gồm ComfyUI, sfx-skill, music-skill, material-maker và MengTo-Skills theo các phiên bản đã lưu. Có kiểm tra SFX CLI. Các bộ skill ở dự án dùng cục bộ. Không thay đổi cấu hình tác nhân, cài plugin toàn máy, bộ âm thanh mẫu tùy chọn, VST hoặc đăng nhập Codex. Đây là các phần mở rộng không cần cho 15 công cụ của website.
- SD 1.5, SDXL, Hunyuan 3D 2.1, Stable Audio Open và T5, Wan 2.2 5B cùng UMT5 và VAE. Đường dẫn, kích thước và SHA-256 nằm ở [danh mục tải](../installer/sources.json). Quyền sử dụng từng model theo nguồn phát hành. Nếu kho yêu cầu quyền, hãy chấp nhận điều kiện của kho bằng tài khoản có quyền, đặt HF_TOKEN trong môi trường người dùng trước khi chạy. Không ghi token vào Git hay .bat.

## Card đồ họa

Trình cài đọc danh sách card của Windows và thông tin nvidia-smi khi có. Trên máy nhiều card, nó ưu tiên thử NVIDIA, sau đó AMD Radeon phù hợp trên Windows 11 và Intel Arc. Trong cùng hệ thiết bị, ưu tiên card hoạt động có nhiều bộ nhớ. Trình cài thử phép nhân ma trận thực tế và khởi động kiểm tra ComfyUI. Khi gặp lỗi, xem log để biết lý do trước khi dùng CPU. Blender chỉ thử GPU tương ứng ở phiên render nền do Studio tạo. Cấu hình cá nhân của Blender không bị ghi đè.

| Phần cứng | Backend dự kiến |
|---|---|
| NVIDIA | CUDA cu130, cu128 hoặc cu126 tùy driver và thế hệ |
| AMD Radeon RX 6000/7000/9000 và một số GPU Radeon mới | ROCm trên Windows 11, phụ thuộc mẫu GPU và driver hỗ trợ |
| Intel Arc | XPU nếu PyTorch kiểm tra thành công |
| Card không hỗ trợ hoặc thiếu driver | CPU. Radeon 610M trên máy thử dùng chế độ này |

Tự phát hiện card không đảm bảo đủ VRAM cho Wan hoặc Hunyuan. Bộ cài không nâng cấp driver, thay đổi quyền quản trị, tắt bảo mật hay chỉnh bộ nhớ ảo. Bộ nhớ dưới 6 GiB được áp dụng chế độ tiết kiệm VRAM cho ComfyUI khi chạy được trên GPU.

## Khi bị ngắt hoặc cần kiểm tra

Chạy lại **INSTALL-ALL.bat**. Trình cài giữ các model đã khớp SHA-256, tải tiếp từ file .part nếu máy chủ hỗ trợ Range và giữ nguyên file hoàn chỉnh sai mã để bạn kiểm tra. Nếu file hoàn chỉnh hỏng, di chuyển riêng nó sang tên khác trước khi chạy lại. Nhật ký tóm tắt ở `.runtime/install.log`. Lỗi chi tiết của pip nằm trong cửa sổ lệnh. Không di chuyển thư mục sau khi đã cài môi trường Python. Mỗi máy nên clone bản mã sạch.

Các lệnh PowerShell tùy chọn dưới đây dùng riêng từng dòng.

```powershell
.\INSTALL-ALL.bat --plan
.\INSTALL-ALL.bat --no-models
.\INSTALL-ALL.bat --check
.\INSTALL-ALL.bat --backend cpu
```

- **--plan** kiểm tra card và dung lượng trước khi cài. Lần đầu vẫn tải uv và Python để thực hiện kiểm tra.
- **--no-models** bỏ qua tải model. Có thể sao chép model riêng vào `engines/ComfyUI/models` theo mục 6 trong sổ tay rồi chạy lại bản đầy đủ để xác minh.
- **--check** kiểm tra các tệp engine, thiết bị và SHA-256 model sau khi cài.
- **--backend** cho phép chọn cpu, cu126, cu128, cu130, xpu hoặc rocm. Khi ép một backend, nếu không chạy được, trình cài sẽ báo lỗi. Bỏ tham số để quay về tự động. Nếu đã nâng cấp driver, chạy lại bộ cài ở chế độ tự động.

Khi đưa lên Git, giải nén gói mã nguồn sạch. Giữ cả `installer/`, `docs/engine-versions.json`, các batch và `.gitignore`. Không đưa `.runtime/`, `.venv/`, `engines/`, các model, cấu hình cá nhân hay thư mục xuất lên Git.
