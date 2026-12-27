# ComfyUI local API workflows

Studio dùng `/prompt`, `/history/{prompt_id}`, `/upload/image`, `/view`. Text/img2img SD 1.x/SDXL có graph built-in, không cần copy JSON. Hunyuan3D 2.1 shape có API graph `hunyuan3d-2.1-shape.json`, được dựng theo template chính thức https://github.com/Comfy-Org/workflow_templates/blob/main/templates/3d_hunyuan3d-v2.1.json; yêu cầu `hunyuan_3d_v2.1.safetensors` và core nodes tương thích. Chỉ dựng shape, không texture/rig. Prompt text không ảnh hưởng graph Hunyuan này.

## Thêm workflow riêng

Trong ComfyUI, mở workflow tin cậy, cài model/nodes theo tài liệu tác giả, chạy thử. Export **API format** (không phải canvas editor format). File dạng dictionary node ID -> `class_type` và `inputs`. Đặt trong thư mục này, tên `.json` đơn giản. Thay những giá trị cần đổi bằng placeholder literal:

| Placeholder | Input |
|---|---|
| `__PROMPT__` | text positive |
| `__NEGATIVE__` | negative |
| `__REFERENCE__` | LoadImage `image`; bắt buộc upload nếu graph có token này |
| `__SEED__` | số nguyên |
| `__WIDTH__`, `__HEIGHT__` | kích thước vuông UI |
| `__STEPS__`, `__CFG__`, `__DENOISE__` | thông số sampler |
| `__CHECKPOINT__` | tên model chọn trong UI Image Designer |
| `__PREFIX__` | prefix output riêng của job |

Placeholder số cần viết dưới dạng string JSON, adapter sẽ thay bằng số trước khi submit. Ví dụ `"seed":"__SEED__"`. Custom graph có thể không cần prompt; UI/manifest báo nếu thiếu `__PROMPT__`. Chỉ graph có `__REFERENCE__` mới chấp nhận ảnh upload. Thêm SaveImage / SaveGLB / SaveAudio / video save node tương ứng. Output cần có record filename/subfolder/type trong history. Các custom node có schema khác có thể cần adapter mới. `comfy_output_dir` cho phép fallback file cục bộ nếu `/view` không phục vụ GLB; đường dẫn phải trỏ tới thư mục output chính xác, không cấp quyền toàn ổ đĩa.

Model/video/audio/texture generation khác không được đóng gói weights hay nodes. Không dùng file workflow lạ (node có thể thực thi code). Chọn workflow từ UI sau Refresh engine; mở advanced để đổi seed, steps, denoise. Nếu lỗi node/VRAM, mở ComfyUI để kiểm tra logs, giảm độ phân giải hoặc dùng model nhẹ hơn. Studio không hủy job toàn server vì có thể làm gián đoạn job khác; timeout chỉ ngừng polling.
