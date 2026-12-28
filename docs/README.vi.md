<p align="center">
  <a href="../README.md">English</a> &nbsp;·&nbsp; <strong>Tiếng Việt</strong>
</p>

<h1 align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/studio-cover.webp">
    <img src="assets/studio-cover.svg" width="100%" alt="FX Designer Studio 2.0">
  </picture>
</h1>

<p align="center">
  <a href="#ứng-dụng-thực-tế">Ứng&nbsp;dụng</a> &nbsp;|&nbsp; <a href="#bắt-đầu-nhanh">Bắt&nbsp;đầu&nbsp;nhanh</a> &nbsp;|&nbsp; <a href="#demo">Demo</a> &nbsp;|&nbsp; <a href="#tài-liệu">Tài&nbsp;liệu</a> &nbsp;|&nbsp; <a href="https://github.com/Nlamson04/Studio-Tool">⭐&nbsp;Star&nbsp;on&nbsp;GitHub</a> &nbsp;|&nbsp; <a href="https://github.com/Nlamson04/Studio-Tool/issues">Báo&nbsp;lỗi</a>
</p>

<p align="center">
  <strong>Tạo mô hình 3D, hiệu ứng và âm thanh cho website tương tác, game và phim ngắn.</strong>
</p>

<p align="center">
  <a href="../LICENSE.md"><img alt="MIT" src="https://img.shields.io/badge/license-MIT-298663?style=flat"></a>
  <a href="CAI-DAT-MOT-LAN.md"><img alt="Windows x64" src="https://img.shields.io/badge/Windows-x64-1967a5?style=flat"></a>
  <a href="SOURCES.md"><img alt="Blender" src="https://img.shields.io/badge/Blender-3D-c85b22?style=flat"></a>
  <a href="SOURCES.md"><img alt="FFmpeg" src="https://img.shields.io/badge/FFmpeg-media-24825c?style=flat"></a>
  <a href="../workflows/README.md"><img alt="ComfyUI" src="https://img.shields.io/badge/ComfyUI-AI-6053ae?style=flat"></a>
  <a href="../skills/fx-designer-studio/SKILL.md"><img alt="Codex Skill" src="https://img.shields.io/badge/Codex-Skill-326485?style=flat"></a>
  <a href="https://github.com/Nlamson04/Studio-Tool"><img alt="GitHub Stars" src="https://img.shields.io/github/stars/Nlamson04/Studio-Tool?style=flat&amp;logo=github&amp;label=Stars&amp;color=f59e0b"></a>
</p>

**Một cánh cổng, hai trải nghiệm.** Trên trang portfolio, người xem cuộn qua cánh cổng phát sáng để bước vào cảnh tiếp theo. Trong game, cánh cổng ấy bừng sáng và ngân lên khi nhân vật đến gần. Bạn chỉ cần xuất mô hình một lần từ [mẫu cổng 3D](../examples/arcane-portal.json), rồi lập trình cách cổng phản hồi trong từng dự án.

![Vệt chém băng, tám khung hình tụ lực, cổng trong trình xem 3D và hiệu ứng va chạm vàng](assets/studio-gallery.webp)

