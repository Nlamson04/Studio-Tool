# Kiểm thử FX Designer Studio 2.0

> Tài liệu của bản trước. Xem [hướng dẫn mới](HUONG-DAN-STUDIO.md) và [kết quả thử trên Windows](HUONG-DAN-STUDIO.md#test).

## Đã chạy thành công trong môi trường đóng gói (Linux, Python 3.13)

- `python -m tests.smoke`: cả 10 module offline VFX, SFX, texture, sprite, material, combo, music, 3D, animation, cutscene; toàn bộ 10 VFX, 8 mẫu mesh, 7 lựa chọn material (gồm reference mirror); kiểm tra PNG alpha và file decode, WAV PCM 48 kHz / 24-bit stereo, số frame, các chỉ số clipping/sample peak, deterministic audio, stems, GLB header/buffer/accessor/index, animation/camera, timeline file references, archive integrity.
- Local HTTP API thực tế: GET UI, POST combo generation, poll job thành công, tải GLB hợp lệ, Asset Library có job, assets.zip, chặn POST cross-origin.
- JavaScript syntax: `node --check web/app.js` và `node --check web/viewer.js` pass. Python compileall pass.
- Tạo demo combo thật, kiểm tra PNG tổng hợp bằng mắt (`examples/demo-preview.png`). Không nghe thử audio nên không kết luận chất lượng âm thanh.
- Kiểm tra offline việc tạo graph SD/img2img và schema project SFX. Hunyuan graph được đối chiếu với node/connection trong template chính thức, chưa chạy model.

## Chưa kiểm thử / cần cấu hình

- Browser Playwright bị chính sách môi trường chặn khi truy cập localhost (`ERR_BLOCKED_BY_ADMINISTRATOR`), nên chưa xác minh UI bằng thao tác browser đầu-cuối (bao gồm WebAudio combo playback và canvas GLB viewer). HTTP API và cú pháp JS đã pass, nhưng điều đó không thay thế browser test.
- Không có Blender executable, ComfyUI model hoặc phiên Codex của người dùng trong môi trường đóng gói. Headless Blender bridge, thực tế AI text/image/3D/video/audio, Codex planner, Windows batch/installer, Blender MCP và upstream SFX CLI chưa được chạy đầu-cuối. Không cam kết tương thích cụ thể Blender 5.x.
- DNS GitHub không truy cập được từ môi trường, do đó ZIP không có repos/weights. FETCH-TOOLS tải source vào máy người dùng. Không tải tự động các model và recording lớn. Cần mạng khi cài Python dependencies và công cụ bổ sung.
- Không có automatic production rig/skinning, arbitrary 3D model creation bằng preset, hay hệ thống combat runtime hoàn chỉnh. AI mesh native Hunyuan chưa texture/rig. Material Maker/MengTo/music-skill là nguồn Agent dùng riêng, không có web automation cho mọi tính năng.

## Kiểm thử trên máy bạn

1. INSTALL.bat, DOCTOR.bat, SELF-TEST.bat. Chạy START-STUDIO.bat và mở 127.0.0.1:8765.
2. VFX: chọn Arcane/Slash, 512, tạo PNG, kiểm tra nền trong suốt. SFX: tạo WAV, nghe thử, chỉnh recipe. Sprite: xem animation WebP. Combo: nhấn Play combo, tải ZIP, kiểm tra timeline và file.
3. 3D Designer: tạo sword/portal, xem canvas, tải GLB, import Blender. Bật xuất scene.blend và render; nếu lỗi xem blender.log. Đừng dùng bản render chưa duyệt trong game.
4. SFX Skill Advanced: fetch upstream, doctor, chọn module, tạo file và nghe audition. Nếu validate fail, đọc log và schema phiên bản đã fetch.
5. ComfyUI: chạy graph trong ComfyUI trước, kiểm tra checkpoint, rồi chọn Image Designer hoặc AI Image to 3D. Nếu lỗi gửi log cho Codex, không cài custom node không tin cậy.
6. Codex: cài skill và kiểm tra dùng qua CLI tương tác. Planner tùy chọn chỉ bật nếu đồng ý gửi brief/ảnh; kiểm tra với prompt đơn giản trước.
