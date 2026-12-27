# FX Designer Studio 2.0

**Tiếng Việt** · [English](docs/README.en.md)　|　[Sổ tay Studio & ComfyUI](docs/HUONG-DAN-STUDIO.md) · [Giấy phép MIT](docs/MIT.vi.md)

Tạo hiệu ứng, âm thanh và mô hình 3D cho game trên máy của bạn. Studio có **15 công cụ** trong một giao diện web cục bộ. Bạn có thể thử một vệt chém trong vài giây, rồi ghép chuyển động, âm thanh và camera thành một combo có thể chỉnh sửa.

![Bốn nhịp của combo mẫu gồm vòng tụ lực, hai vệt chém tím và tia sáng khi trúng đích](examples/demo-preview.png)

*Bốn hiệu ứng xuất từ Studio.* [Tải bộ combo mẫu](examples/demo-combo.zip) · [Xem thông số mẫu](examples/dark-combo.json) · [Đọc cách đưa vào game](docs/INTEGRATION.md)

## Bắt đầu trên Windows

**Cài một lần bằng `INSTALL-ALL.bat`. Những lần sau, mở `START-ALL.bat`.** Skill `fx-designer-studio` cho Codex đã nằm trong bộ cài đầy đủ. Bạn có thể sử dụng website khi chưa cài Codex.

| Chuẩn bị | Cần biết |
| --- | --- |
| Hệ điều hành | Windows 10/11 x64. Dùng thư mục có quyền ghi, đường dẫn ngắn như `D:\Studio-Tool`. |
| Ổ đĩa | Dành 65–80 GiB trống cho bản đầy đủ. Riêng tám tệp model chiếm khoảng 39,54 GiB. ROCm có thể cần thêm chỗ. |
| Kết nối | Cần Internet khi tải lần đầu. Bộ cài tự lấy Python riêng. Nếu chọn ZIP, máy không cần Git. |
| Phần cứng | Cập nhật driver của nhà sản xuất. Bộ cài thử PyTorch trên thiết bị thật và có thể chuyển sang CPU. Máy ít RAM hoặc VRAM nên thử ảnh nhỏ trước. |

### 1. Lấy mã nguồn

