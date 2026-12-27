# Cài toàn bộ FX Studio trên Windows 10/11 x64

**Chỉ chạy `INSTALL-ALL.bat` một lần trong thư mục vừa clone hoặc giải nén.** Giữ nguyên thư mục `installer`, `docs`, `skills`, các tệp .bat và mã nguồn. File .bat dùng các tệp này để cài đặt. Có thể clone bằng GitHub Desktop hoặc dùng Download ZIP trên GitHub.

## Máy mới

1. Chọn đường dẫn ngắn, ghi được, ví dụ `D:\Studio`. Nên để trống 65–80 GiB, nhiều hơn khi dùng ROCm. Giữ thêm chỗ trống trên ổ Windows cho bộ nhớ ảo và tệp tạm. Cần Internet và driver đồ họa chính thức. Không cần cài Git nếu tải ZIP, không cần Python hệ thống hoặc Conda. Nếu Windows thiếu DLL như MSVCP140, cài [Microsoft Visual C++ x64](https://aka.ms/vc14/vc_redist.x64.exe) rồi chạy lại.
2. Nhấp đúp **INSTALL-ALL.bat**. Cho phép tải hết các tệp và giữ máy thức. Trình cài lấy Python riêng bằng uv, kiểm tra SHA-256 của các gói, cài ứng dụng, kiểm tra thiết bị bằng PyTorch, chạy thử ComfyUI rồi lần lượt tải 8 tệp model. Bước 9/9 cài skill `fx-designer-studio` vào hồ sơ Windows hiện tại. Riêng model khoảng 39,54 GiB. Không có thao tác đăng nhập hay gửi nội dung của bạn lên Git.
3. Khi thấy **ĐÃ CÀI XONG**, đọc dòng tên card và backend. Chạy **START-ALL.bat** khi muốn sử dụng. Cổng mặc định là [8765 cho Studio](http://127.0.0.1:8765) và [8188 cho ComfyUI](http://127.0.0.1:8188). Nếu đã có bản khác đang chạy, đọc hai địa chỉ trong cửa sổ khởi động. Studio có thể chọn cổng tiếp theo như 8766 và 8189. Nếu ComfyUI chưa sẵn sàng, chờ địa chỉ ComfyUI vừa báo mở được rồi bấm **Trạng thái engine → Kiểm tra lại**. Không đóng hai cửa sổ máy chủ khi còn tác vụ.
4. Thử Tạo ảnh → SD 1.5 ở 256 px, 6 bước. Sau đó thử Combo Designer. Xem [sổ tay từng chức năng](HUONG-DAN-STUDIO.md). Không cần chạy INSTALL.bat, INSTALL-SKILL.bat, FETCH-TOOLS.bat hay cài lại mỗi lần sử dụng.

## Nội dung đã cài

- Studio trong `.venv`, Python và môi trường AI riêng ở `.runtime`. Tệp `.runtime/device.json` ghi thiết bị đã kiểm tra. FFmpeg, FFprobe, FFplay và Material Maker bản Windows nằm trong `.runtime`. Nếu có sẵn bản FFmpeg phù hợp đúng cấu trúc của Studio thì dùng lại. Blender 5.3.1 được dùng lại ở vị trí chuẩn của máy cũ hoặc tải bản ZIP vào `.runtime/blender`.
- Năm thư mục trong `engines` gồm ComfyUI, sfx-skill, music-skill, material-maker và MengTo-Skills theo các phiên bản đã lưu. Có kiểm tra SFX CLI. Các bộ skill ở dự án dùng cục bộ. Không thay đổi cấu hình tác nhân, cài plugin toàn máy, bộ âm thanh mẫu tùy chọn, VST hoặc đăng nhập Codex. Đây là các phần mở rộng không cần cho 15 công cụ của website.
- SD 1.5, SDXL, Hunyuan 3D 2.1, Stable Audio Open và T5, Wan 2.2 5B cùng UMT5 và VAE. Đường dẫn, kích thước và SHA-256 nằm ở [danh mục tải](../installer/sources.json). Quyền sử dụng từng model theo nguồn phát hành. Nếu kho yêu cầu quyền, hãy chấp nhận điều kiện của kho bằng tài khoản có quyền, đặt HF_TOKEN trong môi trường người dùng trước khi chạy. Không ghi token vào Git hay .bat.

## Skill Codex đã tích hợp

`INSTALL-ALL.bat` dùng Python riêng của Studio để cài [skill](../skills/fx-designer-studio/SKILL.md) trong `%USERPROFILE%\.agents\skills\fx-designer-studio`. Tệp `studio-root.txt` trỏ về thư mục Studio trên máy hiện tại. Mở phiên Codex mới để gọi `$fx-designer-studio`. Việc cài skill không cài ứng dụng Codex hay bật planner của website.

- Nếu hai tệp hướng dẫn và đường dẫn trùng khớp, lần chạy sau giữ nguyên bản đã cài.
- Khi cập nhật hoặc đổi bản clone, bộ cài sao lưu thư mục cũ vào `%USERPROFILE%\.agents\backups\fx-designer-studio-<thời điểm>`. Hãy lấy lại phần tùy chỉnh của bạn từ đó nếu cần.
- Chỉ cần chạy `INSTALL-SKILL.bat` khi muốn cài riêng, sửa skill hoặc trỏ Codex sang bản Studio khác. Lệnh này không tải model hay cài lại thư viện Python.
- Nếu máy hạn chế ghi vào hồ sơ, thêm `--no-skill` khi cài hoặc kiểm tra. Website vẫn dùng được.

## Card đồ họa

Trình cài đọc danh sách card của Windows và thông tin nvidia-smi khi có. Trên máy nhiều card, nó ưu tiên thử NVIDIA, sau đó AMD Radeon phù hợp trên Windows 11 và Intel Arc. Trong cùng hệ thiết bị, ưu tiên card hoạt động có nhiều bộ nhớ. Trình cài thử phép nhân ma trận thực tế và khởi động kiểm tra ComfyUI. Khi gặp lỗi, xem log để biết lý do trước khi dùng CPU. Blender chỉ thử GPU tương ứng ở phiên render nền do Studio tạo. Cấu hình cá nhân của Blender không bị ghi đè.

| Phần cứng | Backend dự kiến |
|---|---|
| NVIDIA | CUDA cu130, cu128 hoặc cu126 tùy driver và thế hệ |
| AMD Radeon RX 6000/7000/9000 và một số GPU Radeon mới | ROCm trên Windows 11, phụ thuộc mẫu GPU và driver hỗ trợ |
| Intel Arc | XPU nếu PyTorch kiểm tra thành công |
| Card không hỗ trợ hoặc thiếu driver | CPU. Radeon 610M trên máy thử dùng chế độ này |

Tự phát hiện card không đảm bảo đủ VRAM cho Wan hoặc Hunyuan. Bộ cài không nâng cấp driver, thay đổi quyền quản trị, tắt bảo mật hay chỉnh bộ nhớ ảo. Bộ nhớ dưới 6 GiB được áp dụng chế độ tiết kiệm VRAM cho ComfyUI khi chạy được trên GPU.

## Khi mở nhiều thư mục Studio

Chạy **START-ALL.bat** trong thư mục muốn sử dụng. Kiểm tra địa chỉ trên trình duyệt và đường dẫn xuất trong Trạng thái engine. Bộ khởi động chỉ mở lại website có cùng thư mục `exports`. Nó dò cổng Studio từ 8765 đến 8774 và ComfyUI từ 8188 đến 8197 trên máy cục bộ. Nếu đã đặt một địa chỉ ComfyUI riêng trong `config.json`, hãy tự mở máy chủ đó. Thay đổi cổng tự động không ghi đè cấu hình của bạn.

Mỗi phiên ComfyUI có thể nạp thêm một bộ model vào bộ nhớ. Trên máy ít RAM hoặc VRAM, hãy hoàn thành tác vụ và đóng phiên cũ trước khi chạy AI ở thư mục mới.

## Khi bị ngắt hoặc cần kiểm tra

Chạy lại **INSTALL-ALL.bat**. Trình cài giữ các model đã khớp SHA-256, tải tiếp từ file .part nếu máy chủ hỗ trợ Range và giữ nguyên file hoàn chỉnh sai mã để bạn kiểm tra. Nếu file hoàn chỉnh hỏng, di chuyển riêng nó sang tên khác trước khi chạy lại. Khi mất kết nối với nguồn FFmpeg, bộ cài thử luân phiên máy chủ Gyan và bản phát hành GitHub của Gyan, kiểm tra cùng một mã SHA-256 trước khi giải nén. Nếu thấy `Setup incomplete`, lần cài này chưa hoàn tất. Nhật ký tóm tắt ở `.runtime/install.log`. Lỗi chi tiết của pip nằm trong cửa sổ lệnh. Không di chuyển thư mục sau khi đã cài môi trường Python. Mỗi máy nên clone bản mã sạch.

Các lệnh PowerShell tùy chọn dưới đây dùng riêng từng dòng.

```powershell
.\INSTALL-ALL.bat --plan
.\INSTALL-ALL.bat --no-models
.\INSTALL-ALL.bat --no-skill
.\INSTALL-ALL.bat --check
.\INSTALL-ALL.bat --backend cpu
```

- **--plan** kiểm tra card và dung lượng trước khi cài. Lần đầu vẫn tải uv và Python để thực hiện kiểm tra.
- **--no-models** bỏ qua tải model. Có thể sao chép model riêng vào `engines/ComfyUI/models` theo mục 6 trong sổ tay rồi chạy lại bản đầy đủ để xác minh.
- **--no-skill** bỏ qua bước cài hoặc kiểm tra skill cá nhân. Có thể kết hợp với **--no-models**.
- **--check** kiểm tra tệp khởi động của các engine, FFmpeg, FFprobe, phiên bản Blender, tệp chạy Material Maker, phụ thuộc Python, thiết bị PyTorch, nội dung và đường dẫn skill, SHA-256 các model. Thêm `--no-models` nếu muốn bỏ qua việc đọc lại gần 40 GiB dữ liệu. Lệnh kiểm tra không tự cài thêm engine hoặc model.
- **--backend** cho phép chọn cpu, cu126, cu128, cu130, xpu hoặc rocm. Khi ép một backend, nếu không chạy được, trình cài sẽ báo lỗi. Bỏ tham số để quay về tự động. Nếu đã nâng cấp driver, chạy lại bộ cài ở chế độ tự động.

Khi đưa lên Git, giải nén gói mã nguồn sạch. Giữ cả `installer/`, `skills/`, `docs/engine-versions.json`, các batch và `.gitignore`. Không đưa `.runtime/`, `.venv/`, `engines/`, các model, cấu hình cá nhân hay thư mục xuất lên Git.
