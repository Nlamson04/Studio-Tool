# FX Designer Studio 2.0

**Máy Windows x64 mới** · Nhấp đúp [INSTALL-ALL.bat](INSTALL-ALL.bat) một lần để cài engine, FFmpeg, Blender, ComfyUI và 8 tệp model. Mở [START-ALL.bat](START-ALL.bat) để sử dụng. [Đọc hướng dẫn cài tự động](docs/CAI-DAT-MOT-LAN.md).

**[Bắt đầu tại đây · Sổ tay Studio và ComfyUI](docs/HUONG-DAN-STUDIO.md)** — 15 công cụ, bài thực hành Băng Nguyệt, chuyển máy, kết quả thử trên Windows và xử lý lỗi. Ưu tiên sổ tay này cho bản hiện tại.

**Bản cập nhật 26/12/2026** · [Giao diện mới, khởi động ComfyUI, khôi phục và chia sẻ](docs/STUDIO-UPDATE.md). Giao diện mở ở VFX Designer. Xem tài liệu cập nhật cho những thay đổi so với bản đóng gói ban đầu.

**Local Creative Toolkit — một thư mục dùng chung cho game, website và Codex.**

Đây là mã nguồn do trợ lý xây dựng, không phải bản sao sản phẩm thương mại của QuanTheBear. Studio cung cấp 10 module procedural có thể chạy offline sau khi cài Python/NumPy/Pillow và 5 module mở rộng (SFX upstream, Image AI, Image-to-3D, AI VFX/video, AI audio). Đây là bản phát triển có chức năng thực tế, không cam kết chất lượng AAA hay tự dựng mọi hình ảnh/nhân vật từ một ảnh. Xem [biên bản thử trên Windows](docs/HUONG-DAN-STUDIO.md#test) và [báo cáo ban đầu](docs/TEST-REPORT.md).

## 1. Cài bản tối thiểu thủ công nếu không dùng INSTALL-ALL.bat

1. Giải nén nguyên thư mục `FX-Designer-Studio` vào `D:\AI-Tools\FX-Designer-Studio` hoặc vị trí bất kỳ. Nếu có V1, giải nén thành thư mục mới trước, tránh ghi đè. Đừng di chuyển thư mục sau khi cài skill nếu chưa cập nhật đường dẫn.
2. Cài Python 3.11 hoặc 3.12 (hỗ trợ 3.10+) nếu chưa có. Cần Internet khi pip tải NumPy/Pillow. Chạy **INSTALL.bat**. Nó tạo `.venv` và `config.json`, không cài lại Blender/Codex, không sửa MCP.
3. Chạy **START-STUDIO.bat**, truy cập http://127.0.0.1:8765. Lần sau chỉ cần bước 3. Chọn **Combo Designer**, Generate để thử. Tắt bằng Ctrl+C trong cửa sổ server. Nếu port bận, chạy `START-STUDIO.bat --port 8767` từ terminal.
4. Chạy **DOCTOR.bat** để xem đường dẫn Blender, Codex, FFmpeg, SFX Skill, ComfyUI và danh sách checkpoint/workflow. **SELF-TEST.bat** kiểm tra các engine offline. Nếu muốn dùng trong Codex, chạy **INSTALL-SKILL.bat** (lưu backup của skill cùng tên cũ, nếu có) rồi mở phiên Codex mới.
5. Tùy chọn: chạy `FETCH-TOOLS.bat sfx-skill` từ terminal để tải SFX Skill chính thức. `FETCH-TOOLS.bat` không tham số tải các repo đã liệt kê trong setup.py (chỉ source; riêng SFX cài requirements và chạy doctor). Cần Git. Không tải checkpoint hay thư viện recording lớn. Các repo và commit được ghi ở `engines/sources.json`. Không tự cập nhật repo đã tồn tại.

Linux/macOS: `python3 setup.py`; `./.venv/bin/python -m studio.app`; `python3 setup.py --install-skill`. Dùng Blender đường dẫn đầy đủ nếu không tự nhận.

## 2. Chọn chế độ nào?

| Module | Đầu ra | Điều kiện / giới hạn |
|---|---|---|
| VFX Designer | PNG RGBA + mask, pivot JSON, 10 loại effect và 9 palette | Procedural, không đọc semantic prompt |
| SFX Designer | WAV stereo 48kHz 24-bit, 1–5 variants, 5 stems, recipe JSON, sample peak/RMS | DSP tự viết; không phải upstream; phải nghe thử |
| SFX Skill Advanced | Project schema `sound-effects/1`, masters, check/resolved JSON, audition HTML trong ZIP | Tải upstream; adapter CLI cần kiểm tra trên máy; không tự tải recordings |
| Sprite Designer | PNG sheet 4–24 frames, animated WebP, frame/FPS/pivot JSON | Procedural; kích thước frame tối đa 512 hoặc 384 theo số frame |
| Texture / Material | Albedo, height, normal, roughness, metallic, AO, ORM, emissive (lava) | 6 preset procedural và mirror ảnh tham chiếu; không khôi phục PBR vật lý bằng AI |
| 3D Designer | GLB mesh low-poly, nhiều phần/material, 8 mẫu | Chạy không cần Blender; Blender tùy chọn cho BLEND/render; không tự tạo geometry bất kỳ từ prompt |
| Animation | GLB keyframe, mannequin khớp cứng / chuyển động prop | Không có auto skin/retarget/rig production |
| Cutscene | GLB camera + animation; tùy chọn BLEND, PNG, MP4 | Blender và FFmpeg cho video; tối đa 4 s / 24 fps; có thể render chậm |
| Combo | 4 nhịp charge/slash/slash/impact, sheet, PNG, WAV, GLB keyframes và timeline JSON | Chọn ghép MP4 để duyệt hình và tiếng bằng FFmpeg. Nếu bật Blender, video kèm mô hình chuyển động |
| Music | Ambient WAV loop nguyên bản | Preset hợp âm, không phải sáng tác AI tùy ý |
| Image Designer | Text-to-image / image-to-image, ảnh output | ComfyUI đang chạy + SD1.x/SDXL checkpoint; model khác dùng custom workflow |
| AI Image to 3D | GLB từ ảnh tham chiếu | Có API template Hunyuan3D 2.1 shape; cần checkpoint và node tương thích; không tự texture hay rig |
| AI VFX / Video | PNG/WebP/MP4/WebM | Workflow API và model bên ngoài do bạn cài, không có sẵn model video |
| AI Audio Workflow | WAV/MP3/OGG/FLAC | Workflow/model âm thanh tương thích ComfyUI do bạn cấu hình |
| Asset Library | Xem preview, tải từng file/ZIP | Lưu cục bộ trong `exports/` |

`Prompt` của các module procedural chỉ là brief lưu trong manifest nếu không bật Codex planner. Để ảnh thực sự ảnh hưởng preset, bật lấy màu tham chiếu; để dùng ảnh làm texture, chọn material `reference`. Những cơ chế này khác với AI hiểu hình ảnh. Combo dùng 4 nhịp cố định; với combo tùy ý, dùng Codex chỉnh timeline, tạo animation/VFX/SFX riêng và ghép theo brief.

## 3. Tạo hình ảnh AI thực sự (ComfyUI)

Studio **không gói model AI**. Bạn cần biết loại GPU/VRAM trước khi chọn model. Model có giấy phép riêng, không mặc định miễn phí thương mại. Có thể dùng ComfyUI đã cài. Nếu chưa có, đọc [cài đặt chính thức](https://docs.comfy.org/installation) và [repo](https://github.com/Comfy-Org/ComfyUI). Windows có bản portable; chọn bản phù hợp GPU và driver. Source tải bằng FETCH-TOOLS không tự cài PyTorch hay chọn GPU. Không cài ComfyUI vào `.venv` của Studio.

- Mở ComfyUI ở `http://127.0.0.1:8188`. Đặt checkpoint SD1.x/SDXL hợp lệ vào `ComfyUI/models/checkpoints`. Dùng checkpoint `.safetensors` từ nguồn đáng tin và đúng license. Trong Studio chọn Image Designer, Refresh engine, chọn checkpoint, prompt/ảnh tham chiếu, kích thước 512 hoặc 1024, Generate. Built-in graph sử dụng các node cơ bản của SD. Nếu FLUX, SD3, model đặc biệt hay ControlNet, dùng workflow API riêng.
- `Image Designer` với ảnh tham chiếu dùng img2img và denoise (thấp giữ ảnh hơn, cao thay đổi nhiều hơn). Không đảm bảo giữ nguyên chủ thể. Ảnh upload được resize tối đa 2048 px.
- `AI Image to 3D`: chọn `hunyuan3d-2.1-shape.json` (đã có trong workflows), upload ảnh vật thể rõ nét, nền đơn giản. Tải checkpoint `hunyuan_3d_v2.1.safetensors` theo [hướng dẫn Hunyuan3D của ComfyUI](https://github.com/Comfy-Org/docs/blob/main/tutorials/3d/hunyuan3D-2.mdx) vào `models/checkpoints`. File khoảng 7.4 GB; mức RAM/VRAM cần thiết phụ thuộc phiên bản/model. Workflow native tạo **mesh chưa texture**; dùng Blender để retopology, UV, bake texture, rig. Mô hình Hunyuan có license riêng: [model card](https://huggingface.co/tencent/Hunyuan3D-2).
- Nếu ComfyUI không trả GLB qua `/view`, đặt `comfy_output_dir` đúng thư mục output của bản ComfyUI đang chạy trong `config.json`. Studio chỉ đọc file output dưới thư mục đó. Nếu API thay đổi, chạy workflow trong ComfyUI trước và export API JSON mới.
- Với AI VFX/video/audio, chọn workflow API tương ứng bạn cài. Đọc `workflows/README.md` để thêm placeholder. Không cài custom node lạ chưa review; chúng là chương trình Python có quyền của ComfyUI.

## 4. Sử dụng Blender đã có

Bạn đã cài Blender và Blender MCP cho Codex: **không cài lại, không thay đổi cấu hình kết nối**. Native GLB procedural chạy cả khi chưa tìm thấy Blender. Để Blender tạo scene/edit/render, mở `config.json`, ví dụ (chỉnh đúng phiên bản và đường dẫn):

```json
"blender_path": "D:/Apps/Blender/blender.exe"
```

Chạy DOCTOR hoặc Refresh engine. Chọn 3D Designer, Animation, Cutscene, Combo hoặc AI Image to 3D. Mở tùy chọn nâng cao, bật xuất scene.blend hoặc render. Studio gọi Blender headless với script tin cậy, tạo scene mới từ GLB; không tác động scene bạn đang mở. Nếu bật MP4, cần FFmpeg trên PATH. `blender.log` ghi lỗi; GLB gốc vẫn giữ nếu Blender thất bại. Đã kiểm tra với Blender 5.3.1 trên Windows. Xem mục 10 trong sổ tay để biết giới hạn của lần thử.

Đối với mô hình nhân vật chi tiết, rig/skinning, simulation, shader hay VFX 3D phức tạp, dùng Codex tương tác với Blender MCP đã kết nối. Agent cần tạo file mới, render ảnh để bạn duyệt, kiểm tra UV, normals, scale, mesh/material và export GLB. Giao diện Studio không điều khiển trực tiếp MCP đang mở; điều khiển được bằng Codex tương tác. Preview 3D trong website là renderer canvas nhẹ hỗ trợ mesh triangle/transform không nén, không thay thế Blender; không hiển thị đầy đủ texture, PBR, skinned animation, camera path hoặc các extension glTF.

## 5. Codex: sử dụng skill hoặc planner tùy chọn

Chạy INSTALL-SKILL.bat rồi mở phiên Codex mới. Skill được lưu ở `~/.agents/skills/fx-designer-studio`, có `studio-root.txt`. Có thể không cần cài global: đưa đường dẫn và yêu cầu đọc `AGENTS.md`, `skills/fx-designer-studio/SKILL.md`.

Prompt mẫu:

> Sử dụng $fx-designer-studio ở D:/AI-Tools/FX-Designer-Studio. Thiết kế combo Abyssal Execution: charge, 2 slash, impact; đồng bộ VFX, SFX, animation và camera. Đọc AGENTS.md, kiểm tra DOCTOR. Tận dụng Blender MCP đang có, SFX Skill nếu đã cài, ComfyUI nếu sẵn sàng. Tạo asset GLB, RGBA sprite, WAV và timeline. Preview từng phần, kiểm tra lỗi, không ghi đè dự án gốc, không tải model/recording hoặc dùng API trả phí khi chưa hỏi. Xuất ZIP và báo rõ những gì cần kiểm thử/nghe.

### Planner gọi trực tiếp từ website (tùy chọn)

Nếu có Codex CLI thực sự (`codex --version`), đăng nhập đã hoạt động, chỉnh `enable_codex_planner` thành `true` trong config.json, restart Studio, bật checkbox khi tạo preset. Planner chạy `codex exec` read-only trong thư mục tạm, bỏ user config/MCP của phiên này, chỉ nhận schema JSON cố định gồm style, kind, material, model và intensity; không chạy code Agent tạo ra. Khi bật, **brief và ảnh (nếu có) gửi tới dịch vụ Codex**, có thể dùng quota của tài khoản; không sao chép token/login. Không tương đương mô hình tạo ảnh hoặc agent toàn quyền. Chưa test trên máy Codex thực tế; nếu CLI không tương thích, bỏ bật và dùng Codex tương tác. Không bật tự động.

## 6. Tạo asset qua dòng lệnh (cho Agent)

Từ thư mục Studio trên Windows (PowerShell/CMD):

```powershell
.venv\Scripts\python.exe -m studio.app --doctor
.venv\Scripts\python.exe -m studio.app --generate examples/dark-combo.json
.venv\Scripts\python.exe -m studio.app --generate examples/arcane-portal.json
.venv\Scripts\python.exe -m studio.app --generate examples/ice-audio.json
```

`--reference C:/path/reference.png` tải ảnh từ local. Lấy `sfx-recipe.json`, sửa gains 0–3, sau đó `--audio-recipe path/to/sfx-recipe.json` để render bản mới. Dùng `studio/app.py:DEFAULT` cho schema thông số đầy đủ. Mỗi lần xuất thư mục mới dưới `exports/`. `examples/demo-combo.zip` là demo do engine tạo thật, không phải ảnh từ AI model. `examples/demo-preview.png` là ảnh tổng hợp bốn VFX.

## 7. Export cho game

- Unity/Unreal/Godot: nhập GLB bằng công cụ hỗ trợ glTF của engine; nhập PNG/Sprite và WAV; dùng `sprite.json` hoặc `*-sheet.png`/`*.json` để cắt grid; các texture normal là OpenGL +Y, đảo G khi pipeline DirectX yêu cầu. ORM R=AO, G=roughness, B=metallic. GLB là Y-up/meters.
- Web/Three.js: GLTFLoader, texture atlas, AnimationMixer và Web Audio API; timeline JSON dùng giây. Mỗi engine có thiết lập riêng, không tự cài package hay chép file vào game khác. Xem `docs/INTEGRATION.md`.
- `sfx-upstream`: sau khi ZIP tải về, giải nén và mở `sfx-render/audition.html` nếu upstream tạo; dùng lệnh upstream export engine khi cần. Không tự nhận định chất lượng âm thanh bằng chỉ số.

## 8. Bảo mật, lưu trữ và cập nhật

Server chỉ bind 127.0.0.1, kiểm tra Host và Origin cho POST. Đây là công cụ cá nhân local, không triển khai public Internet (không có authentication/multi-user). Dữ liệu lưu trong `exports/`, bao gồm prompt và reference chuẩn hóa; reference không nằm trong ZIP mặc định, nhưng manifest/prompt có thể chứa thông tin riêng tư. ComfyUI chạy local, song custom node có thể kết nối dịch vụ riêng. Chỉ dùng workflow từ nguồn đáng tin, không upload code/secret. Không mở file HTML của upstream không rõ nguồn từ server Studio; audition HTML được gói trong ZIP để mở local. Agent cần hỏi trước khi gửi tài nguyên ra ngoài.

Không có weights, Git repos, Blender binary, Codex binary, FFmpeg hay thư viện recording lớn trong ZIP. Cài các thành phần đó riêng theo nhu cầu. `FETCH-TOOLS.bat` tải source, không bảo đảm tương thích mọi upstream version; kiểm tra commit trong sources.json. Material Maker, MengTo và music-skill là công cụ tham khảo cho Agent, chưa phải API website tự động. Xem `docs/SOURCES.md` và license riêng từng công cụ.
