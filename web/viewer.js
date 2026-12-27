/* Lightweight GLB mesh preview for uncompressed triangle geometry. No external CDN. */
window.FXViewer = (() => {
  const add = (a, b) => a.map((x, i) => x + b[i]),
    sub = (a, b) => a.map((x, i) => x - b[i]),
    mul = (a, s) => a.map((x) => x * s),
    dot = (a, b) => a.reduce((n, x, i) => n + x * b[i], 0),
    cross = (a, b) => [
      a[1] * b[2] - a[2] * b[1],
      a[2] * b[0] - a[0] * b[2],
      a[0] * b[1] - a[1] * b[0],
    ],
    norm = (a) => mul(a, 1 / (Math.hypot(...a) || 1));
  function quatRotate(v, q) {
    let u = q.slice(0, 3),
      t = mul(cross(u, v), 2);
    return add(v, add(mul(t, q[3]), cross(u, t)));
  }
  function parse(buf) {
    let dv = new DataView(buf);
    if (dv.getUint32(0, true) !== 0x46546c67) throw Error("Not a GLB");
    let off = 12,
      j,
      bin;
    while (off + 8 <= buf.byteLength) {
      let l = dv.getUint32(off, true),
        type = dv.getUint32(off + 4, true);
      off += 8;
      if (off + l > buf.byteLength) throw Error("Invalid GLB");
      if (type === 0x4e4f534a)
        j = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, off, l)));
      if (type === 0x004e4942) bin = new DataView(buf, off, l);
      off += l;
    }
    if (!j || !bin) throw Error("Missing GLB data");
    function read(i) {
      let a = j.accessors[i],
        v = j.bufferViews[a.bufferView];
      if (!v || a.sparse)
        throw Error("Sparse/compressed mesh preview not supported");
      let c = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 }[a.type],
        r = {
          5126: ["getFloat32", 4],
          5125: ["getUint32", 4],
          5123: ["getUint16", 2],
          5121: ["getUint8", 1],
        }[a.componentType];
      if (!r || !c || a.count > 1500000) throw Error("Unsupported accessor");
      let off = (v.byteOffset || 0) + (a.byteOffset || 0),
        stride = v.byteStride || c * r[1],
        out = [];
      for (let k = 0; k < a.count; k++) {
        let row = [];
        for (let l = 0; l < c; l++)
          row.push(bin[r[0]](off + k * stride + l * r[1], true));
        out.push(c === 1 ? row[0] : row);
      }
      return out;
    }
    let geo = j.meshes.map((m) =>
      m.primitives.map((p) => {
        if (
          (p.mode !== undefined && p.mode !== 4) ||
          p.attributes.POSITION === undefined ||
          p.extensions?.KHR_draco_mesh_compression
        )
          throw Error("Compressed or non-triangle mesh");
        let points = read(p.attributes.POSITION),
          idx =
            p.indices === undefined ? points.map((_, i) => i) : read(p.indices),
          color = j.materials?.[p.material]?.pbrMetallicRoughness
            ?.baseColorFactor || [0.65, 0.7, 0.8, 1],
          emit = j.materials?.[p.material]?.emissiveFactor || [0, 0, 0];
        return { points, idx, color, emit };
      }),
    );
    let tracks = [];
    for (let c of j.animations?.[0]?.channels || []) {
      let s = j.animations[0].samplers[c.sampler];
      if (
        s.interpolation === "CUBICSPLINE" ||
        !["translation", "rotation", "scale"].includes(c.target.path)
      )
        continue;
      tracks.push({
        node: c.target.node,
        path: c.target.path,
        t: read(s.input),
        v: read(s.output),
        step: s.interpolation === "STEP",
      });
    }
    return { j, geo, tracks };
  }
  function transform(v, node) {
    if (node.matrix) {
      let m = node.matrix;
      return [
        m[0] * v[0] + m[4] * v[1] + m[8] * v[2] + m[12],
        m[1] * v[0] + m[5] * v[1] + m[9] * v[2] + m[13],
        m[2] * v[0] + m[6] * v[1] + m[10] * v[2] + m[14],
      ];
    }
    let a = v.map((x, i) => x * (node.scale?.[i] ?? 1));
    return add(
      quatRotate(a, node.rotation || [0, 0, 0, 1]),
      node.translation || [0, 0, 0],
    );
  }
  function sample(track, t) {
    let i = 0;
    while (i < track.t.length - 2 && track.t[i + 1] < t) i++;
    let a = track.v[i],
      b = track.v[Math.min(i + 1, track.v.length - 1)],
      f = track.step
        ? 0
        : Math.max(
            0,
            Math.min(
              1,
              (t - track.t[i]) /
                ((track.t[i + 1] ?? track.t[i] + 1) - track.t[i] || 1),
            ),
          );
    if (track.path === "rotation" && dot(a, b) < 0) b = mul(b, -1);
    let v = add(mul(a, 1 - f), mul(b, f));
    return track.path === "rotation" ? norm(v) : v;
  }
  async function mount(host, url) {
    const res = await fetch(url);
    if (!res.ok) throw Error("GLB download failed");
    let { j, geo, tracks } = parse(await res.arrayBuffer());
    let duration = Math.max(0, ...tracks.map((t) => t.t.at(-1))),
      canvas = document.createElement("canvas"),
      ctx = canvas.getContext("2d");
    canvas.width = 760;
    canvas.height = 560;
    canvas.setAttribute(
      "aria-label",
      "3D preview: drag to rotate, wheel to zoom",
    );
    host.replaceChildren(canvas);
    let controls = document.createElement("div");
    controls.className = "viewer-controls";
    let play = document.createElement("button");
    play.textContent = duration ? "Phát chuyển động" : "Xoay tự động";
    let reset = document.createElement("button");
    reset.textContent = "Góc mặc định";
    controls.append(play, reset);
    host.append(controls);
    let rx = 0.13,
      ry = 0.55,
      zoom = 1,
      drag = false,
      last = [0, 0],
      running = false,
      start = 0,
      raf = 0;
    function triangles(time) {
      let nodes = j.nodes.map((n) => ({ ...n }));
      for (let t of tracks) nodes[t.node][t.path] = sample(t, time);
      let out = [];
      let budget = 18000;
      function visit(i, parents) {
        let n = nodes[i],
          chain = [n, ...parents];
        if (n.mesh !== undefined)
          for (let p of geo[n.mesh]) {
            let total = p.idx.length / 3,
              step = Math.max(1, Math.ceil(total / Math.max(1, budget)));
            for (let k = 0; k < p.idx.length && budget > 0; k += 3 * step) {
              let tri = p.idx
                .slice(k, k + 3)
                .map((i) =>
                  chain.reduce((v, n) => transform(v, n), p.points[i]),
                );
              if (tri.length === 3) {
                out.push({ tri, color: p.color, emit: p.emit });
                budget--;
              }
            }
          }
        for (let c of n.children || []) visit(c, chain);
      }
      for (let i of j.scenes[j.scene || 0].nodes) visit(i, []);
      return out;
    }
    let base = triangles(0);
    if (!base.length) throw Error("No previewable triangles");
    let min = [Infinity, Infinity, Infinity],
      max = [-Infinity, -Infinity, -Infinity];
    for (let { tri } of base)
      for (let p of tri)
        for (let i = 0; i < 3; i++) {
          min[i] = Math.min(min[i], p[i]);
          max[i] = Math.max(max[i], p[i]);
        }
    let center = mul(add(min, max), 0.5),
      size = Math.max(0.001, ...sub(max, min)),
      light = norm([-0.3, 0.6, 1]);
    function draw(time = 0) {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      let points = duration && time ? triangles(time) : base;
      let sy = Math.sin(ry),
        cy = Math.cos(ry),
        sx = Math.sin(rx),
        cx = Math.cos(rx),
        scale = ((canvas.height * 0.7) / size) * zoom;
      const rotate = (v) => {
        v = sub(v, center);
        let a = [v[0] * cy + v[2] * sy, v[1], -v[0] * sy + v[2] * cy];
        return [a[0], a[1] * cx - a[2] * sx, a[1] * sx + a[2] * cx];
      };
      let polys = points
        .map(({ tri, color, emit }) => {
          let p = tri.map(rotate);
          let n = norm(cross(sub(p[1], p[0]), sub(p[2], p[0]))),
            shade = 0.34 + 0.66 * Math.abs(dot(n, light));
          return {
            p,
            z: (p[0][2] + p[1][2] + p[2][2]) / 3,
            c: color
              .slice(0, 3)
              .map((v, i) =>
                Math.round(
                  Math.min(
                    1,
                    Math.pow(Math.max(0, v), 0.55) * shade +
                      (emit[i] || 0) * 0.35,
                  ) * 255,
                ),
              ),
          };
        })
        .sort((a, b) => a.z - b.z);
      for (let { p, c } of polys) {
        ctx.beginPath();
        p.forEach((a, i) => {
          let x = canvas.width / 2 + a[0] * scale,
            y = canvas.height / 2 - a[1] * scale;
          i ? ctx.lineTo(x, y) : ctx.moveTo(x, y);
        });
        ctx.closePath();
        ctx.fillStyle = `rgb(${c.join(",")})`;
        ctx.fill();
      }
    }
    function tick(now) {
      if (!canvas.isConnected || !running || !visible) return;
      if (duration) draw(((now - start) / 1000) % duration);
      else {
        ry += 0.012;
        draw();
      }
      raf = requestAnimationFrame(tick);
    }
    let visible = true;
    const observer = new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting;
      cancelAnimationFrame(raf);
      if (visible && running) raf = requestAnimationFrame(tick);
    });
    observer.observe(canvas);
    play.onclick = () => {
      running = !running;
      play.textContent = running
        ? "Tạm dừng"
        : duration
          ? "Phát chuyển động"
          : "Xoay tự động";
      if (running) {
        start = performance.now();
        raf = requestAnimationFrame(tick);
      } else cancelAnimationFrame(raf);
    };
    reset.onclick = () => {
      rx = 0.13;
      ry = 0.55;
      zoom = 1;
      draw();
    };
    canvas.onpointerdown = (e) => {
      drag = true;
      last = [e.clientX, e.clientY];
      canvas.setPointerCapture(e.pointerId);
    };
    canvas.onpointermove = (e) => {
      if (drag) {
        ry += (e.clientX - last[0]) * 0.012;
        rx += (e.clientY - last[1]) * 0.012;
        last = [e.clientX, e.clientY];
        draw();
      }
    };
    canvas.onpointerup = () => (drag = false);
    canvas.onpointercancel = () => (drag = false);
    canvas.onwheel = (e) => {
      e.preventDefault();
      zoom = Math.max(0.35, Math.min(3, zoom * Math.exp(-e.deltaY * 0.001)));
      draw();
    };
    draw();
    return () => {
      running = false;
      observer.disconnect();
      cancelAnimationFrame(raf);
    };
  }
  return { mount };
})();
