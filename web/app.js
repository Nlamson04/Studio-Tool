"use strict";
const $ = (id) => document.getElementById(id);
function el(tag, text, cls) {
  let n = document.createElement(tag);
  if (text != null) n.textContent = text;
  if (cls) n.className = cls;
  return n;
}
function btn(label, action, symbol = "", cls = "") {
  const b = el("button", label, cls);
  if (symbol) b.prepend(icon(symbol));
  b.onclick = action;
  return b;
}
function tool(parent, symbol, label, action) {
  const b = btn("", action, symbol, "square");
  b.title = label;
  b.setAttribute("aria-label", label);
  parent.append(b);
  return b;
}
const groups = [
  [
    "Hình ảnh",
    {
      vfx: "VFX Designer",
      sprite: "Sprite Designer",
      texture: "Texture Designer",
      material: "Material Designer",
      image: "Tạo ảnh",
      aivfx: "VFX & Video",
    },
  ],
  [
    "3D & chuyển động",
    {
      "3d": "3D Designer",
      animation: "Animation",
      cutscene: "Cutscene",
      combo: "Combo Designer",
      ai3d: "Ảnh sang 3D",
    },
  ],
  [
    "Âm thanh",
    {
      sfx: "SFX Designer",
      "sfx-upstream": "SFX Advanced",
      music: "Music Designer",
      aisfx: "Tạo âm thanh",
    },
  ],
];
const names = Object.assign({}, ...groups.map((g) => g[1]));
const styles = {
  fire: "Lửa",
  ice: "Băng",
  arcane: "Huyền thuật",
  shadow: "Bóng tối",
  nature: "Thiên nhiên",
  lightning: "Điện",
  holy: "Ánh sáng",
  blood: "Đỏ thẫm",
  water: "Nước",
};
const effects = {
  nova: "Vòng lửa",
  slash: "Vệt chém",
  ring: "Vòng sáng",
  impact: "Va chạm",
  lightning: "Tia sét",
  fire: "Ngọn lửa",
  smoke: "Khói",
  aura: "Hào quang",
  portal: "Cổng năng lượng",
  spark: "Tia lửa",
  beam: "Chùm sáng",
};
const presets = [
  ["nova", "fire", "Solar Flare"],
  ["slash", "ice", "Frost Slash"],
  ["portal", "arcane", "Void Portal"],
  ["impact", "holy", "Sunburst"],
  ["aura", "nature", "Soul Aura"],
  ["lightning", "lightning", "Thunder"],
  ["fire", "blood", "Inferno"],
  ["beam", "water", "Pulse"],
];
const formats = {
  vfx: "PNG · RGBA",
  sprite: "PNG · WebP",
  combo: "GLB · PNG · WAV",
  image: "Ảnh",
  ai3d: "GLB",
  aivfx: "Ảnh / Video",
  aisfx: "Audio",
  texture: "PNG · PBR",
  material: "PNG · PBR",
};
const defaults = {
  style: "arcane",
  kind: "slash",
  model: "sword",
  material: "stone",
  size: 512,
  seed: 42,
  duration: 2.4,
  intensity: 0.85,
  frames: 16,
  fps: 24,
  variants: 3,
  steps: 28,
  cfg: 7,
  denoise: 0.62,
  checkpoint: "",
  workflow: "builtin",
  negative: "blurry, watermark, text, low quality",
  palette_reference: false,
  codex_plan: false,
  blender: false,
  render: false,
  video: false,
  ogg: false,
};
let active = "vfx",
  state,
  engine = {},
  jobs = [],
  busy = false,
  cleanup = null,
  timelineStop = null,
  viewVersion = 0,
  reference = null,
  reading = false,
  readVersion = 0,
  scale = 1,
  timer,
  revision = 0,
  shown = false,
  online = false;
const isAI = (key = active) =>
  ["image", "ai3d", "aivfx", "aisfx"].includes(key);
const has3D = () =>
  ["3d", "animation", "cutscene", "combo", "ai3d"].includes(active);
const hasAudio = () =>
  ["sfx", "sfx-upstream", "music", "combo"].includes(active);
const error = (e) => ($("error").textContent = e?.message || e || "");
async function json(url, init) {
  let r = await fetch(url, init),
    d;
  try {
    d = await r.json();
  } catch {
    throw Error("HTTP " + r.status);
  }
  if (!r.ok) throw Error(d.error || "HTTP " + r.status);
  return d;
}
const post = (url, obj) =>
  json(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(obj),
  });