[Tải ZIP nhánh main](https://github.com/Nlamson04/Studio-Tool/archive/refs/heads/main.zip) và giải nén toàn bộ. Nếu đã cài Git, mở PowerShell ở thư mục muốn lưu dự án rồi chạy

```powershell
git clone https://github.com/Nlamson04/Studio-Tool.git
cd Studio-Tool
```

### 2. Cài đặt và mở Studio

1. Nhấp đúp [INSTALL-ALL.bat](INSTALL-ALL.bat) trong thư mục chứa README. Giữ máy thức khi tải. Chờ dòng **ĐÃ CÀI XONG** cùng tên thiết bị.
2. Nhấp đúp [START-ALL.bat](START-ALL.bat). Giữ hai cửa sổ máy chủ mở trong lúc làm việc.
3. Trình duyệt thường mở [Studio tại cổng 8765](http://127.0.0.1:8765). [ComfyUI tại cổng 8188](http://127.0.0.1:8188) xử lý AI. Nếu máy đã chạy phiên khác, dùng địa chỉ in trong cửa sổ vừa mở.
4. Bấm **Trạng thái engine → Kiểm tra lại**. Xem đường dẫn xuất và địa chỉ ComfyUI trước khi tạo. Kết thúc tác vụ rồi nhấn `Ctrl+C` trong từng cửa sổ máy chủ để dừng.

> **Máy yếu hoặc muốn tiết kiệm ổ đĩa?** Dùng `.\INSTALL-ALL.bat --no-models` ngay từ đầu để bỏ qua tám tệp model. Bạn vẫn có bộ công cụ, môi trường AI và skill. Chạy lại không kèm tham số để lấy model sau.

## Làm thử một combo kiếm băng

Mở **Combo Designer**. Chọn tông **Băng**, mô hình kiếm, kích thước **256 px**, **12** khung sprite, **24 fps**, thời lượng **2,4 giây** và seed **73**. Các giá trị này có trong [ví dụ Băng Nguyệt](examples/bang-nguyet.json).

1. **Duyệt chuyển động.** Bắt đầu với các tùy chọn render tắt. Tạo tài nguyên và xem bốn nhịp tụ lực, chém lần một, chém lần hai và va chạm. Mở `timeline.json` để xem thời điểm phát từng hiệu ứng.
2. **Duyệt hình và tiếng.** Bật **Ghép MP4 hiệu ứng và âm thanh**. FFmpeg tạo `combo.mp4`. Bật thêm **Lưu cảnh Blender** để video có mô hình chuyển động và **Render ảnh PNG** để lấy ảnh tĩnh. Tùy chọn **Xuất thêm OGG** tạo bản âm thanh nén.
3. **Đưa vào game.** Trong Thư viện, tải ZIP và mở `manifest.json`. Dùng `asset.glb` cho mô hình, các ảnh `*-sheet.png` cho sprite và WAV/OGG cho âm thanh. Dùng mốc giây trong timeline để phát hiệu ứng. Game của bạn xử lý va chạm và sát thương.

Số khung sprite là số ô trên ảnh ghép. Số khung video phụ thuộc thời lượng và FPS. Đổi riêng hai thông số này nếu muốn video mượt hơn mà vẫn giữ cùng một bộ sprite.

## Chọn công cụ

| Công cụ | Khi nào nên dùng | Đầu ra hoặc điều kiện |
| --- | --- | --- |
| VFX Designer | Thử màu và hình của vòng phép, vệt chém hoặc vụ nổ | PNG trong suốt, mặt nạ và tâm xoay |
| Sprite Designer | Tạo hiệu ứng động cho game 2D | Ảnh ghép nhiều khung, WebP động, thông tin khung và FPS |
| Texture Designer | Tạo bề mặt lặp hoặc xử lý ảnh tham chiếu | Ảnh màu và các bản đồ bề mặt |
| Material Designer | Chuẩn bị vật liệu cho shader | Normal, roughness, metallic, AO, ORM và các kênh tùy mẫu |
| Tạo ảnh | Vẽ từ mô tả hoặc biến đổi ảnh gốc | ComfyUI với SD 1.x, SDXL hoặc workflow tương thích |
| VFX & Video | Tạo hiệu ứng bằng AI hoặc làm ảnh chuyển động | Workflow SD hoặc Wan cùng model phù hợp |
| 3D Designer | Dựng nhanh đạo cụ theo mẫu | GLB, tùy chọn cảnh Blender và ảnh render |
| Animation | Thử chuyển động khớp cứng hoặc đạo cụ | GLB có keyframe, cần rig riêng cho biến dạng nhân vật |
| Cutscene | Duyệt đường camera và cảnh ngắn | GLB, tùy chọn BLEND, PNG và MP4 |
| Combo Designer | Đồng bộ hiệu ứng, chuyển động và âm thanh | Timeline, sprite, GLB, WAV, video tùy chọn |
| Ảnh sang 3D | Lấy hình khối từ ảnh vật thể | Hunyuan3D 2.1 tạo mesh, cần làm thêm vật liệu và rig |
| SFX Designer | Tạo âm thanh từ các lớp tổng hợp | WAV, từng lớp riêng và công thức JSON có thể sửa |
| SFX Advanced | Làm việc với dự án âm thanh nhiều lớp | Cần SFX Skill trong `engines/`, có tệp dự án và trang nghe thử nếu engine tạo |
| Music Designer | Tạo vòng nhạc nền theo mẫu | WAV có thể lặp |
| Tạo âm thanh | Tạo âm thanh theo mô tả | Workflow ComfyUI, Stable Audio Open và bộ mã hóa T5 |

**Mô tả và mẫu dựng sẵn.** Các công cụ theo mẫu dùng thông số, bảng màu và seed. Mô tả được lưu trong manifest khi không bật Codex planner. Muốn nội dung ảnh thay đổi theo câu chữ, chọn **Tạo ảnh**. Muốn dùng màu của ảnh gốc cho hiệu ứng, bật lấy màu tham chiếu.

## Thử AI với ComfyUI

Chọn **Tạo ảnh → SD 1.x / SDXL** rồi chọn `v1-5-pruned-emaonly.safetensors`. Thử ảnh 256 × 256 với 8 bước và mô tả `blue ice crystal, dark background, game icon`. Giữ seed cố định khi so sánh hai cấu hình. Tăng kích thước sau khi thử thành công. Với ảnh tham chiếu, denoise thấp thường giữ bố cục gốc tốt hơn.

Thư mục [workflows](workflows/README.md) có 10 đồ thị mẫu. Bộ cài đưa tám tệp vào các thư mục con của `engines/ComfyUI/models/`. Danh sách checkpoint chỉ hiện một phần trong số đó vì bộ mã hóa, VAE và model khuếch tán nằm ở nhóm khác.

| Nhóm | Tệp model chính | Mục đích |
| --- | --- | --- |
| Ảnh | SD 1.5 và SDXL Base | Tạo ảnh, biến đổi ảnh, thử hiệu ứng |
| Âm thanh | Stable Audio Open và T5 Base | Sinh âm thanh theo mô tả |
| 3D | Hunyuan3D 2.1 | Tạo hình khối từ ảnh |
| Video | Wan 2.2 TI2V 5B, UMT5 XXL và VAE | Tạo video từ chữ hoặc ảnh |

Xem [đường dẫn, dung lượng và SHA-256](installer/sources.json). Nếu nguồn tải yêu cầu quyền, dùng tài khoản được cấp quyền và đặt `HF_TOKEN` trong môi trường cá nhân. Giữ khóa truy cập ngoài mã nguồn. Khi dùng ComfyUI riêng, sửa `comfy_url` và `comfy_output_dir` trong `config.json` rồi mở máy chủ đó trước.

## Skill cho Codex

Bước 9 của bộ cài chép [hướng dẫn skill](skills/fx-designer-studio/SKILL.md) vào `%USERPROFILE%\.agents\skills\fx-designer-studio` và ghi đường dẫn của bản Studio hiện tại vào `studio-root.txt`. Mở một phiên Codex mới và thử yêu cầu sau.

> Dùng $fx-designer-studio để tạo một combo kiếm băng. Kiểm tra engine trước, dùng ví dụ Băng Nguyệt, đồng bộ hai nhát chém với âm thanh, xuất GLB, sprite, WAV và timeline. Báo rõ phần nào chưa kiểm tra được.

- Chạy lại cùng phiên bản và cùng đường dẫn sẽ giữ nguyên skill. Nếu skill khác, bản trước được sao lưu trong `%USERPROFILE%\.agents\backups\`.
- Mỗi tài khoản Windows có một đường dẫn đang dùng cho skill này. Khi muốn chuyển giữa hai bản clone, chạy [INSTALL-SKILL.bat](INSTALL-SKILL.bat) trong bản muốn dùng rồi mở phiên Codex mới.
- Bộ cài không cài ứng dụng Codex, đăng nhập tài khoản, bật planner hay thay đổi Blender MCP. Planner của website là tùy chọn riêng trong [cấu hình mẫu](config.example.json).
- Trên máy dùng chung, có thể bỏ qua bước ghi vào hồ sơ bằng `--no-skill`. Website vẫn hoạt động.

## Cài đặt nâng cao và cập nhật

Chạy từng lệnh PowerShell riêng trong thư mục Studio.

| Lệnh | Tác dụng |
| --- | --- |
| `.\INSTALL-ALL.bat --plan` | Xem card, thứ tự backend và dung lượng. Lần đầu có thể tải uv và Python. Không ghi skill. |
| `.\INSTALL-ALL.bat --no-models` | Cài cả skill và engine, bỏ qua tám model. |
| `.\INSTALL-ALL.bat --no-skill` | Cài Studio và model, giữ nguyên thư mục skill cá nhân. |
| `.\INSTALL-ALL.bat --backend cpu` | Ép dùng CPU. Các lựa chọn khác gồm `cu130`, `cu128`, `cu126`, `rocm` và `xpu`. |
| `.\INSTALL-ALL.bat --check` | Kiểm tra công cụ, hai môi trường Python, thiết bị, skill và SHA-256 model. Nếu đã bỏ qua thành phần nào, thêm lại cờ tương ứng. |
| `.\INSTALL-SKILL.bat` | Chỉ cập nhật skill. Dùng Python của Studio nếu đã có. |
| `.\START-STUDIO.bat` | Chỉ mở website. Có thể thêm `--port 8767`. |
| `.\DOCTOR.bat` và `.\SELF-TEST.bat` | Xem trạng thái và chạy bài kiểm tra ngoại tuyến. |

Bộ cài tự thử CUDA cho NVIDIA, ROCm trên một số máy AMD chạy Windows 11 và XPU cho Intel Arc. Nếu chế độ tự động không dùng được GPU, bộ cài có thể chuyển sang CPU. Ép một backend sẽ dừng khi backend đó lỗi. Kiểm tra kết quả trong `.runtime/device.json`. Dung lượng VRAM thực tế quyết định workflow nào có thể chạy.

**Cập nhật bằng Git.** Hoàn thành các tác vụ, dừng máy chủ, sao lưu `exports/` và `config.json`. Nếu bạn sửa mã, lưu lại thay đổi trước. Chạy `git pull --ff-only` rồi mở lại `INSTALL-ALL.bat` để kiểm tra phụ thuộc và cập nhật skill. Bộ cài giữ các thư mục engine đã tồn tại. Xem [phiên bản nguồn](docs/engine-versions.json) trước khi thay engine thủ công.

<details>
<summary>Cài tối thiểu và sử dụng dòng lệnh</summary>

Với Python 3.11 hoặc 3.12 sẵn có, dùng `INSTALL.bat` rồi `START-STUDIO.bat` cho các công cụ theo mẫu. Để lấy riêng mã nguồn SFX, dùng `FETCH-TOOLS.bat sfx-skill` với Git. Cách cài tối thiểu cần tự cấu hình Blender, FFmpeg và AI khi muốn dùng các tính năng đó.

```powershell
.\.venv\Scripts\python.exe -m studio.app --doctor
.\.venv\Scripts\python.exe -m studio.app --generate examples/dark-combo.json
.\.venv\Scripts\python.exe -m studio.app --generate examples/arcane-portal.json
.\.venv\Scripts\python.exe -m studio.app --generate examples/ice-audio.json
```

Dùng `--reference` kèm đường dẫn ảnh khi tạo tài nguyên. Để chỉnh âm thanh, sửa mức gain từ 0 đến 3 trong công thức rồi dùng `--audio-recipe` kèm đường dẫn JSON. Mỗi lần xuất tạo một thư mục mới.

Trên macOS hoặc Linux, có thể thử `python3 setup.py` và `./.venv/bin/python -m studio.app`. Lệnh `python3 setup.py --install-skill` chỉ cài skill. Hướng dẫn cài đầy đủ và các kết quả kiểm thử ở đây dành cho Windows x64.

</details>

## Khi gặp sự cố

| Hiện tượng | Cách xử lý |
| --- | --- |
| Tải bị ngắt hoặc báo `Setup incomplete` | Giữ tệp `.part` và chạy lại. Kiểm tra `.runtime/install.log`. Bộ cài có thể đổi nguồn FFmpeg và xác minh cùng mã băm. |
| Không thấy model hoặc thiếu node | Kiểm tra cổng ComfyUI, chọn đúng workflow, bấm **Kiểm tra lại**. Xác minh model bằng `--check`. |
| Thiếu bộ nhớ | Thử SD 1.5 với ảnh nhỏ, đóng các phiên AI thừa, giảm số khung video. Không phải máy nào cũng chạy được Wan hay Hunyuan. |
| Blender hoặc MP4 không xuất được | Kiểm tra `blender.log` trong thư mục kết quả và đường dẫn FFmpeg. Có thể đặt `blender_path` trong `config.json`. Giữ GLB để mở lại trong Blender. |
| Skill trỏ nhầm bản Studio | Chạy `INSTALL-SKILL.bat` từ bản đúng và mở phiên Codex mới. Tìm bản trước trong `.agents\backups` của tài khoản Windows. |
| Thiếu DLL trên Windows | Xem [hướng dẫn cài đặt](docs/CAI-DAT-MOT-LAN.md) và kiểm tra Microsoft Visual C++ x64. |

## Lưu trữ, chia sẻ và tích hợp

- Studio lắng nghe tại `127.0.0.1`. Dùng trên máy cá nhân và giữ máy chủ ngoài Internet công cộng. Chỉ chạy workflow và mã mở rộng từ nguồn bạn tin cậy.
- Mở **Thư viện** để xem lại lần xuất, tải file hoặc khôi phục ảnh PNG bị ngắt khi dữ liệu ComfyUI còn khớp. ZIP đầy đủ có thể chứa mô tả và nhật ký. Dùng **Chia sẻ** để tạo gói gọn hơn rồi kiểm tra trước khi gửi.
- Với Unity, Unreal, Godot hoặc Three.js, kiểm tra trục Y, đơn vị mét và quy ước normal map. Bản đồ ORM dùng R cho AO, G cho roughness và B cho metallic. Xem [hướng dẫn tích hợp](docs/INTEGRATION.md).
- Khi chuyển máy, clone mã nguồn mới. Các thư mục `.runtime/`, `.venv/`, `engines/`, `exports/` và `config.json` thuộc từng máy. Giữ tài nguyên cá nhân ở bản sao lưu riêng.

## Tài liệu và giấy phép

[Sổ tay 15 công cụ](docs/HUONG-DAN-STUDIO.md) · [Cài đặt chi tiết](docs/CAI-DAT-MOT-LAN.md) · [Workflow ComfyUI](workflows/README.md) · [Nguồn phụ thuộc](docs/SOURCES.md) · [Báo lỗi](https://github.com/Nlamson04/Studio-Tool/issues)

Đã thử tạo ảnh SD 1.5 trên CPU, render Blender 5.3.1 và ghép MP4 bằng FFmpeg trên Windows. Xác minh tệp model bằng SHA-256 chỉ cho biết tệp khớp với danh mục tải. Hãy chạy thử workflow trên thiết bị đích trước khi dùng cho dự án.

Mã nguồn Studio được phát hành theo [giấy phép MIT](LICENSE.md). Khi phân phối bản sao hoặc phần đáng kể của phần mềm, giữ thông báo bản quyền và nội dung cấp phép. Engine, model, âm thanh mẫu và tài nguyên tham chiếu có điều khoản riêng.

**[Đọc bản dịch MIT và ví dụ áp dụng](docs/MIT.vi.md)** · [English license guide](docs/MIT.en.md) · [English README](docs/README.en.md)
