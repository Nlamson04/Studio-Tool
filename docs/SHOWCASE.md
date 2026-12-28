# FX Designer Studio 2.0 · Demo

[Tiếng Việt](../README.md) · [English](README.en.md) · [ZIP](../examples/demo-combo.zip) · [Preset](../examples/arcane-combo.json)

## Huyền thuật / Arcane

![Combo Designer, 256 px, 8 frames, 24 FPS, 2 seconds, seed 42](assets/combo-ui.webp)

| Giây / Seconds | Nhịp / Cue | Sprite | WAV |
| --- | --- | --- | --- |
| 0.00 | Tụ lực / Charge | `01-ring-sheet.png` | `01-ring-01.wav` |
| 0.50 | Chém / Slash | `02-slash-sheet.png` | `02-slash-01.wav` |
| 0.92 | Chém / Slash | `03-slash-sheet.png` | `03-slash-01.wav` |
| 1.36 | Va chạm / Impact | `04-impact-sheet.png` | `04-impact-01.wav` |

### Tiếng Việt

- **Thử lại.** Mở Combo Designer, chọn Kiếm và Huyền thuật. Đặt 256 px, 8 khung, 24 FPS, 2 giây, cường độ 85% và seed 42. Tắt tùy chọn nâng cao. Bấm **Tạo tài nguyên**, thử **Phát combo**, rồi tải **ZIP đầy đủ**. Ảnh động trong README ghép các vùng của ảnh chụp thật và đầu ra thành bốn bước, không kèm âm thanh.
- **Kiểm tra.** Gói trong kho có 36 tệp. Mỗi sprite dùng 8 ô đầu trong lưới 3 × 3, đọc theo hàng từ góc trên trái. Gói mới xuất qua giao diện khớp bốn mốc sự kiện và clip GLB `FX_Combo` của gói mẫu. Hình ảnh và siêu dữ liệu có thể khác giữa các phiên bản. Tín hiệu rung camera do game xử lý. Xem [hướng dẫn tích hợp](INTEGRATION.md).
- **Hình minh họa.** Kiếm thép và xoáy lửa trên bìa là tranh minh họa tạo bằng ImageGen. Bìa dùng [logo](../web/logo.svg) của dự án và thêm hai lớp VFX xuất từ Studio, vòng lửa và vệt chém băng. Mô hình trong ZIP là kiếm low-poly dùng thử chuyển động. Hình bìa không phải ảnh render của mô hình đó.
- **Thư viện ảnh.** Vệt chém băng, sprite sheet tụ lực trong ZIP, ảnh chụp [GLB cổng](../examples/arcane-portal.json) trong trình xem của Studio và hiệu ứng va chạm vàng. Không dùng model AI hay dữ liệu tham chiếu để tạo các tài nguyên demo này.

### English

- **Reproduce.** Choose Kiếm (sword) and Huyền thuật (arcane) in Combo Designer. Use 256 px, 8 frames, 24 FPS, 2 seconds, 85% intensity and seed 42. Leave advanced options off. Select **Tạo tài nguyên** (Generate), **Phát combo** (Play combo) and **ZIP đầy đủ** (Full ZIP). The silent four-step walkthrough combines crops of actual UI captures with exported assets.
- **Verify.** The archive contains 36 files. Read the first eight cells of each 3 × 3 sheet in row order from the top left. A fresh UI export matched all four cue times and the sample’s `FX_Combo` GLB clip. Pixels and metadata may vary by version. Camera shake is a cue for the game runtime. See the [integration guide](INTEGRATION.md).
- **Cover art.** The steel sword and fire vortex are an ImageGen illustration. The design also uses the [project logo](../web/logo.svg) and two VFX layers from Studio, a fire ring and an ice slash. The downloadable GLB is a low-poly sword for animation tests. The cover is not a render of that model.
- **Gallery.** The ice slash, charge sheet from the ZIP, [portal GLB](../examples/arcane-portal.json) in the Studio viewer and golden impact were generated from presets without AI weights or reference uploads.

## VFX Designer

| Hiệu ứng / Effect | kind | style | px | seed | intensity |
| --- | --- | --- | --- | --- | --- |
| Vòng lửa / Fire ring | nova | fire | 768 | 42 | 0.85 |
| Vệt chém / Slash | slash | ice | 512 | 73 | 0.85 |
| Va chạm / Impact | impact | holy | 512 | 12 | 0.85 |

![Ice slash, arcane sheet, portal GLB and golden impact](assets/studio-gallery.webp)