[Tạo lại bốn ví dụ trong ảnh](SHOWCASE.md) · [Thử đưa cánh cổng vào web hoặc game](#quy-trình-hỗ-trợ)

## Ứng dụng thực tế

FX Designer Studio tập hợp **15 công cụ** trong một giao diện web trên máy bạn. **10 công cụ chạy ngoại tuyến** sau khi cài đặt. Bạn có thể thử cổng 3D và combo kiếm trên máy không có GPU rời, đồng thời [tiết kiệm gần 40 GiB bằng cách bỏ qua bước tải model AI](#bắt-đầu-nhanh).

| Dự án | Cách dùng Studio |
| --- | --- |
| **Website 3D tương tác** | Xuất mô hình GLB cho portfolio, trang giới thiệu hoặc trình xem sản phẩm. Dùng Three.js hay React Three Fiber để góc nhìn thay đổi khi người xem cuộn trang hoặc rê chuột. |
| **Game 2D và hiệu ứng giao diện** | Vẽ vòng phép, tia sét hoặc vệt chém. Phủ PNG trong suốt lên nút bấm, xem thử bằng WebP động hoặc đưa ảnh ghép nhiều khung (sprite sheet) và thông số phát vào game. |
| **Bề mặt và vật liệu** | Tạo bề mặt lặp từ mẫu hoặc ảnh tham chiếu. Điều chỉnh cách chiếc khiên bắt sáng bằng các bản đồ normal, roughness và metallic mà vẫn giữ nguyên số đa giác. |
| **Đạo cụ và chuyển động 3D** | Dựng thử kiếm, pha lê hoặc cánh cổng. Xem chuyển động theo các khung hình chính rồi mở GLB trong Blender để chỉnh hình khối hoặc tạo bộ xương cho nhân vật. |
| **Combo chiến đấu** | Căn nhịp tụ lực, hai lần chém và cú va chạm. Dùng [timeline mẫu](#demo) để phát hiệu ứng, âm thanh và rung camera đúng lúc trong Unity, Unreal hoặc Godot. |
| **Âm thanh và nhạc nền** | Phối tiếng vỡ và phần âm ngân của [cú va chạm băng](../examples/ice-audio.json), chỉnh âm lượng từng lớp hoặc tạo nhạc nền lặp. Xuất WAV hoặc dùng FFmpeg để nén sang OGG. |
| **Đoạn phim và video giới thiệu** | Thử đường đi của camera, render ảnh tĩnh trong Blender hoặc ghép chuyển động, hiệu ứng và âm thanh thành MP4. Kiểm tra nhịp chuyển động trước khi đưa vào game. |
| **Thử ý tưởng bằng AI** | Dùng ComfyUI với model phù hợp để tạo hoặc sửa ảnh, làm ảnh chuyển động, tạo âm thanh từ mô tả hoặc dựng hình khối 3D ban đầu từ ảnh. Xem [phạm vi đã kiểm thử](#tài-liệu). |

## Demo

**Hai giây, bốn nhịp.** Tụ lực ở 0,00 s, chém ở 0,50 s và 0,92 s, rồi va chạm ở **1,36 s**. Mở `timeline.json` để biết chính xác lúc nào cần phát từng sprite và âm thanh.

**[Tải ZIP mẫu · 3,64 MiB](https://raw.githubusercontent.com/Nlamson04/Studio-Tool/main/examples/demo-combo.zip)** · [Thông số mẫu](../examples/arcane-combo.json) · [Đưa vào game](INTEGRATION.md)

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/combo-ui.webp">
  <img width="100%" src="assets/combo-steps-vi.webp" alt="Combo Designer từ thiết lập 256 px, xem vòng tụ lực và sprite sheet đến timeline bốn nhịp và nút ZIP đầy đủ">
</picture>

Ảnh động không tiếng ghép từ [giao diện thật](assets/combo-ui.webp) và các tệp xuất. [Gói mẫu trong kho](../examples/demo-combo.zip) có 36 tệp, gồm `asset.glb` với clip `FX_Combo`, PNG, sprite sheet, WebP, WAV và JSON. [Xem bốn hiệu ứng trong ZIP](../examples/demo-preview.png).

Kiếm trong gói mẫu là mô hình ít đa giác để thử chuyển động. [Hình minh họa trên bìa](SHOWCASE.md) thể hiện ý tưởng mỹ thuật.

## Vì sao dùng Studio?

- **So sánh từng thay đổi.** Với hiệu ứng theo mẫu, giữ nguyên seed, đổi màu hoặc cường độ rồi xem hai phiên bản. Mỗi lần xuất có thư mục riêng và tệp `manifest.json` để tra lại thông số.
- **Dùng lại từng thành phần.** Giữ mô hình, thay vòng phép hoặc chỉnh riêng một lớp âm thanh. Lưu ZIP đầy đủ để chỉnh sửa. Nút **Chia sẻ** tạo gói gọn hơn, bỏ qua nhật ký và tệp manifest chứa mô tả.
- **Lặp lại quy trình.** Chạy mẫu JSON từ dòng lệnh hoặc nhờ [skill cho Codex](#codex-skill) tạo các biến thể và kiểm tra tệp xuất.

<details>
<summary><strong>Xem 15 công cụ, đầu ra và điều kiện sử dụng</strong></summary>

Mười công cụ dùng mẫu có sẵn trên máy, bốn công cụ kết nối ComfyUI và SFX Advanced dùng engine SFX Skill riêng.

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

GLB theo mẫu xuất trực tiếp. Dùng Blender để lưu cảnh BLEND hoặc render ảnh, FFmpeg để xuất OGG và ghép MP4. SFX Advanced dùng engine SFX riêng, khác với skill điều phối Studio trong Codex.

</details>

## Bắt đầu nhanh

**Cài một lần bằng `INSTALL-ALL.bat`. Những lần sau, mở `START-ALL.bat`.** Skill `fx-designer-studio` cho Codex đã nằm trong bộ cài đầy đủ. Bạn có thể sử dụng website khi chưa cài Codex.

> **Máy yếu hoặc muốn tiết kiệm ổ đĩa?** Dùng `.\INSTALL-ALL.bat --no-models` ngay từ đầu để bỏ qua tám tệp model. Bạn vẫn có bộ công cụ, môi trường AI và skill. Chạy lại không kèm tham số để lấy model sau.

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

1. Nhấp đúp [INSTALL-ALL.bat](../INSTALL-ALL.bat) trong thư mục gốc của dự án, cùng cấp với `setup.py`. Giữ máy thức khi tải. Chờ dòng **ĐÃ CÀI XONG** cùng tên thiết bị.
2. Nhấp đúp [START-ALL.bat](../START-ALL.bat). Giữ hai cửa sổ máy chủ mở trong lúc làm việc.
3. Trình duyệt thường mở Studio tại cổng 8765 (`http://127.0.0.1:8765`). ComfyUI tại cổng 8188 (`http://127.0.0.1:8188`) xử lý AI. Nếu máy đã chạy phiên khác, dùng địa chỉ in trong cửa sổ vừa mở.
4. Bấm **Trạng thái engine → Kiểm tra lại**. Xem đường dẫn xuất và địa chỉ ComfyUI trước khi tạo. Kết thúc tác vụ rồi nhấn `Ctrl+C` trong từng cửa sổ máy chủ để dừng.

### 3. Xuất combo đầu tiên

Trong **Combo Designer**, chọn **Kiếm** và **Huyền thuật**. Đặt **256 px**, **8 khung**, **24 FPS**, **2 giây**, cường độ **85%**, seed **42**. Tắt các tùy chọn nâng cao. Bấm **Tạo tài nguyên → Phát combo → ZIP đầy đủ**. Kiểm tra tệp `timeline.json` trong gói vừa tải. Mỗi sprite chạy 8/24 giây, cả chuỗi dài 2 giây.

Bạn cũng có thể dùng PowerShell trong thư mục Studio sau khi cài. Chạy từng lệnh riêng.

```powershell
.\.venv\Scripts\python.exe -m studio.app --generate examples/arcane-combo.json
.\DOCTOR.bat
.\SELF-TEST.bat
```

[DOCTOR.bat](../DOCTOR.bat) kiểm tra môi trường. [SELF-TEST.bat](../SELF-TEST.bat) chạy kiểm thử nhanh và bộ kiểm thử ngoại tuyến. Chúng không xác nhận GPU đủ VRAM để chạy từng model.

<details>
<summary><strong>Cờ cài đặt, chọn GPU, kiểm tra và cập nhật</strong></summary>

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

**Cập nhật bằng Git.** Hoàn thành các tác vụ, dừng máy chủ, sao lưu `exports/` và `config.json`. Nếu bạn sửa mã, lưu lại thay đổi trước. Chạy `git pull --ff-only` rồi mở lại `INSTALL-ALL.bat` để kiểm tra phụ thuộc và cập nhật skill. Bộ cài giữ các thư mục engine đã tồn tại. Xem [phiên bản nguồn](engine-versions.json) trước khi thay engine thủ công.

</details>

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

## Quy trình hỗ trợ

### Một cánh cổng cho cả web và game

1. **Xuất mô hình.** Trong **3D Designer**, chọn **Cổng**, **Huyền thuật**, 512 px và seed 8. Bấm **Tạo tài nguyên**. Đây là thông số trong [mẫu cổng 3D](../examples/arcane-portal.json). Mở thư mục kết quả và tìm `asset.glb`.
2. **Trên web**, dùng `GLTFLoader` của Three.js để tải GLB. Cho camera tiến gần cổng theo quãng đường cuộn trang. Thử trên điện thoại để kiểm tra thời gian tải và độ mượt khi đi qua cổng.
3. **Trong game**, nhập lại chính tệp GLB đó. Dùng **Sprite Designer** tạo vòng sáng và **SFX Designer** tạo tiếng ngân. Trong game engine, đặt vùng kích hoạt để phát cả hai khi nhân vật bước vào.

Mẫu cổng tạo mô hình tĩnh. Bạn có thể dùng **Animation** để tạo chuyển động theo khung hình chính hoặc điều khiển chuyển động và tương tác bằng mã trong dự án.

### Tạo combo cho game

Dùng [combo Huyền thuật](../examples/arcane-combo.json) để khớp thông số và mốc thời gian của ZIP. [Combo Bóng tối](../examples/dark-combo.json) là biến thể 3,2 giây.

<details>
<summary><strong>Kiếm Băng Nguyệt · Blender, FFmpeg và xuất video</strong></summary>

Mở **Combo Designer**. Chọn tông **Băng**, mô hình kiếm, kích thước **256 px**, **12** khung sprite, **24 fps**, thời lượng **2,4 giây** và seed **73**. Các giá trị này có trong [ví dụ Băng Nguyệt](../examples/bang-nguyet.json).

1. **Duyệt chuyển động.** Bắt đầu với các tùy chọn render tắt. Tạo tài nguyên và xem bốn nhịp tụ lực, chém lần một, chém lần hai và va chạm. Mở `timeline.json` để xem thời điểm phát từng hiệu ứng.
2. **Duyệt hình và tiếng.** Bật **Ghép MP4 hiệu ứng và âm thanh**. FFmpeg tạo `combo.mp4`. Bật thêm **Lưu cảnh Blender** để video có mô hình chuyển động và **Render ảnh PNG** để lấy ảnh tĩnh. Tùy chọn **Xuất thêm OGG** tạo bản âm thanh nén.
3. **Đưa vào game.** Trong Thư viện, tải ZIP và mở `manifest.json`. Dùng `asset.glb` cho mô hình, các ảnh `*-sheet.png` cho sprite và WAV/OGG cho âm thanh. Dùng mốc giây trong timeline để phát hiệu ứng. Game của bạn xử lý va chạm và sát thương.

Số khung sprite là số ô trên ảnh ghép. Số khung video phụ thuộc thời lượng và FPS. Đổi riêng hai thông số này nếu muốn video mượt hơn mà vẫn giữ cùng một bộ sprite.

Chạy trực tiếp tệp mẫu sẽ yêu cầu render PNG và xuất OGG. Cần Blender và FFmpeg cho hai tùy chọn đó.

</details>

<details>
<summary><strong>AI tùy chọn · ảnh, video, mesh và âm thanh với ComfyUI</strong></summary>

Chọn **Tạo ảnh → SD 1.x / SDXL** rồi chọn `v1-5-pruned-emaonly.safetensors`. Thử ảnh 256 × 256 với 8 bước và mô tả `blue ice crystal, dark background, game icon`. Giữ seed cố định khi so sánh hai cấu hình. Tăng kích thước sau khi thử thành công. Với ảnh tham chiếu, denoise thấp thường giữ bố cục gốc tốt hơn.

Thư mục [workflows](../workflows/README.md) có 10 đồ thị mẫu. Bộ cài đưa tám tệp vào các thư mục con của `engines/ComfyUI/models/`. Danh sách checkpoint chỉ hiện một phần trong số đó vì bộ mã hóa, VAE và model khuếch tán nằm ở nhóm khác.

| Nhóm | Tệp model chính | Mục đích |
| --- | --- | --- |
| Ảnh | SD 1.5 và SDXL Base | Tạo ảnh, biến đổi ảnh, thử hiệu ứng |
| Âm thanh | Stable Audio Open và T5 Base | Sinh âm thanh theo mô tả |
| 3D | Hunyuan3D 2.1 | Tạo hình khối từ ảnh |
| Video | Wan 2.2 TI2V 5B, UMT5 XXL và VAE | Tạo video từ chữ hoặc ảnh |

Xem [đường dẫn, dung lượng và SHA-256](../installer/sources.json). Nếu nguồn tải yêu cầu quyền, dùng tài khoản được cấp quyền và đặt `HF_TOKEN` trong môi trường cá nhân. Giữ khóa truy cập ngoài mã nguồn. Khi dùng ComfyUI riêng, sửa `comfy_url` và `comfy_output_dir` trong `config.json` rồi mở máy chủ đó trước.

</details>

<details>
<summary><strong>Thư viện, chia sẻ và tích hợp game</strong></summary>

- Studio lắng nghe tại `127.0.0.1`. Dùng trên máy cá nhân và giữ máy chủ ngoài Internet công cộng. Chỉ chạy workflow và mã mở rộng từ nguồn bạn tin cậy.
- Mở **Thư viện** để xem lại lần xuất, tải file hoặc khôi phục ảnh PNG bị ngắt khi dữ liệu ComfyUI còn khớp. ZIP đầy đủ có thể chứa mô tả và nhật ký. Dùng **Chia sẻ** để tạo gói gọn hơn rồi kiểm tra trước khi gửi.
- Với Unity, Unreal, Godot hoặc Three.js, kiểm tra trục Y, đơn vị mét và quy ước normal map. Bản đồ ORM dùng R cho AO, G cho roughness và B cho metallic. Xem [hướng dẫn tích hợp](INTEGRATION.md).
- Khi chuyển máy, clone mã nguồn mới. Các thư mục `.runtime/`, `.venv/`, `engines/`, `exports/` và `config.json` thuộc từng máy. Giữ tài nguyên cá nhân ở bản sao lưu riêng.

</details>

## Codex Skill

Bước 9 của bộ cài chép [hướng dẫn skill](../skills/fx-designer-studio/SKILL.md) vào `%USERPROFILE%\.agents\skills\fx-designer-studio` và ghi đường dẫn của bản Studio hiện tại vào `studio-root.txt`. Mở một phiên Codex mới và thử yêu cầu sau.

> Dùng $fx-designer-studio để tạo một combo kiếm băng. Kiểm tra engine trước, dùng ví dụ Băng Nguyệt, đồng bộ hai nhát chém với âm thanh, xuất GLB, sprite, WAV và timeline. Báo rõ phần nào chưa kiểm tra được.

- Chạy lại cùng phiên bản và cùng đường dẫn sẽ giữ nguyên skill. Nếu skill khác, bản trước được sao lưu trong `%USERPROFILE%\.agents\backups\`.
- Mỗi tài khoản Windows có một đường dẫn đang dùng cho skill này. Khi muốn chuyển giữa hai bản clone, chạy [INSTALL-SKILL.bat](../INSTALL-SKILL.bat) trong bản muốn dùng rồi mở phiên Codex mới.
- Bộ cài không cài ứng dụng Codex, đăng nhập tài khoản, bật planner hay thay đổi Blender MCP. Planner của website là tùy chọn riêng trong [cấu hình mẫu](../config.example.json).
- Trên máy dùng chung, có thể bỏ qua bước ghi vào hồ sơ bằng `--no-skill`. Website vẫn hoạt động.

## Tài liệu

- [Sổ tay 15 công cụ và ComfyUI](HUONG-DAN-STUDIO.md) · [Cài đặt một lần](CAI-DAT-MOT-LAN.md) · [Cấu hình mẫu](../config.example.json)
- [Đưa tài nguyên vào game](INTEGRATION.md) · [Workflow AI](../workflows/README.md) · [Nguồn và giấy phép phụ thuộc](SOURCES.md)
- [Ảnh và demo](SHOWCASE.md) · [Biên bản thử trên Windows](HUONG-DAN-STUDIO.md#test) · [Ghi chú kiểm thử bản cũ](TEST-REPORT.md)

**Phạm vi kiểm thử.** Đã thử combo mẫu và các bài kiểm tra ngoại tuyến trên Windows. Biên bản trước ghi nhận SD 1.5 trên CPU, Stable Audio Open, Blender 5.3.1 và FFmpeg. Lần thử Hunyuan3D 2.1 dừng trước khi có GLB. Chưa xác nhận suy luận SDXL, Wan hoặc hiệu năng trên mọi GPU. SHA-256 chỉ xác nhận tệp đã tải khớp danh mục.

## Khắc phục sự cố

| Hiện tượng | Cách xử lý |
| --- | --- |
| Tải bị ngắt hoặc báo `Setup incomplete` | Giữ tệp `.part` và chạy lại. Kiểm tra `.runtime/install.log`. Bộ cài có thể đổi nguồn FFmpeg và xác minh cùng mã băm. |
| Không thấy model hoặc thiếu node | Kiểm tra cổng ComfyUI, chọn đúng workflow, bấm **Kiểm tra lại**. Xác minh model bằng `--check`. |
| Thiếu bộ nhớ | Thử SD 1.5 với ảnh nhỏ, đóng các phiên AI thừa, giảm số khung video. Không phải máy nào cũng chạy được Wan hay Hunyuan. |
| Blender hoặc MP4 không xuất được | Kiểm tra `blender.log` trong thư mục kết quả và đường dẫn FFmpeg. Có thể đặt `blender_path` trong `config.json`. Giữ GLB để mở lại trong Blender. |
| Skill trỏ nhầm bản Studio | Chạy `INSTALL-SKILL.bat` từ bản đúng và mở phiên Codex mới. Tìm bản trước trong `.agents\backups` của tài khoản Windows. |
| Thiếu DLL trên Windows | Xem [hướng dẫn cài đặt](CAI-DAT-MOT-LAN.md) và kiểm tra Microsoft Visual C++ x64. |

## Đóng góp và hỗ trợ

- [Báo lỗi hoặc đề xuất tính năng](https://github.com/Nlamson04/Studio-Tool/issues). Nêu công cụ, phiên bản Windows, GPU và VRAM, preset, seed, bước tái hiện, kết quả mong đợi và kết quả thực tế. Xóa token và đường dẫn cá nhân khỏi nhật ký và ảnh chụp.
- Muốn đóng góp mã, hãy tạo nhánh từ bản fork, chạy `SELF-TEST.bat` và gửi pull request kèm ví dụ nhỏ. Chỉ gửi tài nguyên có quyền chia sẻ. Không đính kèm model, `config.json` hoặc thư mục môi trường.
- [Liên hệ tác giả trên GitHub](https://github.com/Nlamson04).

[Nếu Studio hữu ích với bạn, hãy cân nhắc tặng dự án một ⭐ trên GitHub nhé!](https://github.com/Nlamson04/Studio-Tool)

## Giấy phép

Mã nguồn Studio được phát hành theo [giấy phép MIT](../LICENSE.md). Khi phân phối bản sao hoặc phần đáng kể của phần mềm, giữ thông báo bản quyền và nội dung cấp phép. Engine, model, âm thanh mẫu và tài nguyên tham chiếu có điều khoản riêng. Kiểm tra quyền sử dụng và phân phối đầu ra theo model, dữ liệu đầu vào và tài nguyên bên thứ ba đã dùng.

**[Đọc bản dịch MIT và ví dụ áp dụng](MIT.vi.md)** · [English license guide](MIT.en.md) · [English README](../README.md)