function drawer(open) {
  document.body.classList.toggle("menu", open);
  $("shade").hidden = !open;
  $("menu").setAttribute("aria-expanded", open);
}
$("menu").onclick = () => drawer(!document.body.classList.contains("menu"));
$("shade").onclick = () => drawer(false);
for (const [group, items] of groups) {
  $("nav").append(el("h3", group));
  for (const [k, n] of Object.entries(items)) {
    const b = btn(
      n,
      () => {
        if (!busy) {
          drawer(false);
          select(k);
          if (innerWidth <= 720) window.scrollTo(0, 0);
        }
      },
      k,
    );
    b.dataset.key = k;
    if (isAI(k)) b.append(el("small", "AI"));
    $("nav").append(b);
  }
}
function select(k) {
  revision++;
  active = k;
  scale = 1;
  shown = false;
  clearTimeout(timer);
  state = {
    ...defaults,
    ...(k === "vfx" ? { style: "fire", kind: "nova" } : {}),
    ...(k === "combo" ? { frames: 12 } : {}),
    ...(k === "aisfx" ? { negative: "speech, music, background noise" } : {}),
  };
  clearRef();
  $("prompt").value = "";
  $("advanced").open = false;
  $("scroll").scrollTop = 0;
  error("");
  $("title").textContent = names[k];
  $("format").textContent = formats[k] || (hasAudio() ? "WAV · 48 kHz" : "GLB");
  for (const b of $("nav").querySelectorAll("button"))
    b.setAttribute("aria-pressed", b.dataset.key === k);
  fields();
  draft();
  shelf();
}
function field(k, label, opts, extra = false, half = false) {
  const parent = $(extra ? "extra" : "fields"),
    wrap = el("div", null, half ? "half" : "wide"),
    lab = el("label", label);
  lab.htmlFor = "field-" + k;
  let f;
  if (opts && typeof opts === "object" && !Array.isArray(opts)) {
    f = el("select");
    for (const [value, text] of Object.entries(opts))
      f.append(new Option(text, value));
    if (!f.length) {
      f.append(new Option("Chưa có lựa chọn", ""));
      f.disabled = true;
    }
    if (!Object.hasOwn(opts, state[k])) state[k] = f.value;
  } else {
    f = el("input");
    f.type = k === "negative" ? "text" : k === "intensity" ? "range" : "number";
    if (opts) [f.min, f.max, f.step] = opts;
  }
  f.id = lab.htmlFor;
  f.value = state[k];
  const row = el("div", null, "field-row");
  row.append(f);
  wrap.append(lab, row);
  parent.append(wrap);
  if (k === "seed")
    tool(row, "shuffle", "Seed ngẫu nhiên", () => {
      f.value = crypto.getRandomValues(new Uint32Array(1))[0];
      f.oninput();
    });
  if (k === "intensity") lab.append(el("b", Math.round(state[k] * 100) + "%"));
  f.oninput = () => {
    state[k] = typeof defaults[k] === "number" ? Number(f.value) : f.value;
    if (k === "intensity")
      lab.lastChild.textContent = Math.round(state[k] * 100) + "%";
    if (k === "workflow") {
      state.checkpoint = "";
      fields();
    }
    if (k === "frames" && active === "sprite") {
      state.size = Math.min(state.size, state.frames > 16 ? 384 : 512);
      resolution();
    }
    changed();
  };
  return f;
}
function toggle(k, label, disabled = false) {
  const l = el("label"),
    f = el("input");
  f.type = "checkbox";
  f.disabled = disabled;
  if (disabled) state[k] = false;
  f.checked = state[k];
  f.onchange = () => {
    state[k] = f.checked;
    changed();
  };
  f.id = "toggle-" + k;
  l.append(f, el("span", label));
  $("toggles").append(l);
}
function palette() {
  const w = el("div", null, "wide"),
    l = el("label", "Bảng màu"),
    r = el("div", null, "swatches");
  l.append(el("b", styles[state.style]));
  for (const [key, label] of Object.entries(styles)) {
    const b = btn(
      "",
      () => {
        state.style = key;
        for (let a of r.children) a.setAttribute("aria-pressed", a === b);
        l.lastChild.textContent = label;
        changed();
      },
      "",
      key,
    );
    b.setAttribute("aria-pressed", state.style === key);
    b.title = label;
    b.setAttribute("aria-label", label);
    r.append(b);
  }
  w.append(l, r);
  $("fields").append(w);
}
function resolution() {
  let w = $("res");
  if (!w) {
    w = el("div", null, "wide");
    w.id = "res";
    $("fields").append(w);
  }
  const row = el("div", null, "segments");
  let sizes =
    active === "sprite" && state.frames > 16
      ? [128, 256, 384]
      : ["sprite", "combo"].includes(active)
        ? [128, 256, 512]
        : [128, 256, 512, 768, 1024];
  for (let n of sizes) {
    let b = btn(String(n), () => {
      state.size = n;
      resolution();
      changed();
    });
    b.setAttribute("aria-pressed", n === state.size);
    row.append(b);
  }
  w.replaceChildren(el("label", "Độ phân giải (px)"), row);
}
function workflow() {
  return (engine.catalog || []).find((x) => x.name === state.workflow);
}
function fields() {
  for (const x of ["fields", "extra", "toggles"]) $(x).replaceChildren();
  let ai = isAI(),
    hint = "",
    canRef = true,
    canPrompt = true;
  if (ai) {
    let items = (engine.catalog || []).filter((x) =>
      x.modules.includes(active),
    );
    if (active === "aivfx")
      items.sort(
        (a, b) =>
          Number(a.tokens.includes("REFERENCE")) -
          Number(b.tokens.includes("REFERENCE")),
      );
    const options = Object.fromEntries(
      items.map((x) => [x.name, x.name.replace(".json", "")]),
    );
    field(
      "workflow",
      "Workflow",
      active === "image" ? { builtin: "SD 1.x / SDXL", ...options } : options,
    );
    const builtin = state.workflow === "builtin",
      tokens = workflow()?.tokens || [];
    const has = (k) => builtin || tokens.includes(k);
    if (has("CHECKPOINT")) {
      let checks = (builtin ? engine.sd_checkpoints : engine.checkpoints) || [];
      field(
        "checkpoint",
        "Checkpoint",
        Object.fromEntries(
          checks.map((v) => [v, v.replace(".safetensors", "")]),
        ),
      );
    } else state.checkpoint = "";
    if (has("WIDTH") || active === "ai3d") resolution();
    canRef = has("REFERENCE");
    canPrompt = has("PROMPT");
    if (has("NEGATIVE")) field("negative", "Loại trừ", null, true);
    if (has("STEPS")) field("steps", "Số bước", [4, 60, 1], true, true);
    if (has("CFG")) field("cfg", "CFG", [1, 15, 0.5], true, true);
    if (has("DENOISE")) field("denoise", "Denoise", [0.05, 1, 0.01], true);
    hint = engine.comfyui_running
      ? "Workflow chạy trên ComfyUI cục bộ."
      : `Mở ComfyUI tại ${engine.comfy_url || "http://127.0.0.1:8188"} rồi kiểm tra lại engine.`;
    if (active === "ai3d")
      hint += " Kích thước chỉ áp dụng khi render Blender.";
  } else {
    if (["vfx", "sfx", "sfx-upstream", "sprite"].includes(active)) {
      const kinds = { ...effects };
      if (active !== "vfx") delete kinds.nova;
      field("kind", "Loại hiệu ứng", kinds);
    }
    if (has3D())
      field("model", "Mô hình", {
        sword: "Kiếm",
        crystal: "Pha lê",
        shield: "Khiên",
        staff: "Trượng",
        potion: "Bình thuốc",
        portal: "Cổng",
        orb: "Quả cầu",
        mannequin: "Hình nhân",
      });
    if (["texture", "material"].includes(active))
      field("material", "Vật liệu", {
        stone: "Đá",
        metal: "Kim loại",
        wood: "Gỗ",
        lava: "Dung nham",
        fabric: "Vải",
        crystal: "Pha lê",
        reference: "Ảnh tham chiếu",
      });
    if (active !== "music") palette();
    if (["vfx", "sprite", "combo", "sfx"].includes(active))
      field("intensity", "Cường độ", [0, 1, 0.01]);
    if (!["sfx", "sfx-upstream", "music"].includes(active)) resolution();
    if (["combo", "sprite"].includes(active))
      field(
        "frames",
        "Số khung",
        [4, active === "combo" ? 12 : 24, 1],
        false,
        true,
      );
    if (["combo", "sprite", "animation", "cutscene"].includes(active))
      field("fps", "FPS", [12, 30, 1], false, true);
    if (hasAudio() || ["animation", "cutscene"].includes(active))
      field(
        "duration",
        active === "music" ? "Mỗi ô nhịp (giây)" : "Thời lượng (giây)",
        [active === "combo" ? 1.5 : active === "music" ? 1 : 0.25, 8, 0.05],
      );
    if (["sfx", "sfx-upstream"].includes(active))
      field("variants", "Số biến thể", [1, 5, 1]);
    if (!["sfx", "music", "sfx-upstream"].includes(active))
      toggle("palette_reference", "Lấy màu từ ảnh tham chiếu");
    toggle(
      "codex_plan",
      "Gửi mô tả và ảnh cho Codex để chọn preset",
      !(engine.codex && engine.codex_planner_enabled),
    );
    hint =
      "Mô tả được lưu làm ghi chú. Bật Codex nếu muốn chọn preset theo mô tả.";
  }
  field("seed", "Seed", [0, 4294967295, 1]);
  if (has3D()) {
    toggle("blender", "Lưu cảnh Blender", !engine.blender);
    toggle("render", "Render ảnh PNG", !engine.blender);
    if (active === "combo")
      toggle("video", "Ghép MP4 hiệu ứng và âm thanh", !engine.ffmpeg);
    if (["animation", "cutscene"].includes(active))
      toggle(
        "video",
        "Xuất MP4 (≤ 4 giây, ≤ 24 fps)",
        !engine.blender || !engine.ffmpeg,
      );
  }
  if (hasAudio()) toggle("ogg", "Xuất thêm OGG", !engine.ffmpeg);
  $("helper").textContent = hint;
  $("prompt-label").textContent = ai ? "Mô tả" : "Mô tả (tùy chọn)";
  $("prompt").placeholder = ai
    ? "Mô tả tài nguyên cần tạo…"
    : "Ghi chú ý tưởng cho tài nguyên…";
  $("prompt").hidden = $("prompt-label").hidden = !canPrompt;
  $("refbox").hidden = !canRef;
  if (!canRef) clearRef();
  effective();
}
function effective() {
  let n = state.size,
    info = "";
  if (active === "music")
    info = "Bản lặp 4 ô nhịp · " + (state.duration * 4).toFixed(2) + " giây";
  if (active === "combo")
    info =
      n +
      " px · Tối đa " +
      state.frames +
      " khung/nhịp · Đòn cuối " +
      Math.min(
        state.frames,
        Math.floor(0.32 * state.duration * state.fps + 1e-8),
      ) +
      " khung";
  if (active === "sprite")
    info = n + " px/khung · " + (state.frames / state.fps).toFixed(2) + " giây";
  if (state.video)
    info =
      "MP4 · " +
      (active === "combo" ? 512 : Math.min(n, 512)) +
      " px · " +
      state.fps +
      " fps · " +
      Math.round(state.duration * state.fps) +
      " khung";
  if (state.video && active === "combo")
    info +=
      state.blender || state.render
        ? " · Render 3D từng khung"
        : " · Không kèm mô hình";
  if (state.workflow === "sd15-vfx-video-pulse.json")
    info =
      state.size +
      " × " +
      state.size +
      " px · Ảnh AI sáng dần rồi tắt · 1 giây";
  if (state.workflow.startsWith("wan22"))
    info = state.workflow.endsWith("-preview.json")
      ? "128 × 128 px · 5 khung · 8 fps · Thử nhanh"
      : "512 × 320 px · 33 khung · 16 fps";
  if (state.workflow.startsWith("hunyuan3d"))
    info = state.workflow.endsWith("-preview.json")
      ? "Lưới thử · 512 latent · octree 48"
      : "Lưới đầy đủ · 4096 latent · octree 256";
  if (state.workflow.startsWith("stable-audio")) info = "Âm thanh · 4 giây";
  if (isAI() && online && !engine.comfyui_running)
    info = "Chạy START-COMFY.bat rồi kiểm tra lại engine.";
  if (
    state.workflow === "builtin" &&
    active === "image" &&
    engine.comfyui_running &&
    !state.checkpoint
  )
    info =
      "Không tìm thấy checkpoint SD 1.x hoặc SDXL. Kiểm tra lại model hoặc chọn workflow khác.";
  if (state.palette_reference && !reference) info = "Thêm ảnh để lấy màu.";
  $("effective").textContent = info;
  $("generate").disabled =
    busy ||
    reading ||
    (isAI() &&
      (!engine.comfyui_running ||
        !state.workflow ||
        (state.workflow === "builtin" && !state.checkpoint)));
}
function clearRef() {
  readVersion++;
  reference = null;
  reading = false;
  $("reference").value = "";
  $("ref-preview").hidden = $("clear-ref").hidden = true;
  $("ref-text").hidden = false;
}
function readRef(f) {
  clearRef();
  if (!f) {
    effective();
    return;
  }
  if (
    f.size > 12 * 1024 * 1024 ||
    !["image/png", "image/jpeg", "image/webp"].includes(f.type)
  ) {
    error("Chọn ảnh PNG, JPEG hoặc WebP tối đa 12 MB.");
    effective();
    return;
  }
  reading = true;
  effective();
  let version = readVersion,
    r = new FileReader();
  r.onload = () => {
    if (version !== readVersion) return;
    reading = false;
    reference = r.result;
    $("ref-preview").src = reference;
    $("ref-preview").hidden = $("clear-ref").hidden = false;
    $("ref-text").hidden = true;
    changed();
  };
  r.onerror = () => {
    if (version === readVersion) {
      clearRef();
      error("Không đọc được ảnh.");
      effective();
    }
  };
  r.readAsDataURL(f);
}
$("reference").onchange = () => readRef($("reference").files[0]);
$("clear-ref").onclick = () => {
  clearRef();
  changed();
};
$("drop").ondragover = (e) => e.preventDefault();
$("drop").ondrop = (e) => {
  e.preventDefault();
  if (!busy) readRef(e.dataTransfer.files[0]);
};
function download(f, label) {
  let a = el("a", label || f.name);
  a.href = f.url;
  a.download = f.name.split("/").at(-1);
  return a;
}
function ext(f) {
  return f.name.split(".").at(-1).toLowerCase();
}
const images = ["png", "jpg", "jpeg", "webp"],
  audios = ["wav", "ogg", "mp3", "flac"],
  videos = ["mp4", "webm"];
