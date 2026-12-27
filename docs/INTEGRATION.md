# Quy trình tích hợp và kiểm thử game

1. Chốt loại asset, pivot, đơn vị, màu, transparency, fps, hit point, thời lượng và platform. Ưu tiên tham chiếu rõ ràng và quyền sử dụng.
2. Tạo riêng VFX, sprite, âm thanh, model. Với SFX phức tạp đọc SKILL.md upstream. Tạo âm thanh mono cho không gian 3D nếu engine cần; preset mặc định stereo. Mở WAV nghe trên tai nghe/loa, kiểm tra khi phát liên tiếp, đừng coi peak/RMS là LUFS hoặc true peak. Đối với upstream sử dụng check.json và audition.html.
3. Với Blender: dùng GLB import; sửa UV/topology/material, tạo rig thật, bake animation và texture PBR; kiểm tra render, export lại GLB. Preview canvas không thể xác minh rig skinned hoặc textured AI mesh.
4. Timeline: seconds, `events[].time` là thời điểm trigger; `spriteMeta` là grid row-major, `sfx` là clip; cameraShake là gợi ý. Runtime thực hiện animation, sprite/shader, audio, camera bằng game clock. Không dùng timestamp làm hit detection bảo mật trên multiplayer. Tách gameplay/physics với VFX.
5. Unity dùng Sprite Editor multiple/grid, AudioClip import, glTF package theo engine version. Unreal dùng glTF import hoặc Blender FBX khi phù hợp; kiểm tra texture sRGB/linear. Godot nhập GLB và Texture2D/SpriteFrames. Web dùng Three.js GLTFLoader + AnimationMixer, texture atlas + WebAudio.
6. Kiểm tra texture alpha trên nền đen/trắng, normal map Y direction, scale, animation transition, thời gian load, dung lượng, FPS trên thiết bị mục tiêu, giới hạn đồng thời audio. Sau khi duyệt mới copy asset vào project; không ghi đè bản cũ.
7. Đọc license model, node, recording và asset bên thứ ba; đưa credit nếu yêu cầu. Output procedural được tạo từ công thức trong Studio, không sử dụng asset bên ngoài. Model AI/recording có license riêng.
