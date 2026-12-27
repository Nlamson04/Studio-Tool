# Sổ tay FX Studio và ComfyUI trên Windows

**Bản dùng với Studio Tool · 26/12/2026**  
Dành cho người làm tài nguyên game hoặc website, kể cả khi mới dùng Blender và ComfyUI.

Trên giao diện, bấm dấu hỏi ở góc phải rồi chọn **Tải sổ tay Studio và ComfyUI (.md)** để lưu tài liệu. Mở bằng VS Code và nhấn Ctrl+Shift+V để xem mục lục, bảng và lệnh. Cũng có thể đọc bằng Notepad.

**Nếu chỉ có 10 phút**, mở Studio, làm [combo Băng Nguyệt](#combo) và nghe bốn nhịp. Muốn thử AI, làm tiếp [bài tạo ảnh](#ai). Muốn đưa sang máy khác, đọc [phần Git](#git) trước khi chạy lệnh.

| Bạn muốn làm gì? | Đọc phần nào? |
|---|---|
| Mở đúng chương trình và biết cái gì đang chạy | [1. Khởi động](#start) |
| Hiểu giao diện và thông số | [2. Bảng điều khiển](#ui) |
| Chọn đúng công cụ | [3. Từng chức năng](#tools) |
| Tự tạo một combo, xem, xuất và dùng trong game | [4. Bài thực hành](#combo) |
| Tạo ảnh, VFX, âm thanh, video và 3D bằng AI | [5. Dùng AI qua Studio](#ai) |
| Tự nối node, chạy trực tiếp và thêm workflow | [6. Dùng ComfyUI](#comfy) |
| Render, tải tệp và lưu bản gốc | [7. Blender, FFmpeg, thư viện](#render) |
| Đưa mã lên Git và chạy trên máy mạnh | [8. Di chuyển](#git) |
| Xử lý lỗi và kiểm tra kết quả thử thật | [9. Chẩn đoán](#fix) · [10. Biên bản thử](#test) |

<a id="start"></a>
## 1. Khởi động đúng cách

**Máy mới vừa clone** · Chạy INSTALL-ALL.bat một lần, sau đó dùng START-ALL.bat. [Hướng dẫn cài trọn bộ](CAI-DAT-MOT-LAN.md). Máy đã cài tự động dùng thiết bị lưu trong .runtime/device.json thay cho mặc định CPU của bản cũ.

**Thư mục ứng dụng** là nơi có `START-STUDIO.bat`, `studio`, `web` và `workflows`. Trên máy cũ, mở lần lượt `Tool_Studio → FX-Designer-Studio-2.0 → FX-Designer-Studio`. Các đường dẫn trong tài liệu tính từ đây. Để dùng các lệnh bên dưới, vào thư mục này trong Explorer, nhấp thanh địa chỉ, gõ `powershell`, nhấn Enter.

| Phần mềm | Vai trò | Khi nào cần bật |
|---|---|---|
| FX Studio | Trang chọn công cụ, nhập thông số, tạo, xem, đóng gói và quản lý tài nguyên | Mỗi lần dùng website, tại [127.0.0.1:8765](http://127.0.0.1:8765) |
| ComfyUI | Máy xử lý AI. Studio gửi một sơ đồ tính toán, ComfyUI dùng model và trả kết quả | Khi dùng các mục có nhãn AI, tại [127.0.0.1:8188](http://127.0.0.1:8188) |
| Blender | Nhập mô hình, dựng cảnh, đèn, camera và render bằng Cycles | Studio tự gọi phiên chạy nền khi chọn BLEND, PNG render hoặc MP4 |
| FFmpeg | Mã hóa chuỗi ảnh thành video, đổi WAV sang OGG, xử lý gói chia sẻ | Studio tự gọi. Không cần mở ffmpeg.exe bằng tay |
| Codex và skill | Hỗ trợ người dùng viết yêu cầu, chọn thông số, kiểm tra hoặc sửa dự án | Tùy chọn. Các preset và ComfyUI chạy được khi không đăng nhập Codex |

### Chỉ tạo tài nguyên theo mẫu

1. Nhấp đúp **START-STUDIO.bat**. Nếu dịch vụ đã chạy, chỉ cần mở địa chỉ 8765. Mỗi cổng chỉ cần một máy chủ.
2. Mở **Trạng thái engine** ở cuối cột trái. Kiểm tra Studio đang chạy. Nếu ComfyUI tắt, bạn vẫn dùng được các công cụ theo mẫu.
3. Chọn **VFX Designer → Solar Flare → 256 → Tạo tài nguyên**. Chờ xuất hiện `effect.png`, `effect-mask.png` và **ZIP đầy đủ**. Mở Thư viện để kiểm tra.
4. Giữ cửa sổ lệnh trong lúc sử dụng. Đóng tab chỉ đóng giao diện. Khi xong việc, chờ tác vụ hoàn tất và nhấn Ctrl+C tại từng cửa sổ máy chủ do bạn mở. Nếu cửa sổ hỏi kết thúc batch, xác nhận Y.

### Thêm AI trên máy hiện tại

1. Chạy **START-COMFY.bat**. Chờ dòng `To see the GUI go to` và mở địa chỉ 8188. Lần đầu có thể chờ khá lâu. Không nhấp thêm lần nữa khi đang tải.
2. Quay lại Studio, chọn **Trạng thái engine → Kiểm tra lại**. Kiểm tra ComfyUI đang chạy và danh sách checkpoint. 4 checkpoint không có nghĩa chỉ có 4 tệp mô hình. Wan dùng thư mục khác.
3. Chọn **Tạo ảnh** và thử SD 1.5 trước. Sau khi gửi, có thể mở 8188 xem hàng đợi và tiến độ từng bước.
4. Kết quả nằm ở `exports/<mã-tác-vụ>/`. Đầu ra riêng của ComfyUI có thể còn trong `engines/ComfyUI/output/FXStudio/`. Ảnh được tải lên có thể còn trong `engines/ComfyUI/input/`.

**Ba cách chạy ComfyUI do Studio cung cấp.** Chỉ chạy một lệnh mỗi lần. Tắt phiên hiện tại trước khi đổi chế độ. Các lệnh dưới đây cần bản ComfyUI đã cài trong `engines/ComfyUI` và môi trường Python riêng.

```powershell
.\START-COMFY.bat
.\START-COMFY.bat compact
.\START-COMFY.bat gpu
```

- **Không tham số** chạy CPU, không giữ cache trung gian giữa các lần, dùng attention chia nhỏ. Đây là lựa chọn đầu tiên trên máy đang dùng PyTorch bản CPU.
- **compact** cũng chạy CPU, lưu trọng số diffusion ở FP16 và ưu tiên tải từ đĩa. Dùng để thử giảm bộ nhớ cho model lớn. Vẫn có thể tốn nhiều RAM và ổ đĩa. Nếu model báo lỗi kiểu số, quay lại chế độ thường.
- **gpu** bỏ ép CPU, để ComfyUI tự nhận phần cứng. Chỉ chọn sau khi môi trường máy mới đã có PyTorch và driver tương thích. Tham số này không tự cài GPU. Kiểm tra dòng `Device` trong cửa sổ ComfyUI.
- Cả ba chỉ nghe trên máy cục bộ, tắt custom node và chạy offline. Nếu dùng ComfyUI đã cài riêng, mở bản đó ở 8188 thay cho batch. Không cần cài hai bản.

**Máy yếu nên làm gì?** Trên máy thử, Windows nhận khoảng 13,83 GiB RAM và ComfyUI báo `Device: cpu`. Mức 2 GB bạn thấy trên GPU không phải dung lượng bộ nhớ AI đang dùng. Hãy bắt đầu ở 256 px, một tác vụ mỗi lần. Khi RAM đầy, Windows có thể chuyển dữ liệu sang đĩa khiến máy chậm rõ rệt. Đừng chạy song song Blender và model lớn. Giảm số bước giúp giảm thời gian, nhưng cùng một model vẫn phải nạp các trọng số của nó.

<a id="ui"></a>
## 2. Đọc giao diện và điều khiển kết quả

- **Cột trái** chọn công cụ. Trên màn hình hẹp, mở nút menu cạnh logo. Nên lưu hoặc tải kết quả trước khi chuyển mục vì biểu mẫu sẽ trở về mặc định.
- **Ở giữa** là vùng xem. Bật/tắt lưới, đổi nền để nhìn mép trong suốt, mở rộng khung hoặc nhấn Esc để thu lại. Nút + và − đổi độ phóng đại, nhấn phần trăm để về 100%. Thao tác này không làm thay đổi độ phân giải tệp.
- **Thanh dưới** là mẫu nhanh trước khi tạo và danh sách tệp sau khi tạo. Bấm ảnh hoặc biểu tượng để xem, bấm tên để tải. Chọn **Thiết kế** để về vùng mẫu. **Thư viện** mở lại các lần đã xuất.
- **Cột phải** đặt thông số. Nếu thiếu tùy chọn, cuộn trong cột và mở **Tùy chọn nâng cao**. Nút mũi tên tròn đặt lại mục đang chọn.
- **Ảnh tham chiếu** chấp nhận PNG, JPEG, WebP tối đa 12 MB và 24 triệu điểm ảnh. Studio chuẩn hóa ảnh về RGBA, cạnh dài tối đa 2.048 px. Tải ảnh lên không tự đổi tất cả các preset. Phải chọn lấy màu, vật liệu tham chiếu hoặc workflow có đầu vào ảnh.
- **Tạo tài nguyên** bắt đầu tác vụ. Nếu tải lại trong cùng tab, Studio cố tiếp tục theo dõi mã đã nhận. Tránh gửi liên tiếp vì mỗi máy chủ Studio xử lý một lần tạo qua web tại một thời điểm.

| Tham số | Ý nghĩa | Cách dùng thực tế |
|---|---|---|
| Seed | Số khởi tạo quá trình ngẫu nhiên | Ghi số lại để so sánh. Giữ seed, chỉ đổi một thông số mỗi lần. Model, phiên bản và phần cứng khác có thể cho kết quả khác |
| Bảng màu | Màu chính của preset | Chọn Băng cho xanh lạnh, Lửa cho cam, Huyền thuật cho tím. Với ảnh, chọn lấy màu để trích tông chủ đạo |
| Cường độ | Mức nhấn của hiệu ứng hoặc âm thanh trong công cụ hỗ trợ | Bắt đầu 70–85%. Không phải thanh âm lượng tổng |
| Độ phân giải | Cạnh ảnh hoặc mỗi ô sprite | 256 để thử, 512 để dùng thử trong game. Từ 512 lên 1.024 tăng số điểm ảnh lên 4 lần |
| Khung và FPS | Số ảnh và số ảnh phát mỗi giây | 12 khung ở 24 fps dài 0,5 giây. Tăng FPS với số khung giữ nguyên sẽ phát nhanh hơn |
| Mô tả | Ghi chú, prompt AI hoặc yêu cầu planner | Preset thường chỉ lưu lời mô tả. Workflow AI phải có đầu vào chữ. Codex chỉ ánh xạ về các lựa chọn có sẵn |
| Số bước | Số lượt khử nhiễu của AI | 4–6 bước để thử đường truyền, chưa đủ để đánh giá chất lượng. Nếu máy đáp ứng, tăng dần lên 16–24 và so sánh |
| CFG | Mức bám điều kiện của sampler | Với SD 1.5 có thể bắt đầu 5–7. Nếu ảnh quá gắt, thử giảm. Không áp một mức cho mọi model |
| Denoise | Mức cho phép thay đổi ảnh nguồn | Với img2img thử 0,35 để giữ hình, 0,62 để biến đổi vừa, 0,8 để thay đổi nhiều. Tạo từ chữ thuần không có ảnh để giữ |
| Loại trừ | Điều không muốn thấy trong ảnh hoặc nghe trong âm thanh | Viết ngắn, đúng loại dữ liệu. Với âm thanh có thể dùng `speech, music, background noise` |

<a id="tools"></a>
## 3. Từng chức năng dùng vào việc gì?

### Hình ảnh

| Công cụ | Thao tác đề xuất | Kết quả và mục đích |
|---|---|---|
| **VFX Designer** | Chọn loại hiệu ứng, bảng màu, cường độ, seed và kích thước. Thử Vệt chém trên cả nền sáng lẫn tối | PNG RGBA dùng cho particle, UI hoặc mặt phẳng quay về camera. Mask xám dùng làm vùng sáng hoặc biến dạng. Vòng lửa là mẫu ảnh tĩnh |
| **Sprite Designer** | Chọn loại, 12 khung, 24 fps, 256 px. Xem WebP trước khi nhập sheet | Một PNG dạng lưới, WebP động và JSON. Dùng cho đòn đánh hoặc nổ. Tối đa 512 px mỗi khung khi có 4–16 khung, 384 px khi có 17–24 khung |
| **Texture Designer** | Chọn đá, kim loại, gỗ, dung nham, vải, pha lê hoặc ảnh tham chiếu. Tạo và xem albedo | Tạo bề mặt lặp lại. Dùng cho nền, tường, mặt đất. Ảnh tham chiếu được ghép đối xứng, không suy ra vật liệu vật lý chính xác |
| **Material Designer** | Chọn cùng mẫu như Texture, xem riêng normal, roughness, metallic và ORM | Cùng bộ tạo với Texture. Dùng cho vật liệu 3D. Albedo đặt sRGB, bản đồ dữ liệu đọc ở chế độ Non-Color. ORM dùng R cho AO, G cho độ nhám và B cho kim loại. Normal theo OpenGL +Y. Dung nham có thêm emissive |
| **Tạo ảnh** | Bật ComfyUI, chọn SD 1.x / SDXL và checkpoint. Nhập mô tả, tùy chọn thêm ảnh | Ảnh AI cho ý tưởng, icon, hình minh họa. Không mặc định có alpha. Kiểm tra trước khi ghép vào nền game |
| **VFX & Video** | Chọn SD 1.5 để tạo ảnh VFX, dùng mẫu video-pulse để làm ảnh chớp sáng, hoặc Wan để tạo đoạn chuyển động. Chọn đúng bản có hoặc không có ảnh | Ảnh hiệu ứng hoặc video. MP4 không phải sprite sheet, không có sẵn dữ liệu hit và không tự ghép âm thanh |

### 3D và chuyển động

| Công cụ | Thao tác đề xuất | Kết quả và mục đích |
|---|---|---|
| **3D Designer** | Chọn kiếm, pha lê, khiên, trượng, bình thuốc, cổng, quả cầu hoặc hình nhân. Bật render nếu muốn xem ánh sáng thật | GLB dùng thử tỷ lệ, bố cục. Bật lưu cảnh để chỉnh sửa trong Blender. Độ phân giải ảnh render không làm lưới dày hơn |
| **Animation** | Chọn mô hình, thời lượng và FPS. Xuất GLB. Mở nút xem rồi phát chuyển động. Bật video nếu cần | Chuyển động của vật thể hoặc khớp cứng. Hình nhân chưa có skin và hệ xương nhân vật hoàn chỉnh |
| **Cutscene** | Chọn pha lê, 1 giây, 12 fps, 256 px. Mở nâng cao, bật PNG và MP4 | GLB có camera chuyển động. BLEND để sửa, MP4 để duyệt. Trình xem nhẹ không diễn lại đầy đủ camera nên dùng MP4 để đánh giá |
| **Combo Designer** | Chọn mô hình, màu, số khung, FPS, thời lượng và seed. Chạy bài ở mục 4 | Gói bốn nhịp gồm hiệu ứng, sprite, âm thanh, GLB và timeline. Dùng làm nguyên liệu cho kỹ năng trong game |
| **Ảnh sang 3D** | Chọn Hunyuan, tải ảnh một vật thể rõ ràng, chọn số bước. Bật render nếu cần | AI dựng hình khối GLB. Không tự thêm texture, UV hoàn chỉnh, rig hoặc chuyển động. Lời mô tả không đi vào workflow này |

### Âm thanh

| Công cụ | Thao tác đề xuất | Kết quả và mục đích |
|---|---|---|
| **SFX Designer** | Chọn Va chạm, Băng, 0,8 giây và 3 biến thể. So sánh các WAV | WAV PCM stereo 48 kHz, 24-bit, tối đa 5 biến thể. Còn có 5 lớp và recipe để chỉnh âm đầu, thân, trầm, chi tiết, đuôi |
| **SFX Advanced** | Kiểm tra SFX Skill đã được tìm thấy. Chọn loại, thời lượng, số biến thể và tùy chọn OGG | Dùng chương trình trong `engines/sfx-skill`. Xem WAV ở `sfx-render/master/`. Giải nén ZIP đầy đủ để mở trang audition nếu có. Không cần tải kho mẫu lớn cho bài thử tổng hợp |
| **Music Designer** | Đặt thời lượng mỗi ô nhịp, ví dụ 2 giây. Tạo rồi nghe lặp vài vòng | Bốn ô nhịp tổng cộng 8 giây trong ví dụ. Dùng thử nhạc nền theo mẫu, không gọi music-skill ngoài |
| **Tạo âm thanh** | Chọn Stable Audio, nhập một sự kiện âm thanh rõ ràng. Thay nội dung loại trừ, chọn seed và số bước | FLAC stereo khoảng 4 giây trong workflow kèm theo. Nghe và cắt phần im lặng trước khi ghép với thời điểm hit. Không tự thay bốn âm của combo |

<a id="combo"></a>
## 4. Bài thực hành từ đầu đến cuối · Băng Nguyệt

**Mục tiêu.** Một nhân vật tụ lực, chém hai nhát rồi tạo một vụ nổ băng. Gói gồm hình kiếm, hoạt ảnh vật thể, hiệu ứng, âm thanh, thời điểm phát và tệp nguồn. Bạn có thể hoàn thành bài này mà không cần ComfyUI. Muốn dùng AI để thử ý tưởng khác, làm phần mở rộng sau bước 6.

### Bước 1. Cấu hình giống lần thử

Mở **Combo Designer**. Nếu đang ở mục khác, nhớ chọn đúng Combo trước khi nhập.

| Ô trên website | Giá trị | Lý do |
|---|---|---|
| Mô hình | Kiếm | Vật thể chuyển động trong GLB |
| Bảng màu | Băng | Đồng bộ màu của bốn nhịp |
| Cường độ | 85% | Dễ nhìn trên nền tối |
| Độ phân giải | 256 | Nhẹ cho lần thử. Đổi thành 512 khi đã ưng ý |
| Số khung | 12 | Số khung tối đa cho **mỗi hiệu ứng**, không phải cả combo |
| FPS | 24 | Mỗi sprite dài tối đa 12 / 24 = 0,5 giây |
| Thời lượng | 2,4 giây | Thời lượng tổng của động tác |
| Seed | 73 | Dùng lại đúng biến thể |
| Mô tả | Băng Nguyệt - tụ lực, hai nhát chém, kết thúc bằng vụ nổ băng. | Ghi chú để tìm lại nội dung |
| Tùy chọn nâng cao | Bật **Render ảnh PNG** và **Xuất thêm OGG** nếu đã có Blender và FFmpeg. Để Codex và lấy màu từ ảnh ở trạng thái tắt | Render tự yêu cầu lưu cảnh BLEND. Thiếu công cụ thì bỏ hai tùy chọn, gói chính vẫn tạo được |

### Bước 2. Tạo và xem từng lớp

1. Nhấn **Tạo tài nguyên** một lần. Giữ cửa sổ máy chủ. Khi thành công, thanh mẫu đổi thành **Kết quả**.
2. Nhấn **Phát combo**. Bạn sẽ thấy các sprite và nghe SFX theo thời gian. Nếu không nghe, kiểm tra âm lượng của tab và mở từng WAV. Nhấn **Dừng** để ngắt.
3. Tìm `asset.glb` trong hàng kết quả. Cuộn ngang nếu cần. Bấm biểu tượng khối, kéo chuột để xoay, dùng con lăn để phóng to, bấm **Phát chuyển động**. Kiểm tra chuyển động riêng của kiếm.
4. Mở `render.png` để xem ánh sáng Blender. Đây là ảnh của cảnh mô hình. Khung Phát combo trên web chỉ ghép sprite và âm thanh, không ghép cả cảnh GLB. Bản thân `scene.blend` cũng không tự nhập các sprite và WAV.
5. Nhấn **ZIP đầy đủ**. Giải nén vào một thư mục riêng và giữ nguyên tên tệp. Gói **Chia sẻ** bỏ JSON, do đó thiếu dữ liệu cho game đọc timeline.

### Bước 3. Đọc đúng timeline

Bốn thời điểm được tính theo phần trăm của thời lượng tổng. Ví dụ lấy từ gói đã tạo trên máy, không phải số ước lượng.

| Nhịp | Bắt đầu | Gợi ý khung gần nhất ở 24 fps, tính từ 0 | Tệp hình và âm | Việc cần làm |
|---|---:|---:|---|---|
| Tụ lực | 0,000 s | 0 | `01-ring-sheet.png` + `01-ring-01.wav` | Đặt vòng sáng tại tay hoặc gốc vũ khí |
| Chém 1 | 0,600 s | 14 | `02-slash-sheet.png` + `02-slash-01.wav` | Xoay vệt theo hướng chém |
| Chém 2 | 1,104 s | 26 | `03-slash-sheet.png` + `03-slash-01.wav` | Thay hướng vệt, tránh chồng nhát đầu |
| Nổ băng | 1,632 s | 39 | `04-impact-sheet.png` + `04-impact-01.wav` | Phát tại điểm trúng và áp rung camera nếu phù hợp |

Với tổng thời lượng D, thời điểm là 0, 0,25 × D, 0,46 × D và 0,68 × D. Dùng số giây trong `timeline.json` làm gốc. Chỉ làm tròn sang khung khi công cụ đích bắt buộc. Đòn cuối trong ví dụ hiển thị đến 2,132 giây. Thời gian còn lại là nhịp hồi. Các lớp âm có thể kéo dài hơn sprite. Khi giảm tổng thời lượng, Studio giảm số khung của hiệu ứng sát cuối.

### Bước 4. Biết tệp nào phải giữ

| Tệp | Cách sử dụng |
|---|---|
| `manifest.json` | Thông số, ghi chú, cảnh báo và danh sách tệp. `spec` là cấu hình đã chuẩn hóa, `effective` ghi một số giá trị đầu ra thực tế |
| `timeline.json` | Lịch phát, tên clip và tham chiếu đến từng hình, âm thanh. Đơn vị là giây |
| `asset.glb`, `model.json` | Mô hình và clip `FX_Combo`, số tam giác, đơn vị, dạng chuyển động |
| `scene.blend`, `render.png`, `blender.log` | Cảnh chỉnh sửa, ảnh kiểm tra và nhật ký Blender nếu đã chọn xuất |
| `01-ring.png`, `01-ring-mask.png`, `01-ring-effect.json` | Ảnh tĩnh, mặt nạ và thông tin tâm, cách pha màu |
| `01-ring-sheet.png` và `01-ring.json` | Sheet chuyển động và số cột, hàng, khung, kích thước mỗi ô, FPS, pivot |
| `01-ring-preview.webp` | Xem nhanh trước khi cắt lưới |
| WAV, OGG và recipe theo nhịp | WAV là âm gốc. OGG là bản nén. Recipe chứa thông số để tái tạo âm thanh |

Các tiền tố `02-slash`, `03-slash`, `04-impact` có cùng cách đọc. Hai nhát chém cùng tên hiệu ứng nhưng là hai tệp riêng.

### Bước 5. Đưa vào game hoặc website

1. Nhập GLB bằng trình nhập glTF 2.0 tương thích, kiểm tra trục Y hướng lên và tỷ lệ mét. Chọn đúng clip `FX_Combo`. Nếu có nhân vật sẵn, gắn kiếm vào điểm cầm vũ khí rồi căn chỉnh. Clip vật thể không tự trở thành chuyển động cơ thể.
2. Đọc `spriteMeta` của từng nhịp. Mẫu 12 khung, 256 px có 4 cột × 3 hàng, sheet 1.024 × 768 px. Đọc từ trái sang phải, từ trên xuống dưới. Pivot [0,5 · 0,5] nằm ở giữa. Không phát các ô dư nếu số khung nhỏ hơn số ô.
3. Với Unity dùng Sprite Editor dạng nhiều ảnh hoặc shader atlas. Godot có thể dùng SpriteFrames. Unreal dùng công cụ sprite hoặc vật liệu flipbook. Web có thể dùng GLTFLoader, AnimationMixer, texture atlas và Web Audio. Nếu nền tối hình chữ nhật còn hiện, kiểm tra kênh alpha, chế độ pha màu và màu nền.
4. Khởi động clip, sprite và âm theo cùng một đồng hồ. Ví dụ mã giả dưới đây dùng giây và phát được cả khi một khung hình bị bỏ qua.

```text
khi bắt đầu:
    mốc = đồng hồ game
    chỉ số = 0
    phát clip FX_Combo

mỗi lần cập nhật:
    t = đồng hồ game - mốc
    trong khi chỉ số < số sự kiện và sự kiện[chỉ số].time <= t:
        e = sự kiện[chỉ số]
        độ trễ = t - e.time
        nếu độ trễ < e.duration: tạo sprite e.sprite ở khung floor(độ trễ * fps)
        phát e.sfx đúng một lần, bù độ trễ nếu hệ âm thanh hỗ trợ
        tăng chỉ số thêm 1
    với mỗi sprite đang hoạt động:
        khung = floor((t - thời điểm bắt đầu của sprite) * fps của sprite)
        nếu khung >= số khung: kết thúc sprite
        nếu chưa hết: chọn cột = khung % số cột, hàng = floor(khung / số cột)
```

5. `event: "hit"` là mốc hình ảnh. Game vẫn cần xác thực va chạm, mục tiêu và sát thương bằng logic gameplay. `cameraShake` chỉ là gợi ý cường độ. Hãy kiểm tra khi hủy kỹ năng giữa chừng, khi hai combo nối nhau và khi FPS giảm.
6. Thử trên hai nền sáng/tối, kiểm tra âm không rè, không nhân đôi, đòn cuối đúng lúc trúng và file hoạt động sau khi sao chép sang một thư mục khác.

### Bước 6. Tái tạo bằng lệnh hoặc thay từng thành phần

Trong thư mục ứng dụng có sẵn file ví dụ của bài này. Mỗi lệnh tạo một thư mục mới. Bản ví dụ giữ cả tùy chọn Blender và OGG nên cần hai công cụ đó.

```powershell
.\.venv\Scripts\python.exe -m studio.app --generate examples/bang-nguyet.json
.\.venv\Scripts\python.exe -m studio.app --generate examples/dark-combo.json
```

Muốn thay hiệu ứng cuối bằng AI, tạo ảnh qua VFX & Video, xử lý alpha rồi dựng sheet đúng số ô. Một ảnh AI đơn không thay trực tiếp được sheet 12 khung. Muốn đổi âm, tạo đoạn mới, cắt điểm đầu, xuất WAV rồi đặt vào bản sao của gói. Giữ tên cũ hoặc cập nhật `sfx` trong timeline theo đúng tên mới. Nếu thay GLB, kiểm tra tên clip, vị trí gốc và chuyển động. Chỉnh đồng thời timeline, keyframe và âm thanh khi thêm nhịp thứ năm. Studio hiện chưa có trình kéo thả để thêm nhịp tùy ý hoặc nhập lại gói đã sửa.

**Chỉnh SFX bằng recipe.** Tạo SFX Designer, nhân bản `sfx-recipe.json` thành `my-sfx.json` ở thư mục ứng dụng. Trong `gains`, giữ `attack` ở 1, thử giảm `low` xuống 0.7 và `tail` xuống 0.8. Mỗi giá trị cho phép 0–3. Chạy lệnh sau và so sánh WAV mới với WAV cũ ở cùng âm lượng.

```powershell
.\.venv\Scripts\python.exe -m studio.app --audio-recipe .\my-sfx.json
```


### Bước 7. Ghép thành video có cả hiệu ứng và tiếng

**Cách 1. Ngay trên website**. Vào Combo Designer → Tùy chọn nâng cao → **Ghép MP4 hiệu ứng và âm thanh** trước khi tạo. Cần FFmpeg, thời lượng tối đa 4 giây và tối đa 24 fps. Bản hướng dẫn lấy ví dụ 2,4 giây, 24 fps.

- Muốn duyệt nhanh trên máy yếu, tắt **Lưu cảnh Blender** và **Render ảnh PNG**. Video chỉ có hiệu ứng và âm thanh. GLB vẫn nằm trong ZIP.
- Muốn thấy cả kiếm chuyển động cùng hiệu ứng, bật thêm **Lưu cảnh Blender** hoặc **Render ảnh PNG**. Studio dùng Blender cho từng khung nên chờ lâu hơn. Thử 128 hoặc 256 px trước khi tăng lên 512. MP4 luôn là 512 × 512, nhưng độ chi tiết nguồn phụ thuộc kích thước bạn chọn.
- Bấm **Tạo tài nguyên**, đợi đóng gói rồi chọn biểu tượng phát của `combo.mp4`. Bấm tên để tải. MP4 này cũng có trong ZIP đầy đủ. Nút **Phát combo** vẫn dành cho việc xem nhanh sprite và nghe âm trực tiếp trên web.

**Cách 2. Bằng lệnh với gói đã xuất**. Dùng dữ liệu trong **ZIP đầy đủ** hoặc thư mục kết quả. Mở PowerShell ở thư mục Studio. Thay `MA_TAC_VU` bằng tên thư mục thật. Tên file MP4 đầu ra phải chưa tồn tại.

```powershell
$combo = '.\exports\MA_TAC_VU'
# Duyệt nhanh hình và tiếng bằng FFmpeg
.\.venv\Scripts\python.exe -m studio.combo_preview $combo .\nhap.mp4
# Dựng thêm chuyển động GLB bằng Blender và đặt bên dưới các sprite
.\.venv\Scripts\python.exe -m studio.combo_preview $combo .\kiem-bang.mp4 --blender
```

Lệnh đầu đọc sheet theo số hàng, cột và FPS, ghép bốn WAV ở các mốc của timeline. Lệnh sau render lại GLB của gói, không lấy thay đổi bạn đã chỉnh riêng trong BLEND. Cả hai tạo MP4 vuông 512 px, nền tối và âm thanh AAC. Với cách 2, tệp mới nằm ở đường dẫn MP4 trong lệnh, không tự thêm vào ZIP hay Thư viện. Ví dụ 2,4 giây × 24 fps là 57,6 khung, làm tròn thành 58 khung nên thời lượng video xấp xỉ 2,417 giây. So với trình xem trong game, đây là bản duyệt đặt các lớp ở giữa màn hình, chưa ràng buộc theo xương vũ khí hoặc xử lý trúng đích. Chỉ chạy trên gói Combo của bạn.

<a id="ai"></a>
## 5. Dùng AI ngay trong Studio

### A. Ảnh từ chữ

1. Bật ComfyUI, kiểm tra lại engine trong Studio rồi bấm **Tạo ảnh**.
2. Chọn **SD 1.x / SDXL** và `v1-5-pruned-emaonly.safetensors`. Đặt 256 px, seed 215. Trong nâng cao chọn 6 bước, CFG 6. Không cần ảnh đầu vào.
3. Dán ví dụ sau rồi bấm **Tạo tài nguyên**.

> an ornate blue ice crystal in a silver pedestal, game item icon, dark blue background, bright magical lighting, detailed fantasy illustration

4. Chờ `ai-01.png`. Kiểm tra có nhìn ra vật thể không. Nếu chỉ ra mảng màu hoặc hình mất chi tiết, giữ nguyên seed, tăng lên 16–24 bước rồi so sánh ở 512 px khi máy đủ sức. Ảnh 256 px ít bước chỉ dùng để xác nhận đường xử lý.
5. Muốn thử SDXL, chọn `sd_xl_base_1.0.safetensors`. Đổi kích thước khi có đủ tài nguyên. Chọn model cho hình ảnh trong danh sách đã lọc. Hunyuan và Stable Audio không dùng chung đồ thị tạo ảnh này.

### B. Đổi phong cách ảnh có sẵn

- Với **Tạo ảnh** và workflow tích hợp, thêm ảnh vào ô tham chiếu để chuyển sang img2img. Ảnh được căn giữa và cắt vuông. Đặt chủ thể ở giữa và chừa khoảng trống quanh mép.
- Với **VFX & Video**, chọn `sd15-vfx-reference.json`. Tải `render.png` của kiếm Băng Nguyệt, chọn 256, seed 81, 4 bước, CFG 5, Denoise 0,62 cho lần chạy thử. Dùng mô tả dưới đây.

> a magical glowing ice blade on black with sparks of sapphire blue, game item, crisp

- Nếu AI thay đổi hình dạng quá nhiều, hạ Denoise và thêm bước. Nếu muốn ảnh từ chữ, chọn `sd15-vfx-text.json`. Bản này không nhận ảnh. Hai workflow SD15 trỏ thẳng tới SD 1.5 nên đổi lựa chọn checkpoint ở công cụ khác không làm thay đổi chúng.
- Kết quả là ảnh minh họa. Với mục đích particle, kiểm tra kênh alpha hoặc dùng làm tham chiếu màu cho VFX Designer. Không đổi đuôi tệp để giả lập trong suốt.

### C. Ảnh sang 3D

1. Dùng một ảnh duy nhất có vật thể tách nền, chiếm phần lớn khung. Tránh bóng đổ dính nền, đồ vật bị cắt hoặc nhiều góc nhìn trong cùng ảnh. Có thể dùng ảnh render từ Cutscene.
2. Chọn **Ảnh sang 3D → hunyuan3d-2.1-shape-preview.json**. Tải ảnh, chọn 4 bước để thử. Bản thử dùng 512 phần tử latent và octree 48. Bản đầy đủ dùng 4.096 và 256, nặng hơn nhiều.
3. Lần đầu có thể bỏ render để kiểm tra GLB trước. Sau khi nhận GLB, xoay xem cả mặt sau, đáy và lỗ trên bề mặt. Nếu bật render, kích thước trên giao diện là kích thước ảnh Blender, không phải số mặt mô hình.
4. Dùng bản đầy đủ trên máy mạnh sau khi xác nhận model chạy được. Để đưa vào game còn phải kiểm tra mật độ lưới, hướng mặt, tỷ lệ, UV, vật liệu và rig nếu cần.

### D. Tạo hiệu ứng âm thanh

1. Chọn **Tạo âm thanh → stable-audio-sfx-4s.json**. Ví dụ seed 75, CFG 4, 5 bước để kiểm tra. Khi nhập nội dung khác, mô tả thứ tự âm, chất liệu, không gian và độ dài.
2. Ví dụ đã chạy trên máy thử.

> One quick sword whoosh followed by a crunchy impact of shattering ice, clean sound effect, no voice, no music

3. Nghe `ai-01.flac` ở mức âm lượng thấp trước. Tìm điểm phát âm đầu tiên. Nếu tiếng va chạm bắt đầu trễ, cắt đầu hoặc bù độ trễ trong game. Đo mức âm và nghe cùng các lớp còn lại. Hạn chế ghép nhiều âm đạt đỉnh cùng lúc.
4. Nếu engine cần WAV 48 kHz, mở PowerShell ở thư mục chứa FLAC và dùng lệnh sau khi FFmpeg có trên PATH. `-n` ngăn ghi đè.

```powershell
ffmpeg -n -i ai-01.flac -ar 48000 -c:a pcm_s24le impact.wav
```

### E. Video ngắn cho máy yếu

Chọn **VFX & Video → sd15-vfx-video-pulse**. Nhập `a bright cyan magic circle with luminous sparks centered on black, game effect`, chọn 256 px, 6 bước, CFG 5, seed 68 và tạo tài nguyên. Mở `ai-01.mp4`. Workflow dùng SD 1.5 tạo một ảnh. ComfyUI trộn ảnh đó với nền đen theo mức sáng thay đổi rồi mã hóa thành 12 khung, 12 fps, dài 1 giây. Phù hợp để thử hiệu ứng nháy khi dùng kỹ năng. Vật thể không xoay hay chuyển động theo chữ. Dùng Wan khi cần model sinh chuyển động giữa các khung.

### F. Video AI bằng Wan

| Chọn trong VFX & Video | Đầu vào | Đầu ra đặt trong workflow |
|---|---|---|
| `wan22-t2v-5b-preview.json` | Mô tả | 128 × 128, 5 khung ở 8 fps |
| `wan22-i2v-5b-preview.json` | Mô tả và ảnh đầu | 128 × 128, 5 khung ở 8 fps |
| `wan22-t2v-5b.json` | Mô tả | 512 × 320, 33 khung ở 16 fps |
| `wan22-i2v-5b.json` | Mô tả và ảnh đầu | 512 × 320, 33 khung ở 16 fps |

Nhập một chuyển động dễ kiểm tra, chẳng hạn *A single blue crystal floating above a stone base, subtle clockwise rotation, fixed camera, dark background*. Chọn 4 bước để thử đường xử lý. Với i2v, tải ảnh của một vật thể có sẵn. Tải MP4 và xem chuyển động từ đầu đến cuối. Kiểm tra chủ thể có bị biến dạng không. Bản thử chỉ dài 0,625 giây. Giảm khung và kích thước **không** làm giảm kích thước các trọng số Wan và bộ mã hóa văn bản. Ưu tiên thử hai mục này trên máy mạnh.

<a id="comfy"></a>
## 6. Dùng ComfyUI trực tiếp

### Hiểu sơ đồ trước khi thao tác

**Node** là một khối thực hiện một việc. **Workflow** là cách nối các khối. **Checkpoint** là tệp chứa trọng số mô hình. **Latent** là dữ liệu bên trong mà model xử lý trước khi giải mã thành ảnh hoặc âm thanh. Một tên tệp JSON có thể chỉ nặng vài KB nhưng cần nhiều GB trọng số.

Dòng dữ liệu của một ảnh SD cơ bản đi qua các bước sau.

```text
CheckpointLoaderSimple
  MODEL ──────────────────────────────────────→ KSampler.model
  CLIP ─→ CLIPTextEncode (mô tả) ─────────────→ KSampler.positive
  CLIP ─→ CLIPTextEncode (loại trừ) ──────────→ KSampler.negative
EmptyLatentImage ─────────────────────────────→ KSampler.latent_image
KSampler.samples ─────────────────────────────→ VAEDecode.samples
CheckpointLoaderSimple.VAE ───────────────────→ VAEDecode.vae
VAEDecode.image ──────────────────────────────→ SaveImage.images
```

### Tạo đồ thị ảnh đầu tiên

1. Mở [ComfyUI cục bộ](http://127.0.0.1:8188). Tạo workflow mới hoặc dùng mẫu mặc định tạo ảnh từ chữ. Không ghi đè sơ đồ đang dùng. Có thể lấy tên node trong bảng dưới để tìm bằng ô tìm kiếm trên canvas.
2. Thêm **Load Checkpoint**, chọn SD 1.5. Nối đầu CLIP tới hai node **CLIP Text Encode**. Một ô nhập mô tả mong muốn, ô còn lại nhập chi tiết cần tránh.
3. Thêm **Empty Latent Image**, đặt width và height 256, batch size 1. Kéo dây từ đầu ra tới latent_image của **KSampler**. Nối model, positive và negative như sơ đồ.
4. Đặt KSampler seed 215, steps 6, CFG 6, sampler `euler`, scheduler `normal`, denoise 1. Nếu muốn giữ seed, đặt điều khiển sau khi chạy ở chế độ cố định.
5. Thêm **VAE Decode**, nối samples và VAE. Nối ảnh đầu ra với **Save Image**. Đặt tiền tố dễ tìm như `Practice/ice`.
6. Bấm **Run** hoặc **Queue Prompt** tùy phiên bản giao diện. Xem node đang chạy, hàng đợi và ảnh ở node Save Image. Xem tệp trong thư mục output của chính bản ComfyUI vừa chạy.
7. Muốn chuyển sang img2img, thay Empty Latent Image bằng **Load Image → Image Scale → VAE Encode**. Nối VAE của checkpoint vào VAE Encode, nối latent tới KSampler, hạ denoise xuống 0,35–0,65.

### Các tệp cần có

Các đường dẫn dưới đây tính từ thư mục `models/` của ComfyUI đang chạy. Bản hiện tại có 8 tệp trọng số, tổng khoảng 39,54 GiB. Có thể chỉ mang nhóm cần dùng sang máy khác.

| Mục đích | Tệp cần có |
|---|---|
| SD 1.5, gồm cả ba mẫu VFX SD15 | `checkpoints/v1-5-pruned-emaonly.safetensors` |
| SDXL tích hợp | `checkpoints/sd_xl_base_1.0.safetensors` |
| Hunyuan 3D | `checkpoints/hunyuan_3d_v2.1.safetensors` |
| Stable Audio | `checkpoints/stable-audio-open-1.0.safetensors` và `text_encoders/t5-base.safetensors` |
| Wan 2.2 | `diffusion_models/wan2.2_ti2v_5B_fp16.safetensors`, `text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors`, `vae/wan2.2_vae.safetensors` |

Sau khi thay model, làm mới danh sách trong ComfyUI hoặc khởi động lại khi không có tác vụ, rồi chọn **Kiểm tra lại** trong Studio. Studio chỉ lọc checkpoint theo tên cho đồ thị SD tích hợp. Nếu model SD chính xác nhưng dùng tên khác, có thể khai báo `sd_checkpoints` trong config.json chẳng hạn `"sd_checkpoints": ["my_sd15.safetensors"]` để khai báo thêm tên đã kiểm tra là model SD.

### Đưa workflow tự tạo từ ComfyUI vào Studio

1. Chạy thành công trên ComfyUI trước. Ghi lại tên model, node bổ sung và phiên bản. Dùng node lưu thật thay vì chỉ xem trước.
2. Trong menu workflow, dùng tùy chọn xuất **API format** hoặc **Export API**. Nếu giao diện ẩn nó, tìm mục thiết lập dành cho nhà phát triển. JSON giao diện có vị trí node và dây nối khác với JSON API mà Studio nhận.
3. Mở một bản sao bằng trình soạn thảo. Mỗi khóa cấp đầu phải là ID node, chứa `class_type` và `inputs`. Đổi đúng giá trị cần điều khiển thành placeholder. Không dán nguyên sơ đồ chứa placeholder vào ComfyUI rồi chạy trực tiếp. Studio thay các chuỗi này trước khi gửi.
4. Đặt tệp tại `workflows/my-effect.json`. Trở về Studio → Trạng thái engine → Kiểm tra lại. Chọn công cụ theo loại đầu ra rồi chọn workflow mới.
5. Kiểm tra `workflow-executed.json` của lần xuất. Đây là sơ đồ đã thay giá trị. Nếu nó dùng ảnh đầu vào, tên ảnh trong LoadImage phải tồn tại trong thư mục input khi chạy lại trên máy khác.

| Placeholder | Đặt trong trường nào |
|---|---|
| `__PROMPT__`, `__NEGATIVE__` | text của hai node encode |
| `__REFERENCE__` | image của LoadImage. Có token này thì Studio yêu cầu ảnh |
| `__CHECKPOINT__` | ckpt_name nếu muốn chọn checkpoint từ giao diện |
| `__WIDTH__`, `__HEIGHT__` | Kích thước vuông. Nếu giữ số cố định, Studio không tự thay |
| `__SEED__`, `__STEPS__`, `__CFG__`, `__DENOISE__` | Tham số của sampler. Viết trong dấu ngoặc kép như chuỗi JSON. Studio thay thành số |
| `__PREFIX__` | filename_prefix của node lưu. Studio điền thư mục FXStudio và mã riêng |

**Ví dụ một node lưu**. Đây là đoạn minh họa, chưa đủ tạo thành một workflow. Node 6 phải xuất loại IMAGE.

```json
{
  "7": {
    "class_type": "SaveImage",
    "inputs": {"images": ["6", 0], "filename_prefix": "__PREFIX__"}
  }
}
```

Đầu ra thường dùng là SaveImage, SaveGLB, SaveAudio và SaveVideo. Với node tự tạo, có thể ánh xạ trong config bằng `"workflow_modules": {"my-effect.json": ["aivfx"]}`. Kiểm tra định dạng thực tế, vì chỉ đặt tên công cụ không chuyển đổi dữ liệu. Studio giới hạn tối đa 32 tệp nhận từ mỗi lần chạy và 256 MiB mỗi tệp.

Tham khảo [tài liệu workflow ComfyUI](https://docs.comfy.org/basic-concepts/workflow). Nếu cần tự cài, xem [hướng dẫn cài thủ công](https://docs.comfy.org/installation/manual_install). Chỉ dùng workflow và mã node mà bạn tin cậy.

<a id="render"></a>
## 7. Blender, FFmpeg và cách quản lý kết quả

### Chuỗi render thật

**GLB → Blender nền → BLEND và PNG → chuỗi PNG → FFmpeg → MP4**. Bạn không cần mở Blender thủ công để website render. Nếu Blender đang mở một cảnh khác, Studio dùng tiến trình nền riêng, nhập GLB vào cảnh mới và ghi vào thư mục tác vụ.

- **Lưu cảnh Blender** tạo `scene.blend` để mở sửa về sau.
- **Render ảnh PNG** tự lưu cảnh và tạo một ảnh RGBA. Nếu không thấy ảnh, mở `blender.log` trong mục kết quả. GLB có thể vẫn dùng được.
- **Xuất MP4** có ở Animation và Cutscene. Combo có tùy chọn ghép MP4 riêng như mục 4 bước 7. MP4 render bằng Blender trên website dài tối đa 4 giây, 24 fps và 512 px mỗi cạnh. Mốc thử là pha lê, 256 px, 1 giây, 12 fps. Sau khi ghép thành công, Studio xóa chuỗi khung tạm và giữ `cinematic.mp4`.
- Khung đầu tiên là 0. Đặt số giây × FPS thành số nguyên nếu cần thời lượng chính xác. Ví dụ 1 giây × 12 fps tạo khung 0 tới 11. Video H.264 của Studio không giữ alpha. Muốn ảnh trong suốt, dùng PNG. MP4 Cutscene không tự ghép các âm của Combo.
- Mở BLEND, kiểm tra camera, thế giới, ánh sáng và thời lượng. Chọn một tên khác khi lưu bản chỉnh sửa. Cảnh xuất là bản dựng từ GLB, không có toàn bộ dữ liệu tác giả của một dự án nhân vật phức tạp.
- **Blender MCP** là cầu nối giữa tác nhân và cửa sổ Blender tương tác. Website gọi Blender bằng dòng lệnh. Có thể chạy chức năng web mà không cần cài MCP.

### Ba công cụ đi cùng FFmpeg

| Tệp | Dùng để làm gì | Cần cho việc nào trong Studio? |
|---|---|---|
| `ffmpeg.exe` | Mã hóa, đổi định dạng, ghép chuỗi ảnh và xử lý luồng âm thanh | Bắt buộc nếu muốn xuất thêm OGG, ghép video render hoặc tạo gói chia sẻ chứa âm thanh/video |
| `ffprobe.exe` | Đọc codec, độ phân giải, số khung và thời lượng | Hữu ích để kiểm tra, người dùng không cần mở khi tạo preset |
| `ffplay.exe` | Trình phát đi kèm để nghe hoặc xem nhanh | Không bắt buộc cho giao diện web |

Nếu FFmpeg không có trong PATH, trên máy hiện tại mở PowerShell tại thư mục Studio và chạy lệnh sau. Thay tên thư mục tác vụ bằng ID của bạn.

```powershell
$ff = Resolve-Path ..\..\FFmpeg\bin
& "$ff\ffmpeg.exe" -version
& "$ff\ffprobe.exe" -v error -show_entries stream=codec_name,width,height,avg_frame_rate,nb_frames,duration -of json ".\exports\MA_TAC_VU\cinematic.mp4"
```

### Khi nào dùng ZIP nào?

- **ZIP đầy đủ** dành cho người tiếp tục làm dự án. Có thể chứa mô tả, log, cấu hình, tên ảnh đầu vào hoặc đường dẫn máy. Ảnh tham chiếu riêng không được gói mặc định. Giữ ảnh gốc ở nơi riêng nếu cần tái tạo.
- **Chia sẻ** tạo ZIP media trên máy rồi tải xuống. Bỏ mô tả dưới dạng JSON, nhật ký và tệp nguồn, mã hóa lại ảnh để loại metadata, bỏ metadata nguồn khỏi luồng âm/video. GLB tạo nội bộ được phép đi kèm. Không gửi file ra mạng. Kiểm tra nội dung trước khi chuyển vì chi tiết hiển thị trong hình, âm thanh hoặc video vẫn có thể riêng tư.
- **Thư viện** hiển thị tối đa 100 lần xuất gần nhất có cả manifest và ZIP. Tệp cũ hơn vẫn nằm trên đĩa. Xóa thư mục tác vụ là xóa luôn bản làm việc của nó.
- **Khôi phục** dùng khi ComfyUI đã lưu PNG nhưng Studio bị dừng trước khi đóng gói. Kiểm tra đường dẫn `comfy_output_dir`, vào Thư viện, nhấn Khôi phục cạnh tác vụ phù hợp. Studio so tiền tố, mã và đồ thị nhúng trong PNG với `workflow-executed.json`. Nó tạo thư mục mới, không ghi đè tệp cũ. Chức năng này không thể phục hồi một ảnh chưa sinh xong, video, âm thanh hoặc GLB.

<a id="git"></a>
## 8. Đưa lên Git và dùng máy mạnh hơn

### Có cần đưa cả skill và FFmpeg lên Git không?

**Không.** Nên dùng thư mục có `studio/app.py` làm gốc kho mã. Bản ZIP mã nguồn đi kèm đã tách phần mềm khỏi dữ liệu riêng và model. Đẩy kho Git chỉ chuyển mã. Để sử dụng phần cứng của máy khỏe, phải chạy chương trình trên máy khỏe hoặc điều khiển từ xa máy đó qua phương án truy cập riêng của bạn. GitHub Pages chỉ phục vụ phần tĩnh nên không chạy máy chủ Python, ComfyUI hay Blender của Studio này.

| Thành phần | Nên lưu trong Git? | Nếu bỏ thì sao? |
|---|---|---|
| `studio/`, `web/`, `workflows/`, `tests/`, `docs/`, các ví dụ công khai, file cài, README.md, LICENSE.md | Có | Chứa ứng dụng, giao diện, mẫu đồ thị, kiểm thử và hướng dẫn |
| `skills/fx-designer-studio/` | Có | Bước 9/9 của INSTALL-ALL.bat cài hướng dẫn cho Codex. Nếu muốn bỏ qua bước này, thêm `--no-skill`. Website hoạt động độc lập. |
| `skill/` nằm ngoài dự án | Không cần | Trùng nội dung với bản trong dự án. Đã đối chiếu và bỏ bản thừa |
| `engines/sfx-skill` | Cài riêng | Đây là mã tạo âm thanh thật cho SFX Advanced, khác skill hướng dẫn Codex. Bỏ thì SFX Designer nội bộ vẫn hoạt động |
| `engines/ComfyUI` và model | Cài riêng hoặc chuyển riêng theo quyền sử dụng | Thiếu chúng thì bốn mục AI không chạy được. Không ảnh hưởng combo theo mẫu |
| Material Maker, MengTo-Skills, music-skill | Không cần cho bản web cơ bản | Bộ công cụ bổ sung độc lập. Texture, Material và Music nội bộ vẫn có |
| FFmpeg, Blender | Cài ở máy đích | Chức năng xuất phụ thuộc chúng sẽ thiếu. GLB, WAV và PNG nội bộ vẫn tạo được |
| `.venv/`, `__pycache__/` | Không | Tạo mới trên máy đích, tránh đường dẫn Python cũ |
| `config.json`, `.env`, log, thông tin đăng nhập, `exports/`, `references/`, dữ liệu ComfyUI cá nhân | Không | Chỉ mang dữ liệu cần dùng qua kênh riêng. Git giữ `config.example.json` |

GitHub chặn tệp lớn hơn 100 MiB trong Git thông thường. Cả ba tệp EXE FFmpeg hiện tại đều vượt ngưỡng này. Tám tệp AI còn lớn hơn rất nhiều. Có thể chia sẻ liên kết tải chính thức và danh sách tên model thay cho sao chép vào Git. Xem [giới hạn kích thước của GitHub](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github) và [nguồn FFmpeg cho Windows](https://www.ffmpeg.org/download.html).

### A. Đưa mã lên GitHub từ thư mục sạch

1. Giải nén gói mã nguồn riêng ở nơi mới, chẳng hạn `D:\Git\FX-Studio`. Mở đúng thư mục chứa README.md và setup.py. Không dùng thư mục cha chứa FFmpeg. Không giải nén đè lên dự án đang chạy.
2. Tạo một repository trống trên tài khoản GitHub của bạn, ưu tiên Private khi chưa rà soát xong. Không cần thêm README thứ hai.
3. Mở PowerShell tại thư mục vừa giải nén. Chạy nhóm lệnh kiểm tra trước. Bản mã đã có .gitignore. Nó không xóa một tệp đã từng được Git theo dõi.

```powershell
git init -b main
git add -- .gitignore AGENTS.md LICENSE.md README.md config.example.json requirements.txt setup.py *.bat installer studio web workflows skills docs examples tests
git status --short
git diff --cached --stat
```

4. Đọc danh sách. Chỉ tiếp tục nếu không có mật khẩu, model, tài nguyên riêng, `config.json`, `.venv`, `engines` hoặc `exports`. Thay URL ví dụ bằng URL kho thật.

```powershell
git commit -m "Add FX Studio source and workflows"
git remote add origin https://github.com/TEN-TAI-KHOAN/TEN-KHO.git
git push -u origin main
```

Phần này chỉ là hướng dẫn. Không có kho nào được công khai hoặc đẩy lên mạng trong lần kiểm thử.

### B. Dựng máy thứ hai

**Khuyên dùng** · Clone hoặc giải nén kho mã rồi chạy INSTALL-ALL.bat. Bộ cài tự ghi skill và đường dẫn Studio vào hồ sơ người dùng. Xem [chi tiết về sao lưu skill và tùy chọn bỏ qua](CAI-DAT-MOT-LAN.md). Chạy START-ALL.bat để mở cả hai dịch vụ. Bỏ qua các bước thủ công bên dưới nếu dùng cách này. Không đưa .runtime lên Git.

#### Cài đặt thủ công

1. Cài Git và Python 3.12. Clone kho hoặc giải nén bản mã. Mở thư mục có `INSTALL.bat`. Nên dùng đường dẫn ổn định vì môi trường ảo và skill có thể ghi nhớ đường dẫn.
2. Chạy các lệnh sau. Nếu không dùng Git, bỏ hai dòng đầu và chuyển tới thư mục mã vừa giải nén.

```powershell
git clone https://github.com/TEN-TAI-KHOAN/TEN-KHO.git FX-Studio
Set-Location FX-Studio
.\INSTALL.bat
.\DOCTOR.bat
.\SELF-TEST.bat
.\START-STUDIO.bat
```

3. Nếu thiếu launcher `py` và lệnh `python` không trỏ đúng phiên bản, chạy `setup.py` bằng đường dẫn Python thực. Bản cài tạo `.venv`, cài NumPy và Pillow rồi tạo config.json từ file mẫu. Không sao chép .venv của máy cũ.
4. Tạo VFX 256 px để xác nhận phần cơ bản. Tiếp theo cài Blender và FFmpeg riêng. Thêm thư mục có `ffmpeg.exe` vào PATH của máy đích hoặc đặt ở vị trí tương đối `../../FFmpeg/bin` tính từ thư mục Studio. Khởi động lại cửa sổ lệnh để nhận PATH mới.
5. Nếu chưa nhận Blender, sửa đúng một trường `blender_path` trong config.json. Dùng dấu / để tránh viết sai dấu gạch chéo trong JSON. Ví dụ dưới đây cần thay bằng đường dẫn thật của máy đích.

```json
{
  "blender_path": "D:/Apps/Blender/blender.exe",
  "sfx_root": "",
  "comfy_url": "http://127.0.0.1:8188",
  "comfy_output_dir": "engines/ComfyUI/output",
  "comfy_timeout_seconds": 7200,
  "enable_codex_planner": false
}
```

6. Nếu cần SFX Advanced, chạy `.\FETCH-TOOLS.bat sfx-skill`. Nếu chỉ cần ComfyUI, chạy `.\FETCH-TOOLS.bat ComfyUI` để lấy mã, rồi dùng môi trường riêng theo [hướng dẫn cài ComfyUI](https://docs.comfy.org/installation/manual_install). Xem `docs/engine-versions.json` để tra các commit đã có trên máy thử. Không chạy FETCH-TOOLS không tham số nếu chỉ cần một thành phần. Lệnh tải nguồn không tải trọng số, không tự chọn driver và không bảo đảm đúng phiên bản đã thử.
7. Với ComfyUI cài bằng mã nguồn, có thể tạo môi trường ở `engines/ComfyUI/.venv`. Cài PyTorch tương thích phần cứng theo hướng dẫn chính thức vào **môi trường này** trước phần requirements của ComfyUI. Không cài đè lên .venv của Studio.

```powershell
py -3.12 -m venv .\engines\ComfyUI\.venv
$pyComfy = Resolve-Path .\engines\ComfyUI\.venv\Scripts\python.exe
# Dùng chính $pyComfy để cài PyTorch theo phần cứng trước dòng kế tiếp.
& $pyComfy -m pip install -r .\engines\ComfyUI\requirements.txt
& $pyComfy -m pip check
& $pyComfy -c "import torch; print(torch.__version__); print(torch.cuda.is_available())"
```

8. Nếu đã có môi trường khác, đặt `$env:COMFY_PYTHON = 'D:\DuongDan\python.exe'` trong cửa sổ PowerShell rồi chạy batch. Nếu dùng [ComfyUI Desktop](https://docs.comfy.org/installation/desktop/windows) hoặc portable riêng, mở trực tiếp phần mềm đó, xem đúng cổng và sửa `comfy_url` cùng thư mục output. Địa chỉ phải là HTTP trên chính máy, không thêm `/api` vào config. Studio tự nối phần này.
9. Chuyển đúng các nhóm model ở mục 6 qua ổ cứng ngoài nếu quyền sử dụng cho phép. Không chuyển token hoặc tài khoản. Có thể so SHA-256 hai bản của tệp lớn bằng `Get-FileHash -Algorithm SHA256 -LiteralPath 'đường-dẫn-tệp'` trên cả hai máy. Đối chiếu giấy phép từng model trước khi phân phối.
10. Mở ComfyUI, kiểm tra thiết bị trong log, thử SD 1.5 trước. Sau đó thử từng nhóm AI. Thử **Cutscene** với 12 khung rồi mới tăng chất lượng. Lệnh `START-COMFY.bat gpu` chỉ tác động ComfyUI. Blender dùng cài đặt Cycles của phiên render riêng. Muốn kiểm soát thiết bị render, mở scene.blend trong Blender, chọn thiết bị tương thích trong Preferences và Render Properties rồi chạy thử.
11. Với cách cài tối thiểu thủ công, chạy `.\INSTALL-SKILL.bat` nếu dùng Codex. Bản cài đầy đủ đã thực hiện bước này. Lệnh cài bản hướng dẫn vào hồ sơ người dùng rồi ghi `studio-root.txt`. Không lấy `studio-root.txt` từ máy cũ. Planner trên website là tùy chọn khác, chỉ hoạt động khi có CLI, đã đăng nhập, còn hạn mức, cấu hình bật và bạn xác nhận gửi dữ liệu.

### C. Chia việc giữa hai máy

Máy nhẹ có thể chọn màu, làm prototype, viết thông số và nghe thử. Chuyển file JSON và ảnh cần thiết bằng phương tiện riêng. Máy khỏe chạy Studio và ComfyUI tại chính nó, render rồi trả lại ZIP đầy đủ. Bạn cũng có thể điều khiển máy khỏe từ xa và mở localhost trong phiên máy khỏe. Địa chỉ 127.0.0.1 luôn chỉ máy đang mở trình duyệt. Không đổi Studio thành máy chủ công cộng. Chạy cùng một kho mã trên hai máy không làm chúng tự chia sẻ GPU.

<a id="fix"></a>
## 9. Chẩn đoán theo dấu hiệu

### Khi máy chậm hoặc nút Tạo bị khóa

Mở **Trạng thái engine** và xem địa chỉ, danh sách model, workflow. Chọn **Kiểm tra lại** sau khi sửa. Có thể dùng thêm `DOCTOR.bat`. Khi đang chạy một tác vụ, thời gian trên web là thời gian chờ và xử lý cộng lại, không phải phần trăm hoàn thành. Để xem đúng node bị chậm, mở ComfyUI và xem log máy chủ.

- Nếu cần ngắt, bấm **Dừng tác vụ AI** và xác nhận. Studio dùng mã ComfyUI ghi trong `comfy-job.json` để dừng riêng việc đó. Yêu cầu đã gửi có thể mất thời gian mới có hiệu lực nếu máy đang tính một lớp lớn. Đợi hàng đợi thực sự trống trước khi chạy tiếp.
- Nếu phiên ComfyUI khác chưa hỗ trợ dừng theo mã, mở hàng đợi của nó và tìm đúng tác vụ. Đóng trình duyệt, hết giờ polling hoặc tắt Studio không tự dừng ComfyUI. Đừng xóa cả hàng đợi để xử lý một việc.
- Studio chờ theo `comfy_timeout_seconds` trong `config.json`, giới hạn 60–7.200 giây. Nếu mất kết nối tạm thời, Studio thử lại việc đọc lịch sử, không gửi thêm một bản lệnh tạo. Khi hết thời gian, xem lịch sử ComfyUI hoặc thư mục output trước khi tạo lại.

| Hiện tượng | Kiểm tra và xử lý |
|---|---|
| Bấm batch rồi cửa sổ đóng, web không mở | Mở PowerShell ở thư mục ứng dụng và chạy `.\START-STUDIO.bat` để đọc lỗi. Kiểm tra Python, .venv và xem 8765 đã có phiên mở chưa |
| ComfyUI báo thiếu Python | Sửa `COMFY_PYTHON` hoặc cài môi trường riêng như mục 8. Không dùng Python của Studio để nạp model khi chưa cài đủ phụ thuộc AI |
| Web báo ComfyUI offline | Thử mở 8188. Kiểm tra cổng trong log và `comfy_url`. Nếu đổi config, chờ các tác vụ kết thúc, mở lại Studio, kiểm tra lại engine |
| Ô checkpoint trống | Kiểm tra thư mục models của đúng bản ComfyUI đang chạy. Đảm bảo tệp đã tải đủ. SD tích hợp không liệt kê checkpoint 3D và âm thanh |
| Lỗi `Value not in list` hoặc thiếu node | Đọc tên node và tên model. Kiểm tra đúng thư mục, tên đầy đủ, phiên bản. Workflow cần custom node sẽ không chạy với batch tắt custom node. Không cài gói ngẫu nhiên theo tên |
| Không nhận ảnh | Dùng PNG/JPEG/WebP đúng giới hạn. Chọn workflow có `__REFERENCE__`. Tệp T2V và SD15 text không nhận ảnh. Xóa ảnh cũ khi đổi sang mẫu chữ |
| Nút Tạo không phản hồi sau cập nhật | Lưu tệp đang xem. Nhấn Ctrl+F5 để nhận JS mới. Mở nâng cao, kiểm tra khoảng giá trị và nhập số theo định dạng của trình duyệt. Denoise nhận bước 0,01 |
| Máy chậm, RAM đầy, ổ C gần hết | Dừng tác vụ của mình. Giảm kích thước, số bước và khung. Dùng SD 1.5 cho ảnh hoặc preset cho combo. Chuyển Wan, SDXL và Hunyuan qua máy khỏe nếu thiếu bộ nhớ. Không cần tự tắt bộ nhớ ảo |
| Chỉ có GLB, thiếu BLEND/PNG | Kiểm tra nút xuất đã bật, đường dẫn Blender và `blender.log`. Giữ GLB để nhập lại. Tìm dòng lỗi đầu tiên trong log |
| Thiếu OGG, MP4 hoặc lỗi gói chia sẻ | Kiểm tra FFmpeg sau khi cài, mở lại máy chủ. Dùng `ffmpeg -version` nếu ở PATH. Với video kiểm tra encoder libx264, giới hạn thời lượng và FPS. Không xóa render-frames của lần lỗi trước khi điều tra |
| Ảnh AI đã có nhưng không thấy ZIP | Kiểm tra Thư viện → Khôi phục. Nếu thiếu metadata hoặc không phải PNG, sao lưu tệp từ output thủ công. Thư viện chỉ liệt kê gói hoàn tất và những mục có thể phục hồi |
| Codex planner không chạy | Bỏ chọn Codex để tạo preset ngay. Muốn dùng planner phải bật cấu hình, cài CLI, đăng nhập và có hạn mức. Nút đó không khởi động ComfyUI |
| Combo thiếu hình hoặc âm khi nhập game | Giải nén ZIP đầy đủ, giữ cấu trúc tên và kiểm tra mỗi đường dẫn trong timeline. Chỉ nhập GLB sẽ thiếu hiệu ứng và âm thanh |

### Những gì cần giữ khi báo lỗi

Ghi tên module, workflow, seed, kích thước, thời điểm và mã tác vụ. Ghi thêm phiên bản GPU/PyTorch và dòng lỗi đầu tiên. Xem `job.json`, `manifest.json`, `workflow-executed.json`, `blender.log` tùy loại. Lược bỏ đường dẫn riêng tư, mô tả nhạy cảm và dữ liệu tài khoản trước khi gửi. Chỉ dọn thư mục của lần tạo không cần nữa sau khi đã mở và kiểm tra bản sao.

<a id="test"></a>
## 10. Biên bản thử trên máy Windows ngày 26/12/2026

Máy thử dùng AMD Ryzen 5 7520U và khoảng 13,83 GiB RAM mà hệ thống nhận được. ComfyUI 0.50.0 dùng Python 3.12 và PyTorch CPU. Các tác vụ dưới đây đã gửi qua trình duyệt Chromium vào website thật, sau đó kiểm tra tệp trong exports. Thời gian chỉ phản ánh lần thử, có thể thay đổi theo lượng bộ nhớ đang dùng và trạng thái nạp model.

| Hạng mục | Kết quả ghi nhận |
|---|---|
| Tạo ảnh từ chữ bằng SD 1.5 | Có PNG 256 × 256 sau khoảng 64 giây xử lý tại ComfyUI. Hình xanh khá trừu tượng, chưa thể hiện chính xác pha lê mong muốn ở sáu bước |
| VFX theo ảnh kiếm | Tệp tham chiếu là ảnh Blender của combo. Đã nhận PNG 256 × 256 sau khoảng 64 giây. Biểu mẫu nhận Denoise 0,62 |
| Stable Audio Open | Đã nhận FLAC 44,1 kHz stereo dài 3,994 giây sau khoảng 85 giây. Có tín hiệu, đỉnh đo gần 0 dBFS. Chưa nghe đánh giá chất âm |
| Combo Băng Nguyệt | 4 nhịp, mỗi nhịp 12 khung. Có GLB, BLEND, PNG, WebP, WAV, OGG, timeline và ZIP. Kiểm tra liên kết hình và âm, tiêu đề GLB và dữ liệu WAV. Không cần model AI để tạo gói này |
| MP4 Combo tạo trên website | Đã bật ghép MP4 cùng Blender, render PNG và OGG. Chromium đọc được video H.264 512 × 512 ở 24 fps, 58 khung. FFprobe xác nhận hình và âm thanh AAC đều dài 2,416667 giây. ZIP đầy đủ có 44 tệp, kiểm tra CRC thành công. Đã sửa đỉnh âm thanh vượt 0 dB sau mã hóa AAC, phối lại từ WAV và đo được khoảng −1,69 dBFS. Bản tắt Blender cũng đã xuất được MP4 1,5 giây kèm âm thanh |
| Cutscene bằng Blender 5.3.1 và FFmpeg | Tệp H.264 256 × 256, yuv420p, 12 khung, 12 fps, đúng 1 giây. Đã kiểm tra khung 0–11 và keyframe của animation sau khi nhập GLB |
| Video SD 1.5 sáng dần rồi tắt | SD 1.5 tạo ảnh, ComfyUI ghép khung và lưu MP4 H.264 256 × 256, 12 khung ở 12 fps. Khoảng 106 giây xử lý. Đã nhận lại video trên Studio. Đây là biến đổi độ sáng của một ảnh, không đánh giá khả năng sinh chuyển động của Wan |
| Hunyuan 3D thử từ ảnh pha lê | ComfyUI đã nhận ảnh, nạp model và vào sampler. Sau 12 phút 20 giây vẫn chưa xong bước đầu. Bộ nhớ riêng đã cấp phát cho tiến trình có lúc xấp xỉ 14 GiB, không đồng nghĩa đang chiếm toàn bộ số đó trong RAM vật lý. Chủ động dừng để trả tài nguyên. **Chưa xuất được GLB bằng AI** |
| Wan 2.2 thử từ chữ và từ ảnh | Hai workflow 128 px được ComfyUI tiếp nhận. Đã thử nút hủy riêng từng mục khi đang chờ và xác nhận Hunyuan vẫn chạy. **Chưa kiểm chứng video Wan**, cả bản thử và bản đầy đủ |
| SDXL và máy dùng GPU | Nhận diện được checkpoint SDXL. Chưa chạy suy luận SDXL, chưa đo GPU hoặc thử một máy vật lý khác |

### Các thay đổi đã kiểm tra

- Sửa bước nhập Denoise, hiển thị thông số đầu ra tương ứng workflow, chọn đúng checkpoint SD, chọn workflow theo loại tệp và yêu cầu ảnh đầu vào.
- Bổ sung thông tin thời gian chờ AI, thử đọc lại lịch sử khi mạng nội bộ gián đoạn, mô tả lỗi node và dừng đúng mã tác vụ.
- Đặt FPS trước lúc nhập GLB, thống nhất cách làm tròn số khung giữa trình duyệt và Blender, xác nhận dãy khung trước khi ghép MP4.
- Chín kiểm thử hồi quy trong `tests/test_studio.py` và bộ kiểm thử ngoại tuyến `tests/smoke.py` đã chạy thành công. Một số bài hồi quy dùng dữ liệu thử hoặc thay thế chương trình bên ngoài để kiểm tra logic. Bảng trên tách riêng các lần chạy thật.

### Dọn và lưu trữ

Đã so nội dung trước khi bỏ thư mục skill ngoài và bản nén skill trùng. Giữ bản hướng dẫn trong `skills/fx-designer-studio/`. Đã dọn chín tệp Python cache có mã nguồn tương ứng. Giữ FFmpeg, năm bộ công cụ trong engines, tám tệp trọng số, cấu hình riêng, bản cài Python và các gói đã tạo. Không tự xóa thư viện model, tệp người dùng hoặc thư mục thiết lập của Blender. Đã chuyển nhật ký cũ của hai lần bị gián đoạn và các bản thử trung gian vào `backups/2026-12-26-cleanup/unfinished-and-test-jobs.zip` trên máy thử. Bản ZIP mã nguồn để chuyển máy không chứa môi trường riêng, bản sao lưu và model. Đã giải nén gói mã ở thư mục tạm và chạy kiểm thử với Python đã có sẵn, chưa thử cài mới trên phần cứng khác.

**Thứ tự nên thử ở máy đích** là VFX Designer → Combo không render → OGG → Cutscene MP4 → SD 1.5 → Stable Audio → Hunyuan hoặc Wan. Làm từng bài và xem đúng tệp đầu ra trước khi tăng kích thước. Cách này giúp khoanh vùng lỗi theo chương trình cần dùng.