function cleanStage() {
  viewVersion++;
  if (cleanup) cleanup();
  cleanup = null;
  if (timelineStop) timelineStop();
  timelineStop = null;
  for (let a of $("stage").querySelectorAll("audio,video")) a.pause();
  $("stage").replaceChildren();
}
async function preview(f) {
  cleanStage();
  setZoom(1);
  $("mode").textContent = f.name;
  $("dimensions").textContent = sizeLabel(f.bytes);
  $("zoom").hidden = !images.includes(ext(f));
  let mark = viewVersion;
  try {
    if (images.includes(ext(f))) {
      let i = el("img");
      i.onload = () => {
        if (mark === viewVersion)
          $("dimensions").textContent =
            i.naturalWidth + " × " + i.naturalHeight + " px";
      };
      i.className = "asset";
      i.src = f.url;
      i.alt = f.name;
      $("stage").append(i);
    } else if (audios.includes(ext(f))) {
      let a = el("audio");
      a.controls = true;
      a.src = f.url;
      $("stage").append(a);
    } else if (videos.includes(ext(f))) {
      let v = el("video");
      v.controls = true;
      v.src = f.url;
      $("stage").append(v);
    } else if (ext(f) === "glb") {
      let host = el("div");
      host.className = "glb-host";
      $("stage").append(host);
      let stop = await FXViewer.mount(host, f.url);
      if (mark !== viewVersion) stop();
      else cleanup = stop;
    } else $("stage").append(el("div", f.name + " · tải file để mở", "empty"));
  } catch (e) {
    if (mark === viewVersion)
      $("stage").replaceChildren(
        el("div", e.message + " · mở GLB trong Blender", "empty"),
      );
  }
}
function sizeLabel(n) {
  return n >= 1048576
    ? (n / 1048576).toFixed(1) + " MB"
    : Math.ceil(n / 1024) + " KB";
}
async function timeline(files, f) {
  let ticket = revision,
    t = await json(f.url);
  if (ticket !== revision) return;
  let byName = Object.fromEntries(files.map((x) => [x.name, x]));
  if (!t.events?.length) return;
  let panel = $("timeline");
  panel.hidden = false;
  panel.replaceChildren();
  let bar = el("div", undefined, "timeline-controls"),
    play = el("button", "▶ Phát combo"),
    stop = el("button", "Dừng"),
    timer = el("span", "0.00 s", "muted"),
    track = el("div", undefined, "track");
  bar.append(play, stop, timer);
  for (let e of t.events)
    track.append(el("span", e.time.toFixed(2) + "s · " + e.name));
  panel.append(bar, track);
  stop.onclick = () => {
    if (timelineStop) timelineStop();
  };
  play.onclick = async () => {
    cleanStage();
    $("zoom").hidden = true;
    $("mode").textContent = "Combo";
    $("dimensions").textContent = t.duration + " s";
    let version = viewVersion;
    let canvas = el("canvas");
    canvas.width = 768;
    canvas.height = 540;
    $("stage").append(canvas);
    let ctx = canvas.getContext("2d"),
      ac,
      raf = 0,
      sources = [],
      stopped = false;
    timelineStop = () => {
      stopped = true;
      cancelAnimationFrame(raf);
      sources.forEach((s) => {
        try {
          s.stop();
        } catch {}
      });
      if (ac) ac.close().catch(() => {});
    };
    try {
      ac = new (window.AudioContext || window.webkitAudioContext)();
      await ac.resume();
      let events = await Promise.all(
        t.events.map(async (e) => {
          let im = new Image(),
            meta = await json(byName[e.spriteMeta].url);
          im.src = byName[e.sprite].url;
          await im.decode();
          let sound = await ac.decodeAudioData(
            await (await fetch(byName[e.sfx].url)).arrayBuffer(),
          );
          return { ...e, im, meta, sound };
        }),
      );
      if (stopped || version !== viewVersion) return;
      let start = ac.currentTime + 0.12;
      for (let e of events) {
        let src = ac.createBufferSource(),
          gain = ac.createGain();
        src.buffer = e.sound;
        gain.gain.value = 0.34;
        src.connect(gain).connect(ac.destination);
        src.start(start + e.time);
        sources.push(src);
      }
      function frame() {
        if (stopped || version !== viewVersion) return;
        let dt = Math.max(0, ac.currentTime - start);
        timer.textContent = dt.toFixed(2) + " s";
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        for (let e of events) {
          let local = dt - e.time;
          if (local < 0 || local >= e.meta.duration) continue;
          let i = Math.min(e.meta.frames - 1, Math.floor(local * e.meta.fps)),
            x = (i % e.meta.columns) * e.meta.frameWidth,
            y = Math.floor(i / e.meta.columns) * e.meta.frameHeight;
          ctx.drawImage(
            e.im,
            x,
            y,
            e.meta.frameWidth,
            e.meta.frameHeight,
            124,
            10,
            520,
            520,
          );
        }
        if (dt < t.duration) raf = requestAnimationFrame(frame);
        else timelineStop();
      }
      frame();
    } catch (e) {
      $("error").textContent = "Preview: " + e.message;
      if (timelineStop) timelineStop();
    }
  };
}

