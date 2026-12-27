"use strict";
const paths = {
  studio: "M3 3h18v18H3z M9 3v18M9 9h12",
  library: "M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z",
  engine:
    "M6 6h12v12H6zM9 9h6v6H9zM9 3v3m6-3v3m6 3h-3m3 6h-3M9 21v-3m6 3v-3M3 9h3m-3 6h3",
  help: "M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M9 9a3 3 0 1 1 5 2.2c-1.5 1-2 1.1-2 2.8m0 3v.2",
  vfx: "M10 4Q11 12 18 13Q11 14 10 22Q9 14 2 13Q9 12 10 4ZM18 2v6m-3-3h6M20 16v4m-2-2h4",
  sprite: "M5 7h12v13H5zM9 3h12v13M9 11h4v5H9z",
  texture: "M3 3h18v18H3zM9 3v18m6-18v18M3 9h18M3 15h18",
  material: "M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M7 9q3-5 8-2M5 18q11 1 14-12",
  image: "M3 4h18v16H3zM3 16l5-5 4 4 3-3 6 6M16 8h.5v.5H16z",
  aivfx: "M3 6h12v12H3zM15 10l6-4v12l-6-4",
  "3d": "M3 7l9-5 9 5v10l-9 5-9-5ZM3 7l9 5 9-5m-9 5v10",
  ai3d: "M12 2L2 17l10 5 10-5ZM12 2v20M2 17l10-5 10 5",
  animation: "M2 12l7-7 7 7-7 7zM14 5l7 7-7 7",
  cutscene: "M3 9h18v12H3zM3 9L2 5l18-3 1 4-18 3M7 5l3 3m4-4 3 3",
  combo:
    "M3 3l5 1 12 12-4 4L4 8zM14 21l7-7M18 18l4 4M3 21l5-5M16 8l4-4M3 14l7 7",
  sfx: "M3 10v4m4-8v12m5-15v18m5-14v10m4-7v4",
  "sfx-upstream":
    "M3 6h7m4 0h7M3 12h13m4 0h1M3 18h2m4 0h12M10 4v4h4V4zm6 6v4h4v-4zM5 16v4h4v-4z",
  music:
    "M9 17V5l12-2v12M9 17a3 3 0 1 1-6 0 3 3 0 1 1 6 0m12-2a3 3 0 1 1-6 0 3 3 0 1 1 6 0M9 9l12-2",
  aisfx: "M3 13v-2a9 9 0 0 1 18 0v2M3 12h4v8H5q-2 0-2-2zM21 12h-4v8h2q2 0 2-2z",
  reset: "M3 4v6h6M3 10a9 9 0 1 1 1 7",
  upload: "M12 16V3M7 8l5-5 5 5M3 15v5h18v-5",
  download: "M12 3v13m-5-5 5 5 5-5M3 16v5h18v-5",
  shuffle:
    "M3 6h2q4 0 8 7t8 5m-4-4 4 4-4 4M3 18h2q2 0 4-3M14 8q2-3 7-2m-4-4 4 4-4 4",
  full: "M3 9V3h6M15 3h6v6M21 15v6h-6M9 21H3v-6",
  bg: "M12 3a9 9 0 1 0 0 18 9 9 0 1 0 0-18M12 3v18M16 5v14M19 8v8",
  minus: "M5 12h14",
  plus: "M5 12h14M12 5v14",
  left: "M15 5l-7 7 7 7",
  right: "M9 5l7 7-7 7",
  close: "M5 5l14 14M5 19 19 5",
  menu: "M3 6h18M3 12h18M3 18h18",
  check: "M4 12l5 5L20 6",
  folder: "M3 5h7l2 3h9v12H3z",
  play: "M6 3v18l14-9z",
};
function icon(name) {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("viewBox", "0 0 24 24");
  svg.setAttribute("aria-hidden", "true");
  const path = document.createElementNS(svg.namespaceURI, "path");
  path.setAttribute("d", paths[name]);
  svg.append(path);
  return svg;
}
for (const x of document.querySelectorAll("[data-icon]"))
  x.prepend(icon(x.dataset.icon));