function setZoom(n) {
  scale = Math.max(0.25, Math.min(n, 3));
  $("percent").textContent = Math.round(scale * 100) + "%";
  const img = $("stage").querySelector("img");
  if (img) img.style.transform = "scale(" + scale + ")";
}
$("plus").onclick = () => setZoom(scale + 0.25);
$("minus").onclick = () => setZoom(scale - 0.25);
$("percent").onclick = () => setZoom(1);
$("grid").onclick = () =>
  $("grid").setAttribute("aria-pressed", $("view").classList.toggle("dotted"));
let background = 0;
$("bg").onclick = () => {
  $("view").dataset.bg = String((background = (background + 1) % 3));
};
$("full").onclick = () => document.body.classList.toggle("focus");
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape" && !$("dialog").open) {
    document.body.classList.remove("focus");
    drawer(false);
  }
});
const sample = (kind, style, seed = 42, intensity = 0.85, size = 128) =>
  ["/api/preview", kind, style, seed, intensity, size].join("/");
function changed() {
  error("");
  effective();
  if (shown) {
    revision++;
    shown = false;
    shelf();
  }
  for (let b of $("results").querySelectorAll("[data-kind]"))
    b.setAttribute(
      "aria-pressed",
      b.dataset.kind === state.kind && b.dataset.style === state.style,
    );
  clearTimeout(timer);
  timer = setTimeout(draft, 150);
}
function draft() {
  if (shown || busy) return;
  cleanStage();
  $("timeline").hidden = true;
  $("dimensions").textContent = "";
  $("zoom").hidden = true;
  $("mode").textContent = "";
  let title = names[active],
    text = "";
  if (["vfx", "sprite", "combo"].includes(active)) {
    let kind = active === "combo" ? "slash" : state.kind;
    let img = el("img");
    img.className = "draft";
    img.alt = effects[kind];
    img.draggable = false;
    const mark = viewVersion;
    img.onerror = () => {
      if (mark === viewVersion)
        error("Không thể xem trước. Kiểm tra lại thông số.");
    };
    if (
      !Number.isInteger(state.seed) ||
      state.seed < 0 ||
      state.seed > 4294967295
    ) {
      error("Seed phải là số nguyên từ 0 đến 4294967295.");
      return;
    }
    img.src = sample(
      kind,
      state.style,
      state.seed,
      state.intensity,
      Math.min(state.size, 512),
    );
    $("stage").append(img);
    setZoom(scale);
    $("dimensions").textContent = state.size + " × " + state.size + " px";
    $("zoom").hidden = false;
    $("mode").textContent =
      active === "vfx" && !state.palette_reference && !state.codex_plan
        ? "Xem trước"
        : "Minh họa preset";
    return;
  }
  let empty = el("div", null, "empty");
  empty.append(icon(active), el("h2", title));
  text = hasAudio()
    ? "Tạo âm thanh để nghe thử và tải tệp."
    : has3D()
      ? "Tạo mô hình để xoay và xem trước GLB."
      : "Tạo bộ vật liệu để xem từng bản đồ bề mặt.";
  if (isAI())
    text = engine.comfyui_running
      ? "Chọn workflow và nhập dữ liệu để bắt đầu."
      : "Khởi động ComfyUI trên máy để tạo tài nguyên AI.";
  empty.append(el("p", text));
  if (isAI()) empty.append(btn("Kiểm tra engine", inspect, "engine"));
  $("stage").append(empty);
}
function shelf() {
  $("results").replaceChildren();
  $("shelf-actions").replaceChildren();
  $("result-info").textContent = "";
  $("shelf-name").textContent = "Mẫu hiệu ứng";
  const samples = ["vfx", "sprite"].includes(active);
  if (samples) {
    for (const [kind, style, name] of presets) {
      if (active === "sprite" && kind === "nova") continue;
      const card = btn(
        "",
        () => {
          if (busy) return;
          Object.assign(state, { kind, style, seed: 42, intensity: 0.85 });
          fields();
          changed();
        },
        "",
        "card",
      );
      card.dataset.kind = kind;
      card.dataset.style = style;
      card.setAttribute(
        "aria-pressed",
        kind === state.kind && style === state.style,
      );
      const i = el("img");
      i.alt = "";
      i.src = sample(kind, style);
      card.append(i, el("span", name));
      $("results").append(card);
    }
    for (const [key, dir] of [
      ["left", -1],
      ["right", 1],
    ])
      tool($("shelf-actions"), key, dir === 1 ? "Mẫu tiếp" : "Mẫu trước", () =>
        $("results").scrollBy({
          left: dir * $("results").clientWidth * 0.75,
          behavior: matchMedia("(prefers-reduced-motion: reduce)").matches
            ? "instant"
            : "smooth",
        }),
      );
  } else {
    $("shelf-name").textContent = "Gần đây";
    $("shelf-actions").append(btn("Thư viện", library, "library"));
    for (const j of jobs.slice(0, 8)) $("results").append(jobCard(j));
    if (!jobs.length)
      $("results").append(el("p", "Chưa có tài nguyên đã xuất."));
  }
}
function jobCard(j) {
  const card = btn(
    "",
    () => {
      if (busy) return;
      $("dialog").close();
      select(j.module);
      state = {
        ...state,
        ...j.spec,
        codex_plan: false,
        palette_reference: false,
        video: false,
        render: false,
        blender: false,
        ogg: false,
      };
      $("prompt").value = j.spec.prompt || "";
      fields();
      show(j.files, j.id).catch(error);
    },
    "",
    "card",
  );
  const f =
    j.files.find((x) =>
      ["effect.png", "render.png", "albedo.png"].includes(x.name),
    ) ||
    j.files.find((x) => images.includes(ext(x)) && !x.name.includes("-mask"));
  if (f) {
    let i = el("img");
    i.alt = "";
    i.src = f.url;
    i.loading = "lazy";
    card.append(i);
  } else card.append(icon(j.module));
  card.append(
    el("span", names[j.module]),
    el(
      "small",
      j.id.slice(6, 8) +
        "/" +
        j.id.slice(4, 6) +
        " · " +
        j.id.slice(9, 11) +
        ":" +
        j.id.slice(11, 13),
    ),
  );
  card.title = j.id;
  return card;
}
async function shared(id, b) {
  b.disabled = true;
  try {
    let r = await fetch("/api/share/" + id);
    if (!r.ok) throw Error((await r.json()).error);
    let url = URL.createObjectURL(await r.blob());
    download({ url, name: "media-" + id + ".zip" }).click();
    setTimeout(() => URL.revokeObjectURL(url), 60000);
  } catch (e) {
    error(e);
  } finally {
    b.disabled = false;
  }
}
async function show(files, id) {
  const ticket = ++revision;
  shown = true;
  clearTimeout(timer);
  $("results").replaceChildren();
  $("timeline").hidden = true;
  $("result-info").textContent = "";
  $("shelf-actions").replaceChildren();
  $("shelf-name").textContent = "Kết quả";
  const zip = files.find((f) => f.name === "assets.zip");
  if (zip) {
    let a = download(zip, "ZIP đầy đủ");
    a.prepend(icon("download"));
    a.title = "Có thể gồm mô tả, workflow và log";
    let b = btn("Chia sẻ", () => shared(id, b), "download");
    b.title =
      "Chỉ tệp media và GLB nội bộ. Bỏ thông tin tạo ảnh, log và mã nguồn.";
    if (
      !files.some(
        (f) =>
          [...images, ...audios, ...videos].includes(ext(f)) ||
          f.name === "asset.glb",
      )
    )
      b.hidden = true;
    $("shelf-actions").append(b, a);
  }
  const ordered = [...files].sort(
    (a, b) => Number(b.name === "combo.mp4") - Number(a.name === "combo.mp4"),
  );
  for (const f of ordered) {
    if (f === zip) continue;
    const box = el("div", null, "file");
    const name = f.name.split("/").at(-1);
    const can = [...images, ...audios, ...videos, "glb"].includes(ext(f));
    const b = can
      ? btn("", () => preview(f), "", "thumb")
      : el("span", ext(f).toUpperCase(), "thumb");
    if (images.includes(ext(f))) {
      const im = el("img");
      im.src = f.url;
      im.alt = name;
      im.loading = "lazy";
      b.append(im);
    } else if (can)
      b.append(
        icon(
          ext(f) === "glb" ? "3d" : audios.includes(ext(f)) ? "sfx" : "play",
        ),
      );
    b.title = "Xem " + name;
    const a = download(f, name);
    a.title = f.name + " · " + sizeLabel(f.bytes);
    box.append(b, a);
    $("results").append(box);
  }
  let first =
    ["render.png", "effect.png", "albedo.png", "asset.glb"]
      .map((n) => files.find((x) => x.name === n))
      .find(Boolean) ||
    files.find((f) => f.name.endsWith("-preview.webp")) ||
    files.find((f) =>
      [...images, ...audios, ...videos, "glb"].includes(ext(f)),
    );
  if (first) preview(first);
  else cleanStage();
  const m = files.find((f) => f.name === "manifest.json");
  if (m)
    try {
      const data = await json(m.url);
      if (ticket !== revision) return;
      $("result-info").textContent = (data.warnings || []).join(" ");
    } catch (e) {
      error(e);
    }
  const tl = files.find((f) => f.name === "timeline.json");
  if (tl && ticket === revision) await timeline(files, tl);
}
function dialog(title) {
  $("dialog-title").textContent = title;
  $("contents").replaceChildren();
  $("dialog").showModal();
  return $("contents");
}
$("close").onclick = () => $("dialog").close();
$("dialog").onclick = (e) => {
  if (e.target === $("dialog")) $("dialog").close();
};
async function loadJobs() {
  jobs = await json("/api/library");
  $("count").textContent = jobs.length;
  if (!shown && !["vfx", "sprite"].includes(active)) shelf();
}
async function library() {
  if (busy) return;
  const root = dialog("Thư viện"),
    grid = el("div", null, "library");
  try {
    const [ids] = await Promise.all([json("/api/recoverable"), loadJobs()]);
    for (const id of ids) {
      const row = el("div", null, "line");
      row.append(
        el("span", "Đã tìm thấy ảnh chưa đóng gói · " + id.slice(0, 15)),
        btn(
          "Khôi phục",
          async (e) => {
            e.currentTarget.disabled = true;
            try {
              await post("/api/recover/" + id, {});
              await library();
            } catch (err) {
              row.append(el("p", err.message));
            }
          },
          "reset",
        ),
      );
      root.append(row);
    }
    for (const j of jobs) grid.append(jobCard(j));
    root.append(grid);
    if (!jobs.length) root.append(el("p", "Chưa có tài nguyên đã xuất."));
  } catch (e) {
    root.append(el("p", e.message));
  }
}
async function refresh() {
  engine = await json("/api/status");
  online = true;
  if (!busy) {
    fields();
    if (isAI() && !shown) draft();
  }
}
async function inspect() {
  drawer(false);
  const root = dialog("Trạng thái engine");
  function render() {
    root.replaceChildren();
    for (const [name, ok] of [
      ["Studio", true],
      ["Blender", engine.blender],
      ["FFmpeg", engine.ffmpeg],
      ["SFX Skill", engine.sfx_skill_for_agent],
      ["Codex CLI", engine.codex],
      ["ComfyUI", engine.comfyui_running],
    ]) {
      const row = el("div", null, "line");
      row.append(
        el("span", name),
        el(
          "span",
          ok
            ? name === "Studio" || name === "ComfyUI"
              ? "Đang chạy"
              : "Đã tìm thấy"
            : "Chưa kết nối",
          ok ? "ok" : "muted",
        ),
      );
      root.append(row);
    }
    root.append(
      el(
        "p",
        "ComfyUI · " +
          (engine.workflows?.length || 0) +
          " workflow · " +
          (engine.checkpoints?.length || 0) +
          " checkpoint kết nối",
      ),
    );
    if (engine.comfy_url) root.append(el("p", "Máy chủ AI · " + engine.comfy_url));
    if (engine.exports) {
      const output = el("p", "Thư mục xuất · " + engine.exports);
      output.style.overflowWrap = "anywhere";
      root.append(output);
    }
    if (!engine.comfyui_running)
      root.append(
        el(
          "p",
          "Chạy START-COMFY.bat rồi kiểm tra lại. Các công cụ theo mẫu vẫn dùng được khi ComfyUI tắt.",
        ),
      );
    const b = btn(
      "Kiểm tra lại",
      async () => {
        b.disabled = true;
        b.textContent = "Đang kiểm tra…";
        try {
          await refresh();
          render();
        } catch (e) {
          root.append(el("p", e.message));
          b.disabled = false;
        }
      },
      "reset",
    );
    root.append(b);
  }
  render();
}
$("help").onclick = () => {
  const root = dialog("Hướng dẫn sử dụng");
  const manual = download(
    { name: "HUONG-DAN-STUDIO.md", url: "/HUONG-DAN-STUDIO.md" },
    "Tải sổ tay Studio và ComfyUI (.md)",
  );
  manual.className = "manual-link";
  manual.prepend(icon("download"));
  root.append(manual);
  for (const [title, text] of [
    [
      "Tạo tài nguyên",
      "Chọn công cụ và điều chỉnh thông số. Với VFX, ảnh xem trước dùng độ phân giải tối đa 512 px. Ảnh và Codex có thể làm thay đổi kết quả khi xuất.",
    ],
    [
      "Tải kết quả",
      "Chọn hình thu nhỏ để xem hoặc tên tệp để tải. ZIP đầy đủ có thể chứa mô tả và nhật ký. Gói chia sẻ chỉ gồm ảnh, âm thanh, video và GLB do Studio tự dựng.",
    ],
    [
      "Quyền riêng tư",
      "Dữ liệu lưu trong exports. Bật Codex và xác nhận sẽ gửi mô tả, ảnh tới dịch vụ Codex. Chỉ chạy workflow ComfyUI đáng tin cậy.",
    ],
    [
      "Thư viện",
      "Xem 100 lần xuất gần nhất và khôi phục ảnh PNG bị gián đoạn nếu thông tin ComfyUI còn khớp. Dùng Esc để thoát chế độ xem lớn.",
    ],
  ])
    root.append(el("h3", title), el("p", text));
};
$("open-lib").onclick = library;
$("engines").onclick = $("engine-list").onclick = inspect;
$("design").onclick = () => {
  if (!busy) {
    revision++;
    shown = false;
    draft();
    shelf();
  }
};
$("reset").onclick = () => {
  if (!busy) select(active);
};
function lock(flag) {
  busy = flag;
  $("cancel-ai").hidden = true;
  $("job-progress").hidden = !flag;
  for (const id of ["scroll", "nav", "results", "reset", "open-lib"])
    $(id).inert = flag;
  effective();
}
async function poll(id) {
  const stop = $("cancel-ai");
  stop.hidden = true;
  stop.disabled = false;
  stop.textContent = "Dừng tác vụ AI";
  stop.onclick = async () => {
    if (
      !confirm(
        "Dừng riêng tác vụ AI hiện tại? Kết quả chưa hoàn tất có thể bị mất.",
      )
    )
      return;
    stop.disabled = true;
    try {
      const result = await post("/api/cancel/" + id, {});
      stop.textContent = result.cancelled
        ? "Đã gửi yêu cầu dừng"
        : "Tác vụ đã rời hàng đợi";
    } catch (e) {
      error(e);
      stop.disabled = false;
    }
  };
  for (;;) {
    const job = await json("/api/jobs/" + id);
    stop.hidden =
      job.state !== "running" || !job.message?.startsWith("ComfyUI đang");
    const meter = $("job-progress").querySelector("progress");
    if (job.state === "running" && job.message?.startsWith("ComfyUI đang"))
      meter.removeAttribute("value");
    else meter.value = job.progress || 0;
    $("progress-text").textContent = job.message || job.state;
    if (job.state !== "running") {
      sessionStorage.removeItem("fx-pending");
      if (job.files?.length) await show(job.files, id);
      if (job.state !== "done")
        throw Error(
          job.error || "Tác vụ đã dừng. Kiểm tra mục khôi phục trong Thư viện.",
        );
      await loadJobs();
      return;
    }
    await new Promise((r) => setTimeout(r, 700));
  }
}
$("generate").onclick = async () => {
  if (busy || reading) return;
  error("");
  for (const f of $("scroll").querySelectorAll("input[type=number]"))
    if (!f.value || !f.checkValidity()) {
      $("advanced").open = true;
      f.focus();
      error(
        (f.labels[0]?.textContent || f.id) +
          " cần nằm trong khoảng " +
          f.min +
          " đến " +
          f.max +
          ".",
      );
      return;
    }
  if (
    (state.palette_reference ||
      state.material === "reference" ||
      workflow()?.tokens.includes("REFERENCE")) &&
    !reference
  ) {
    error("Hãy thêm ảnh tham chiếu.");
    return;
  }
  if (state.video && (state.duration > 4 || state.fps > 24)) {
    error("MP4 hỗ trợ tối đa 4 giây và 24 fps.");
    return;
  }
  if (
    state.codex_plan &&
    !confirm(
      "Gửi mô tả và ảnh tham chiếu (nếu có) đến Codex? Có thể sử dụng hạn mức tài khoản.",
    )
  )
    return;
  lock(true);
  $("progress-text").textContent = "Đang chuẩn bị…";
  $("job-progress").querySelector("progress").value = 0;
  try {
    const { id } = await post("/api/generate", {
      ...state,
      module: active,
      prompt: $("prompt").hidden ? "" : $("prompt").value,
      reference,
    });
    sessionStorage.setItem("fx-pending", JSON.stringify({ id, active }));
    await poll(id);
  } catch (e) {
    error(e);
  } finally {
    lock(false);
    if (window.innerWidth <= 720 && shown) $("layout").scrollIntoView();
  }
};
async function init() {
  let pending = null;
  try {
    pending = JSON.parse(sessionStorage.getItem("fx-pending"));
  } catch {
    sessionStorage.removeItem("fx-pending");
  }
  if (!Object.hasOwn(names, pending?.active)) pending = null;
  select(pending?.active || "vfx");
  refresh().catch(error);
  loadJobs().catch(error);
  if (pending) {
    lock(true);
    try {
      await poll(pending.id);
    } catch (e) {
      error(e);
    } finally {
      lock(false);
      fields();
    }
  }
}
init();
