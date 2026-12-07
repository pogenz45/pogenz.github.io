(() => {
  "use strict";

  const DATA = window.__STICKMAN_DATA__;
  const canvas = document.getElementById("stage");
  const ctx = canvas.getContext("2d", { alpha: false });
  const W = DATA.width;
  const H = DATA.height;
  const IS_PORTRAIT = H > W;
  const IS_SQUARE = Math.abs(W - H) < 40;
  const S = IS_PORTRAIT ? W / 1080 : H / 720;
  const P = DATA.preset;
  const CHAR = DATA.character || {};

  // --- Pure Floating-Point Smooth Math & Easing (on 1s, 60 FPS, zero pixel stutter) ---
  const clamp = (v, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const easeOutCubic = (t) => 1 - Math.pow(1 - clamp(t), 3);
  const easeInOutSine = (t) => -(Math.cos(Math.PI * clamp(t)) - 1) / 2;
  const easeOutQuart = (t) => 1 - Math.pow(1 - clamp(t), 4);
  const springStep = (t, k = 185, d = 17.5) => {
    if (t <= 0) return 0;
    if (t >= 1.6) return 1;
    const w0 = Math.sqrt(k);
    const z = clamp(d / (2 * w0), 0.3, 0.95);
    const wd = w0 * Math.sqrt(1 - z * z);
    return clamp(
      1 - Math.exp(-z * w0 * t) * (Math.cos(wd * t) + ((z * w0) / wd) * Math.sin(wd * t)),
      0,
      1.12
    );
  };

  function rgb(arr, a = 1) {
    if (!arr || arr.length < 3) return `rgba(255,255,255,${a})`;
    return a >= 0.999 ? `rgb(${arr[0]},${arr[1]},${arr[2]})` : `rgba(${arr[0]},${arr[1]},${arr[2]},${a})`;
  }

  function darken(arr, factor = 0.68) {
    return [
      Math.max(0, Math.round(arr[0] * factor)),
      Math.max(0, Math.round(arr[1] * factor)),
      Math.max(0, Math.round(arr[2] * factor)),
    ];
  }

  function lighten(arr, factor = 0.25) {
    return [
      Math.min(255, Math.round(arr[0] + (255 - arr[0]) * factor)),
      Math.min(255, Math.round(arr[1] + (255 - arr[1]) * factor)),
      Math.min(255, Math.round(arr[2] + (255 - arr[2]) * factor)),
    ];
  }

  // --- Exact Analytical 2-Bone IK Solver ---
  function solveIK(rx, ry, tx, ty, l1, l2, bend = 1) {
    const dx = tx - rx;
    const dy = ty - ry;
    const raw = Math.hypot(dx, dy);
    const dist = clamp(raw, Math.abs(l1 - l2) + 1.5, l1 + l2 - 0.5);
    const ux = raw < 1e-4 ? 0 : dx / raw;
    const uy = raw < 1e-4 ? 1 : dy / raw;
    const ex = rx + ux * dist;
    const ey = ry + uy * dist;
    const cosA = clamp((l1 * l1 + dist * dist - l2 * l2) / Math.max(1e-5, 2 * l1 * dist), -1, 1);
    const sinA = Math.sqrt(Math.max(0, 1 - cosA * cosA));
    const px = -uy * bend;
    const py = ux * bend;
    return {
      jx: rx + (ux * cosA + px * sinA) * l1,
      jy: ry + (uy * cosA + py * sinA) * l1,
      ex,
      ey,
    };
  }

  // --- WordBoundary Speech & Lip-Sync Resolver ---
  function normToken(s) {
    return (s || "")
      .toLowerCase()
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .replace(/[^a-z0-9]/g, "");
  }

  function vowelViseme(word) {
    const base = normToken(word);
    if (/[ou]/.test(base)) return "round";
    if (/a/.test(base)) return "wide";
    return "small";
  }

  function resolveSpeech(words, tLocal) {
    if (!words || !words.length) return { word: "", progress: 0, energy: 0, viseme: "closed" };
    const n = words.length;
    for (let i = 0; i < n; i++) {
      const w = words[i];
      const st = w.start_local ?? w.start ?? 0;
      const en = w.end_local ?? w.end ?? st + 0.1;
      if (tLocal >= st && tLocal <= en) {
        const u = clamp((tLocal - st) / Math.max(0.04, en - st));
        const energy = Math.sin(Math.PI * u);
        return {
          word: w.text || "",
          progress: (i + 0.5) / n,
          energy,
          viseme: energy > 0.22 ? vowelViseme(w.text || "") : "closed",
        };
      }
    }
    const firstSt = words[0].start_local ?? words[0].start ?? 0;
    return { word: "", progress: tLocal < firstSt ? 0 : 1, energy: 0, viseme: "closed" };
  }

  function roundRect(x, y, w, h, r) {
    const rr = Math.min(r, w / 2, h / 2);
    ctx.beginPath();
    ctx.moveTo(x + rr, y);
    ctx.arcTo(x + w, y, x + w, y + h, rr);
    ctx.arcTo(x + w, y + h, x, y + h, rr);
    ctx.arcTo(x, y + h, x, y, rr);
    ctx.arcTo(x, y, x + w, y, rr);
    ctx.closePath();
  }

  function drawLimb(x0, y0, jx, jy, x2, y2, width, color) {
    ctx.save();
    ctx.strokeStyle = color;
    ctx.lineWidth = width;
    ctx.lineCap = "round";
    ctx.lineJoin = "round";
    ctx.beginPath();
    ctx.moveTo(x0, y0);
    const cx = jx * 1.15 - (x0 + x2) * 0.075;
    const cy = jy * 1.15 - (y0 + y2) * 0.075;
    ctx.quadraticCurveTo(cx, cy, x2, y2);
    ctx.stroke();
    ctx.restore();
  }

  function drawTaperedSegment(x0, y0, x1, y1, w0, w1, fill, stroke) {
    const dx = x1 - x0;
    const dy = y1 - y0;
    const d = Math.hypot(dx, dy);
    if (d < 1) return;
    const nx = -dy / d;
    const ny = dx / d;
    ctx.beginPath();
    ctx.moveTo(x0 + nx * w0, y0 + ny * w0);
    ctx.lineTo(x1 + nx * w1, y1 + ny * w1);
    ctx.lineTo(x1 - nx * w1, y1 - ny * w1);
    ctx.lineTo(x0 - nx * w0, y0 - ny * w0);
    ctx.closePath();
    ctx.fillStyle = fill;
    ctx.fill();
    ctx.strokeStyle = stroke;
    ctx.lineWidth = Math.max(1.5, w1 * 0.18);
    ctx.stroke();
  }

  // --- Rich 60 FPS Architectural & Atmospheric Backdrops for ALL 8 Styles (S1..S8) ---
  function drawStyledStage(t, shot, u) {
    const sid = P.style_id;
    const floorY = H * (IS_PORTRAIT ? 0.635 : IS_SQUARE ? 0.69 : 0.76);
    const by = H * (IS_PORTRAIT ? 0.245 : 0.19);
    const bx = W * (IS_PORTRAIT ? 0.10 : 0.14);

    if (sid === "S8_MATH_STAGE") {
      // Pure Manim / 3Blue1Brown crisp flat #0E0E10 coordinate plane (0 grain, 0 clutter)
      ctx.fillStyle = rgb(P.bg_top);
      ctx.fillRect(0, 0, W, H);
      const step = Math.round(64 * S);
      const cx = W * 0.5;
      const cy = H * (IS_PORTRAIT ? 0.45 : 0.50);
      ctx.strokeStyle = "rgba(41,171,202,0.16)";
      ctx.lineWidth = 1.2 * S;
      for (let gx = cx % step; gx < W; gx += step) {
        ctx.beginPath(); ctx.moveTo(gx, 0); ctx.lineTo(gx, H); ctx.stroke();
      }
      for (let gy = cy % step; gy < H; gy += step) {
        ctx.beginPath(); ctx.moveTo(0, gy); ctx.lineTo(W, gy); ctx.stroke();
      }
      ctx.strokeStyle = "rgba(187,187,187,0.42)";
      ctx.lineWidth = 2.2 * S;
      ctx.beginPath();
      ctx.moveTo(W * 0.06, cy); ctx.lineTo(W * 0.94, cy);
      ctx.moveTo(cx, H * 0.16); ctx.lineTo(cx, H * 0.72);
      ctx.stroke();
      // Subtle glowing sine curve sliding gently across background
      ctx.strokeStyle = "rgba(88,196,221,0.30)";
      ctx.lineWidth = 2.8 * S;
      ctx.beginPath();
      for (let px = W * 0.08; px <= W * 0.92; px += 8 * S) {
        const yv = cy - Math.sin((px - cx) * 0.012 + t * 1.4) * 58 * S;
        if (px <= W * 0.08 + 1) ctx.moveTo(px, yv);
        else ctx.lineTo(px, yv);
      }
      ctx.stroke();
      return { floorY, bx, by };
    }

    if (sid === "S2_MINIMAL_WHITEBOARD" || sid === "S6_CROSSHATCH_INK") {
      // Crisp 1-point architectural white/cream studio chamber (clean White-Room / Sketchbook vibe!)
      const isInk = sid === "S6_CROSSHATCH_INK";
      const wallA = isInk ? "#f7f0e0" : "#ffffff";
      const wallB = isInk ? "#e8dcc2" : "#e6edf5";
      const sideA = isInk ? "#d8c7a6" : "#cfd9e5";
      const sideB = isInk ? "#ece2cd" : "#edf2f7";

      const gCeil = ctx.createLinearGradient(0, 0, 0, by);
      gCeil.addColorStop(0, sideA);
      gCeil.addColorStop(1, wallB);
      ctx.fillStyle = gCeil;
      ctx.fillRect(0, 0, W, by);

      ctx.fillStyle = sideB;
      ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(bx, by); ctx.lineTo(bx, floorY); ctx.lineTo(0, H); ctx.closePath(); ctx.fill();
      ctx.beginPath(); ctx.moveTo(W, 0); ctx.lineTo(W - bx, by); ctx.lineTo(W - bx, floorY); ctx.lineTo(W, H); ctx.closePath(); ctx.fill();

      const gFl = ctx.createLinearGradient(0, floorY, 0, H);
      gFl.addColorStop(0, wallB);
      gFl.addColorStop(1, sideA);
      ctx.fillStyle = gFl;
      ctx.beginPath(); ctx.moveTo(bx, floorY); ctx.lineTo(W - bx, floorY); ctx.lineTo(W, H); ctx.lineTo(0, H); ctx.closePath(); ctx.fill();

      // Perspective floor grid
      ctx.strokeStyle = isInk ? "rgba(58,36,23,0.14)" : "rgba(148,163,184,0.34)";
      ctx.lineWidth = 1.5 * S;
      for (let i = 1; i < 6; i++) {
        ctx.beginPath();
        ctx.moveTo(lerp(bx, W - bx, i / 6), floorY);
        ctx.lineTo(lerp(-W * 0.2, W * 1.2, i / 6), H);
        ctx.stroke();
      }
      for (let r = 1; r <= 4; r++) {
        const ry = lerp(floorY, H, Math.pow(r / 4, 1.4));
        ctx.beginPath(); ctx.moveTo(0, ry); ctx.lineTo(W, ry); ctx.stroke();
      }

      const gBack = ctx.createRadialGradient(W * 0.5, by + (floorY - by) * 0.35, 30 * S, W * 0.5, by + (floorY - by) * 0.5, W * 0.72);
      gBack.addColorStop(0, wallA);
      gBack.addColorStop(1, wallB);
      ctx.fillStyle = gBack;
      ctx.fillRect(bx, by, W - bx * 2, floorY - by);

      ctx.strokeStyle = isInk ? "rgba(58,36,23,0.35)" : "rgba(148,163,184,0.55)";
      ctx.lineWidth = 2.2 * S;
      ctx.strokeRect(bx, by, W - bx * 2, floorY - by);
      ctx.beginPath();
      ctx.moveTo(0, 0); ctx.lineTo(bx, by);
      ctx.moveTo(W, 0); ctx.lineTo(W - bx, by);
      ctx.moveTo(0, H); ctx.lineTo(bx, floorY);
      ctx.moveTo(W, H); ctx.lineTo(W - bx, floorY);
      ctx.stroke();

      if (isInk) {
        // Subtle sketchbook diagonal crosshatch corner accent
        ctx.strokeStyle = "rgba(58,36,23,0.10)";
        ctx.lineWidth = 1.4 * S;
        for (let k = 0; k < 14; k++) {
          ctx.beginPath();
          ctx.moveTo(W - k * 24 * S, H);
          ctx.lineTo(W, H - k * 24 * S);
          ctx.stroke();
        }
      }
      return { floorY, bx, by };
    }

    if (sid === "S4_SURVIVAL_CLOCK") {
      // Dramatic Crimson Dusk City Skyline + Glowing Horizon Sun
      const gSky = ctx.createLinearGradient(0, 0, 0, floorY);
      gSky.addColorStop(0, "#14070d");
      gSky.addColorStop(0.55, "#4c141c");
      gSky.addColorStop(1, "#9a2a24");
      ctx.fillStyle = gSky;
      ctx.fillRect(0, 0, W, H);

      ctx.save();
      ctx.globalCompositeOperation = "lighter";
      const sg = ctx.createRadialGradient(W * 0.5, floorY - 40 * S, 18 * S, W * 0.5, floorY - 40 * S, 420 * S);
      sg.addColorStop(0, "rgba(251,146,60,0.45)");
      sg.addColorStop(1, "rgba(239,68,68,0)");
      ctx.fillStyle = sg;
      ctx.fillRect(0, 0, W, floorY + 80 * S);
      ctx.restore();

      // Layered parallax city skyline silhouettes
      const pan = lerp(-24, 24, u) * S;
      const bldgs = [
        [-40, 110, 180], [70, 95, 250], [170, 120, 145], [295, 105, 290], [405, 130, 195],
        [540, 115, 275], [660, 125, 165], [790, 100, 240], [895, 135, 190], [1030, 120, 220],
      ];
      bldgs.forEach(([x0, bw0, bh0], idx) => {
        const px = x0 * S + pan * (idx % 2 === 0 ? 0.5 : 0.85);
        const bw = bw0 * S, bh = bh0 * S;
        ctx.fillStyle = idx % 2 === 0 ? "#180b12" : "#10070c";
        ctx.fillRect(px, floorY - bh, bw - 5 * S, bh + 12 * S);
        ctx.fillStyle = "rgba(251,191,36,0.45)";
        for (let wy = floorY - bh + 22 * S; wy < floorY - 26 * S; wy += 28 * S) {
          for (let wx = px + 14 * S; wx < px + bw - 24 * S; wx += 22 * S) {
            if (((Math.round(wx + wy) + idx) % 5) === 0) {
              ctx.fillRect(wx, wy, 9 * S, 13 * S);
            }
          }
        }
      });

      const gRoad = ctx.createLinearGradient(0, floorY, 0, H);
      gRoad.addColorStop(0, "#1c1218");
      gRoad.addColorStop(1, "#09060a");
      ctx.fillStyle = gRoad;
      ctx.fillRect(0, floorY, W, H - floorY);
      ctx.strokeStyle = "rgba(239,68,68,0.55)";
      ctx.lineWidth = 3 * S;
      ctx.beginPath(); ctx.moveTo(0, floorY); ctx.lineTo(W, floorY); ctx.stroke();
      return { floorY, bx, by };
    }

    if (sid === "S5_PREHISTORIC_CAVE") {
      // Warm Ochre Cave Interior + Flickering Volumetric Campfire Glow
      const gCave = ctx.createRadialGradient(W * 0.5, floorY - 120 * S, 40 * S, W * 0.5, H * 0.45, W * 0.9);
      gCave.addColorStop(0, "#e5c898");
      gCave.addColorStop(0.65, "#c49c68");
      gCave.addColorStop(1, "#6b4728");
      ctx.fillStyle = gCave;
      ctx.fillRect(0, 0, W, H);

      // Rocky cave archway silhouettes at top corners
      ctx.fillStyle = "#4d311a";
      ctx.beginPath();
      ctx.moveTo(0, 0); ctx.lineTo(W * 0.34, 0); ctx.quadraticCurveTo(W * 0.14, H * 0.12, 0, H * 0.24); ctx.closePath(); ctx.fill();
      ctx.beginPath();
      ctx.moveTo(W, 0); ctx.lineTo(W * 0.66, 0); ctx.quadraticCurveTo(W * 0.86, H * 0.12, W, H * 0.24); ctx.closePath(); ctx.fill();

      // Stone cave floor
      const gFl = ctx.createLinearGradient(0, floorY, 0, H);
      gFl.addColorStop(0, "#8f643b");
      gFl.addColorStop(1, "#4a2e18");
      ctx.fillStyle = gFl;
      ctx.fillRect(0, floorY, W, H - floorY);
      ctx.strokeStyle = "#3a2210";
      ctx.lineWidth = 4 * S;
      ctx.beginPath(); ctx.moveTo(0, floorY); ctx.lineTo(W, floorY); ctx.stroke();

      // Warm campfire glow on far-left corner
      const fx = W * 0.16, fy = floorY + 18 * S;
      const flk = Math.sin(t * 11) * 7 * S;
      ctx.save();
      ctx.globalCompositeOperation = "lighter";
      const cg = ctx.createRadialGradient(fx, fy - 24 * S, 10 * S, fx, fy - 24 * S, 210 * S);
      cg.addColorStop(0, "rgba(255,180,56,0.45)");
      cg.addColorStop(1, "rgba(255,90,0,0)");
      ctx.fillStyle = cg;
      ctx.beginPath(); ctx.arc(fx, fy - 24 * S, 210 * S, 0, Math.PI * 2); ctx.fill();
      ctx.restore();
      ctx.fillStyle = "#f97316";
      ctx.beginPath();
      ctx.moveTo(fx - 24 * S, fy);
      ctx.quadraticCurveTo(fx + flk, fy - 64 * S, fx + 24 * S, fy);
      ctx.closePath(); ctx.fill();
      ctx.fillStyle = "#fde047";
      ctx.beginPath();
      ctx.moveTo(fx - 12 * S, fy);
      ctx.quadraticCurveTo(fx + flk * 0.5, fy - 36 * S, fx + 12 * S, fy);
      ctx.closePath(); ctx.fill();
      return { floorY, bx, by };
    }

    if (sid === "S7_CUT_PAPER") {
      // Multi-layer Cut-Paper Diorama Landscape with soft drop shadows
      ctx.fillStyle = "#fbf6ea";
      ctx.fillRect(0, 0, W, H);
      ctx.save();
      ctx.shadowColor = "rgba(32,22,16,0.16)";
      ctx.shadowBlur = 16 * S;
      ctx.shadowOffsetY = 8 * S;
      ctx.fillStyle = "#cfe2ee";
      ctx.beginPath();
      ctx.moveTo(0, 0); ctx.lineTo(W, 0); ctx.lineTo(W, H * 0.34);
      ctx.quadraticCurveTo(W * 0.65, H * 0.38, W * 0.35, H * 0.32);
      ctx.quadraticCurveTo(W * 0.16, H * 0.30, 0, H * 0.35);
      ctx.closePath(); ctx.fill();

      ctx.fillStyle = "#a9d9c6";
      ctx.beginPath();
      ctx.moveTo(0, floorY - 35 * S);
      ctx.quadraticCurveTo(W * 0.30, floorY - 95 * S, W * 0.62, floorY - 40 * S);
      ctx.quadraticCurveTo(W * 0.85, floorY - 12 * S, W, floorY - 58 * S);
      ctx.lineTo(W, H); ctx.lineTo(0, H); ctx.closePath(); ctx.fill();

      ctx.fillStyle = "#f3ead6";
      ctx.beginPath();
      ctx.moveTo(0, floorY + 8 * S);
      ctx.quadraticCurveTo(W * 0.5, floorY - 12 * S, W, floorY + 10 * S);
      ctx.lineTo(W, H); ctx.lineTo(0, H); ctx.closePath(); ctx.fill();
      ctx.restore();
      return { floorY, bx, by };
    }

    // Default Cinematic Dark Architectural Studio (S1_IFVERSE_NOIR & S3_RETRO_TV!)
    const isCRT = sid === "S3_RETRO_TV";
    const gBg = ctx.createLinearGradient(0, 0, 0, H);
    gBg.addColorStop(0, rgb(P.bg_top));
    gBg.addColorStop(1, rgb(P.bg_bottom));
    ctx.fillStyle = gBg;
    ctx.fillRect(0, 0, W, H);

    // Subtle 1-point perspective dark studio walls & neon floor reflection!
    ctx.strokeStyle = rgb(P.accent_primary, isCRT ? 0.18 : 0.14);
    ctx.lineWidth = 1.8 * S;
    ctx.strokeRect(bx, by, W - bx * 2, floorY - by);
    ctx.beginPath();
    ctx.moveTo(0, 0); ctx.lineTo(bx, by);
    ctx.moveTo(W, 0); ctx.lineTo(W - bx, by);
    ctx.moveTo(0, H); ctx.lineTo(bx, floorY);
    ctx.moveTo(W, H); ctx.lineTo(W - bx, floorY);
    ctx.stroke();

    // Glowing architectural floor plane
    const gFl = ctx.createLinearGradient(0, floorY, 0, H);
    gFl.addColorStop(0, isCRT ? "#102338" : "#181426");
    gFl.addColorStop(1, "#07080f");
    ctx.fillStyle = gFl;
    ctx.beginPath();
    ctx.moveTo(bx, floorY); ctx.lineTo(W - bx, floorY); ctx.lineTo(W, H); ctx.lineTo(0, H);
    ctx.closePath(); ctx.fill();

    // Perspective glowing floor grid lines
    const pan = shot && shot.pose === "running" ? ((t * 220) % 90) : 0;
    ctx.strokeStyle = rgb(P.accent_primary, 0.16);
    ctx.lineWidth = 1.5 * S;
    for (let i = 1; i < 6; i++) {
      ctx.beginPath();
      ctx.moveTo(lerp(bx, W - bx, i / 6), floorY);
      ctx.lineTo(lerp(-W * 0.25, W * 1.25, i / 6), H);
      ctx.stroke();
    }
    for (let r = 1; r <= 4; r++) {
      const ry = lerp(floorY, H, Math.pow(r / 4, 1.45));
      ctx.beginPath(); ctx.moveTo(0, ry); ctx.lineTo(W, ry); ctx.stroke();
    }

    // Soft overhead volumetric cinema spotlight cone
    ctx.save();
    ctx.globalCompositeOperation = "lighter";
    const spot = ctx.createRadialGradient(W * 0.5, by + (floorY - by) * 0.45, 25 * S, W * 0.5, by + (floorY - by) * 0.55, W * 0.65);
    spot.addColorStop(0, rgb(P.accent_primary, 0.16));
    spot.addColorStop(0.55, rgb(P.accent_secondary, 0.06));
    spot.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = spot;
    ctx.fillRect(0, 0, W, H);
    ctx.restore();

    // Floating atmospheric dust particles (smooth 60fps ambient life!)
    for (let i = 0; i < 22; i++) {
      const px = ((i * 113 + t * (16 + (i % 4) * 7) - pan) % (W + 40)) - 20;
      const py = by + ((i * 79 + Math.sin(t * 1.2 + i) * 30) % (floorY - by + 160 * S));
      ctx.fillStyle = rgb(i % 2 === 0 ? P.accent_primary : P.accent_secondary, 0.28);
      ctx.beginPath(); ctx.arc(px, py, (2 + (i % 3) * 1.2) * S, 0, Math.PI * 2); ctx.fill();
    }

    if (isCRT) {
      ctx.fillStyle = "rgba(0,0,0,0.12)";
      for (let sy = 0; sy < H; sy += 6 * S) {
        ctx.fillRect(0, sy, W, 2 * S);
      }
    }

    return { floorY, bx, by };
  }

  // --- Studio-Grade 60 FPS 2-Bone IK Stickman Actor (Adapts automatically to S1..S8 + ALL 10 Poses!) ---
  function drawStickmanHero(opts) {
    const {
      x, y, scale = 1, facing = 1, pose = "idle_confident", emotion = "focused",
      t = 0, speech = { energy: 0, viseme: "closed" }, speaking = true,
      shadowOnly = false,
    } = opts;

    const f = facing;
    const sc = scale;
    const spE = speaking ? speech.energy : 0;

    const uLeg = 48 * sc, lLeg = 48 * sc;
    const uArm = 40 * sc, lArm = 40 * sc;
    const torsoH = 76 * sc;
    const headR = 31 * sc;
    const limbW = 10.5 * sc;

    let hipH = 88 * sc;
    let lean = 5 * f * sc;
    let lfT = { x: x - 20 * f * sc, y };
    let rfT = { x: x + 22 * f * sc, y };
    let lhT = { x: x - 28 * f * sc, y: y - hipH - 18 * sc };
    let rhT = { x: x + 44 * f * sc, y: y - hipH - 26 * sc };

    if (pose === "running") {
      const cyc = t * 9.0;
      const s1 = Math.sin(cyc), c1 = Math.cos(cyc);
      hipH = 84 * sc + Math.abs(s1) * 7 * sc;
      lean = 22 * f * sc;
      lfT = { x: x + f * 44 * s1 * sc, y: y - Math.max(0, c1) * 28 * sc };
      rfT = { x: x - f * 44 * s1 * sc, y: y - Math.max(0, -c1) * 28 * sc };
      lhT = { x: x - f * 38 * s1 * sc, y: y - hipH - 30 * sc + Math.abs(c1) * 10 * sc };
      rhT = { x: x + f * 42 * s1 * sc, y: y - hipH - 36 * sc + Math.abs(s1) * 10 * sc };
    } else if (pose === "aura_powerup") {
      const pulse = Math.sin(t * 5.2) * 4 * sc;
      const lift = easeOutCubic(clamp(t / 0.8));
      hipH = 86 * sc + pulse * 0.5;
      lean = 3 * f * sc;
      lfT = { x: x - 34 * f * sc, y };
      rfT = { x: x + 34 * f * sc, y };
      lhT = { x: x - f * (48 + 10 * lift) * sc, y: y - hipH - (36 + 24 * lift) * sc + pulse };
      rhT = { x: x + f * (52 + 12 * lift) * sc, y: y - hipH - (40 + 28 * lift) * sc - pulse };
    } else if (pose === "pointing") {
      const reach = easeOutCubic(clamp(t / 0.7));
      hipH = 88 * sc + Math.sin(t * 2.4) * 2.5 * sc;
      lean = (10 + 6 * reach) * f * sc;
      lfT = { x: x - 24 * f * sc, y };
      rfT = { x: x + 28 * f * sc, y };
      lhT = { x: x - f * 22 * sc, y: y - hipH - 14 * sc };
      rhT = { x: x + f * (42 + 44 * reach) * sc, y: y - hipH - (46 + 22 * reach + spE * 10) * sc };
    } else if (pose === "thinking") {
      const sway = Math.sin(t * 2.0) * 3 * sc;
      hipH = 88 * sc;
      lean = (6 + sway * 0.4) * f * sc;
      lfT = { x: x - 18 * f * sc, y };
      rfT = { x: x + 22 * f * sc, y };
      lhT = { x: x + f * 16 * sc, y: y - hipH - 28 * sc };
      rhT = { x: x + f * 18 * sc, y: y - hipH - torsoH - 4 * sc + sway };
    } else if (pose === "working_laptop") {
      const type = Math.sin(t * 16) * 4 * sc;
      hipH = 74 * sc;
      lean = 16 * f * sc;
      lfT = { x: x - 18 * f * sc, y };
      rfT = { x: x + 26 * f * sc, y };
      lhT = { x: x + f * 48 * sc, y: y - hipH - 18 * sc + type };
      rhT = { x: x + f * 58 * sc, y: y - hipH - 18 * sc - type };
    } else if (pose === "dodging_bullet") {
      const dodge = easeOutQuart(clamp(t / 0.75));
      hipH = (84 - 16 * dodge) * sc;
      lean = (-34 * dodge) * f * sc;
      lfT = { x: x - 34 * f * sc, y };
      rfT = { x: x + 38 * f * sc, y };
      lhT = { x: x - f * (44 + 14 * dodge) * sc, y: y - hipH - 36 * sc };
      rhT = { x: x + f * (36 - 10 * dodge) * sc, y: y - hipH - 52 * sc };
    } else if (pose === "shocked") {
      // Smooth single recoil + hands gripping head/ears (ZERO jerky pogo loop!)
      const rec = easeOutQuart(clamp(t / 0.65));
      const trem = Math.sin(t * 14) * 2.2 * sc * Math.max(0.25, 1 - t * 0.2);
      hipH = (88 - 6 * Math.sin(rec * Math.PI)) * sc;
      lean = (-14 * rec) * f * sc + trem;
      lfT = { x: x - (24 + 8 * rec) * f * sc, y };
      rfT = { x: x + (24 - 4 * rec) * f * sc, y };
      lhT = { x: x - 24 * sc + trem, y: y - hipH - torsoH - (8 + 14 * rec) * sc };
      rhT = { x: x + 24 * sc - trem, y: y - hipH - torsoH - (8 + 14 * rec) * sc };
    } else if (pose === "celebrating") {
      const lift = easeOutCubic(clamp(t / 0.6));
      const wave = Math.sin(t * 5.0) * 9 * sc;
      hipH = 88 * sc + Math.abs(Math.sin(t * 3.0)) * 8 * sc;
      lean = 3 * f * sc;
      lfT = { x: x - 26 * f * sc, y };
      rfT = { x: x + 28 * f * sc, y };
      lhT = { x: x - f * 44 * sc, y: y - hipH - (54 + 46 * lift) * sc + wave };
      rhT = { x: x + f * 46 * sc, y: y - hipH - (54 + 48 * lift) * sc - wave };
    } else if (pose === "standing_cliff") {
      const breath = Math.sin(t * 2.2) * 3 * sc;
      hipH = 89 * sc + breath * 0.4;
      lean = 8 * f * sc;
      lfT = { x: x - 26 * f * sc, y };
      rfT = { x: x + 28 * f * sc, y };
      lhT = { x: x - f * 24 * sc, y: y - hipH - 12 * sc };
      rhT = { x: x + f * (44 + spE * 14) * sc, y: y - hipH - (34 + Math.sin(t * 2.8) * 8 + spE * 12) * sc };
    } else if (pose === "shadow_whisper") {
      const sway = Math.sin(t * 2.4) * 10 * sc;
      hipH = 92 * sc;
      lean = (16 * f + sway * 0.4) * sc;
      lfT = { x: x - 20 * f * sc, y };
      rfT = { x: x + 24 * f * sc, y };
      lhT = { x: x - f * 20 * sc, y: y - hipH - 22 * sc };
      rhT = { x: x + f * (68 + sway) * sc, y: y - hipH - (52 + Math.cos(t * 2.6) * 8) * sc };
    } else {
      // Smooth storytelling idle_confident
      const breath = Math.sin(t * 2.4) * 3 * sc;
      const gY = Math.sin(t * 3.1) * 10 * sc + spE * 15 * sc;
      const gX = Math.cos(t * 2.2) * 7 * sc + spE * 10 * sc;
      hipH = 88 * sc + breath * 0.4;
      lean = (5 + spE * 4) * f * sc;
      lhT = { x: x - f * 26 * sc, y: y - hipH - 18 * sc };
      rhT = { x: x + f * (46 + gX) * sc, y: y - hipH - (34 + gY) * sc };
    }

    const hip = { x, y: y - hipH };
    const sh = { x: x + lean, y: hip.y - torsoH };
    const head = { x: sh.x + lean * 0.08, y: sh.y - headR - 7 * sc };

    const lk = solveIK(hip.x - 8 * f * sc, hip.y, lfT.x, lfT.y, uLeg, lLeg, -f);
    const rk = solveIK(hip.x + 8 * f * sc, hip.y, rfT.x, rfT.y, uLeg, lLeg, -f);
    const le = solveIK(sh.x - 14 * f * sc, sh.y + 6 * sc, lhT.x, lhT.y, uArm, lArm, f);
    const re = solveIK(sh.x + 14 * f * sc, sh.y + 6 * sc, rhT.x, rhT.y, uArm, lArm, f);

    ctx.save();

    if (shadowOnly) {
      ctx.globalAlpha = 0.78;
      const sInk = P.light_mode ? "#0f172a" : "#05070d";
      const sRim = rgb(P.accent_primary, 0.85);
      ctx.shadowColor = sRim;
      ctx.shadowBlur = 16 * sc;
      drawLimb(hip.x - 8 * f * sc, hip.y, lk.jx, lk.jy, lk.ex, lk.ey, limbW * 1.15, sInk);
      drawLimb(hip.x + 8 * f * sc, hip.y, rk.jx, rk.jy, rk.ex, rk.ey, limbW * 1.15, sInk);
      drawLimb(sh.x - 14 * f * sc, sh.y + 6 * sc, le.jx, le.jy, le.ex, le.ey, limbW * 1.1, sInk);
      ctx.fillStyle = sInk;
      ctx.beginPath();
      ctx.moveTo(sh.x - 24 * sc, sh.y - 4 * sc);
      ctx.lineTo(sh.x + 24 * sc, sh.y - 4 * sc);
      ctx.lineTo(hip.x + 28 * sc, hip.y + 14 * sc);
      ctx.lineTo(hip.x - 28 * sc, hip.y + 14 * sc);
      ctx.closePath(); ctx.fill();
      drawLimb(sh.x + 14 * f * sc, sh.y + 6 * sc, re.jx, re.jy, re.ex, re.ey, limbW * 1.1, sInk);
      ctx.beginPath(); ctx.arc(head.x, head.y, headR * 1.04, 0, Math.PI * 2); ctx.fill();
      ctx.globalAlpha = 1.0;
      ctx.fillStyle = "#ffffff";
      ctx.shadowColor = rgb(P.accent_primary, 0.95);
      ctx.shadowBlur = 14 * sc;
      ctx.beginPath();
      ctx.ellipse(head.x + f * 6 * sc - 8 * sc, head.y - 3 * sc, 5.2 * sc, 3.4 * sc, 0, 0, Math.PI * 2);
      ctx.ellipse(head.x + f * 6 * sc + 8 * sc, head.y - 3 * sc, 5.2 * sc, 3.4 * sc, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
      return { head, hip, sh, re };
    }

    // Derive crisp hoodie / silhouette palette cleanly from StylePreset + CharacterProfile
    const isDarkTheme = !P.light_mode;
    const baseHoodie = CHAR.hoodie_color || P.default_hoodie || P.accent_secondary;
    const hoodieA = rgb(lighten(baseHoodie, 0.14));
    const hoodieB = rgb(darken(baseHoodie, 0.78));
    const hoodieDark = rgb(darken(baseHoodie, 0.56));
    const limbCol = isDarkTheme ? "#e2e8f0" : rgb(P.stick_color);
    const inkCol = isDarkTheme ? "#090d16" : rgb(P.stick_color);
    const pantsCol = isDarkTheme ? "#1e293b" : "#27272a";
    const rimCol = rgb(P.accent_primary, isDarkTheme ? 0.55 : 0.22);

    // Aura energy glow behind character on aura_powerup!
    if (pose === "aura_powerup") {
      ctx.save();
      ctx.globalCompositeOperation = "lighter";
      const ag = ctx.createRadialGradient(hip.x, hip.y - 50 * sc, 15 * sc, hip.x, hip.y - 50 * sc, 165 * sc);
      ag.addColorStop(0, rgb(P.accent_primary, 0.45));
      ag.addColorStop(0.55, rgb(P.accent_secondary, 0.18));
      ag.addColorStop(1, "rgba(0,0,0,0)");
      ctx.fillStyle = ag;
      ctx.beginPath(); ctx.arc(hip.x, hip.y - 50 * sc, 165 * sc, 0, Math.PI * 2); ctx.fill();
      ctx.restore();
    }

    // Contact ground shadow
    ctx.fillStyle = isDarkTheme ? "rgba(0,0,0,0.48)" : "rgba(15,23,42,0.16)";
    ctx.beginPath();
    ctx.ellipse(x, y + 3 * sc, 46 * sc, 9 * sc, 0, 0, Math.PI * 2);
    ctx.fill();

    // Back leg + sneaker
    drawLimb(hip.x - 8 * f * sc, hip.y, lk.jx, lk.jy, lk.ex, lk.ey, limbW, limbCol);
    drawTaperedSegment(hip.x - 8 * f * sc, hip.y, lk.jx, lk.jy, 11 * sc, 8 * sc, pantsCol, inkCol);
    drawSneaker(lk.ex, lk.ey, f, sc, inkCol, baseHoodie);

    // Back arm + sleeve
    drawLimb(sh.x - 14 * f * sc, sh.y + 6 * sc, le.jx, le.jy, le.ex, le.ey, limbW, limbCol);
    drawTaperedSegment(sh.x - 14 * f * sc, sh.y + 6 * sc, le.jx, le.jy, 11 * sc, 8.5 * sc, hoodieDark, inkCol);

    // Front leg + sneaker
    drawLimb(hip.x + 8 * f * sc, hip.y, rk.jx, rk.jy, rk.ex, rk.ey, limbW, limbCol);
    drawTaperedSegment(hip.x + 8 * f * sc, hip.y, rk.jx, rk.jy, 11 * sc, 8 * sc, pantsCol, inkCol);
    drawSneaker(rk.ex, rk.ey, f, sc, inkCol, baseHoodie);

    // Modern Hoodie / Tunic Torso with subtle rim glow
    const gH = ctx.createLinearGradient(sh.x - 28 * sc, sh.y, sh.x + 28 * sc, hip.y);
    gH.addColorStop(0, hoodieA);
    gH.addColorStop(1, hoodieB);
    ctx.save();
    ctx.shadowColor = rimCol;
    ctx.shadowBlur = (isDarkTheme ? 18 : 10) * sc;
    ctx.beginPath();
    ctx.moveTo(sh.x - 24 * sc, sh.y - 3 * sc);
    ctx.lineTo(sh.x + 24 * sc, sh.y - 3 * sc);
    ctx.quadraticCurveTo(hip.x + 32 * sc, hip.y + 4 * sc, hip.x + 27 * sc, hip.y + 15 * sc);
    ctx.lineTo(hip.x - 27 * sc, hip.y + 15 * sc);
    ctx.quadraticCurveTo(hip.x - 32 * sc, hip.y + 4 * sc, sh.x - 24 * sc, sh.y - 3 * sc);
    ctx.closePath();
    ctx.fillStyle = gH;
    ctx.fill();
    ctx.restore();
    ctx.strokeStyle = inkCol;
    ctx.lineWidth = 2.6 * sc;
    ctx.stroke();

    // Hoodie strings (or cave sash for S5)
    if (P.style_id === "S5_PREHISTORIC_CAVE") {
      ctx.strokeStyle = "#451a03";
      ctx.lineWidth = 6 * sc;
      ctx.beginPath(); ctx.moveTo(sh.x - 22 * sc, sh.y + 4 * sc); ctx.lineTo(hip.x + 24 * sc, hip.y + 6 * sc); ctx.stroke();
    } else {
      ctx.strokeStyle = "rgba(255,255,255,0.9)";
      ctx.lineWidth = 2.5 * sc;
      ctx.lineCap = "round";
      ctx.beginPath();
      ctx.moveTo(sh.x - 7 * sc, sh.y + 2 * sc); ctx.lineTo(sh.x - 9 * sc, sh.y + 24 * sc);
      ctx.moveTo(sh.x + 7 * sc, sh.y + 2 * sc); ctx.lineTo(sh.x + 9 * sc, sh.y + 24 * sc);
      ctx.stroke();
    }

    // Front arm + white gloves (for S4_SURVIVAL_CLOCK) or laptop
    drawLimb(sh.x + 14 * f * sc, sh.y + 6 * sc, re.jx, re.jy, re.ex, re.ey, limbW, limbCol);
    drawTaperedSegment(sh.x + 14 * f * sc, sh.y + 6 * sc, re.jx, re.jy, 11 * sc, 8.5 * sc, hoodieA, inkCol);
    if (P.white_gloves || CHAR.white_gloves) {
      ctx.fillStyle = "#ffffff";
      ctx.strokeStyle = inkCol;
      ctx.lineWidth = 2 * sc;
      [le, re].forEach((hnd) => {
        ctx.beginPath(); ctx.arc(hnd.ex, hnd.ey, 8.5 * sc, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      });
    }
    if (pose === "working_laptop") {
      // Sleek glowing laptop desk in front of hands
      const lx = re.ex + f * 6 * sc, ly = re.ey + 6 * sc;
      ctx.fillStyle = "#334155";
      ctx.fillRect(lx - 24 * sc, ly, 58 * sc, 8 * sc);
      ctx.fillStyle = rgb(P.accent_secondary, 0.9);
      ctx.beginPath();
      ctx.moveTo(lx + 18 * sc, ly);
      ctx.lineTo(lx + 38 * sc, ly - 38 * sc);
      ctx.lineTo(lx + 45 * sc, ly - 35 * sc);
      ctx.lineTo(lx + 26 * sc, ly);
      ctx.closePath(); ctx.fill();
    }

    // Head (Sleek glowing white head on modern styles OR Noir dark head with glowing eyes on S1_IFVERSE_NOIR!)
    const noirHead = P.style_id === "S1_IFVERSE_NOIR";
    ctx.save();
    ctx.shadowColor = rimCol;
    ctx.shadowBlur = (isDarkTheme ? 18 : 8) * sc;
    ctx.fillStyle = noirHead ? "#141824" : "#ffffff";
    ctx.strokeStyle = noirHead ? rgb(P.accent_primary, 0.9) : inkCol;
    ctx.lineWidth = (noirHead ? 3.5 : 3.2) * sc;
    ctx.beginPath();
    ctx.arc(head.x, head.y, headR, 0, Math.PI * 2);
    ctx.fill();
    ctx.shadowBlur = 0;
    ctx.stroke();
    ctx.restore();

    // Hair tuft on non-noir heads
    if (!noirHead) {
      ctx.fillStyle = inkCol;
      ctx.beginPath();
      ctx.moveTo(head.x - 16 * sc, head.y - headR * 0.88);
      ctx.quadraticCurveTo(head.x - 2 * sc, head.y - headR * 1.46, head.x + f * 18 * sc, head.y - headR * 1.04);
      ctx.quadraticCurveTo(head.x + f * 4 * sc, head.y - headR * 0.92, head.x - 16 * sc, head.y - headR * 0.88);
      ctx.closePath(); ctx.fill();
    }

    // Expressive Eye-Tracking + Blink
    const blink = (t % 3.9) > 3.78 && emotion !== "shocked";
    const exL = head.x + f * 3 * sc - 9.5 * sc;
    const exR = head.x + f * 3 * sc + 9.5 * sc;
    const ey = head.y - 2 * sc;

    if (noirHead) {
      // Iconic @IfverseTales expressive glowing eyes!
      ctx.save();
      ctx.fillStyle = "#ffffff";
      ctx.shadowColor = rgb(P.accent_primary, 0.95);
      ctx.shadowBlur = 12 * sc;
      if (blink) {
        ctx.strokeStyle = "#ffffff";
        ctx.lineWidth = 3 * sc;
        [exL, exR].forEach((ex) => {
          ctx.beginPath(); ctx.moveTo(ex - 6 * sc, ey); ctx.lineTo(ex + 6 * sc, ey); ctx.stroke();
        });
      } else {
        const er = emotion === "shocked" ? 7.6 * sc : 6.0 * sc;
        [exL, exR].forEach((ex) => {
          ctx.beginPath();
          ctx.ellipse(ex, ey, er * 0.95, er * (emotion === "intense" ? 0.65 : 1.0), 0, 0, Math.PI * 2);
          ctx.fill();
        });
      }
      ctx.restore();
    } else {
      if (blink) {
        ctx.strokeStyle = inkCol;
        ctx.lineWidth = 2.6 * sc;
        ctx.lineCap = "round";
        [exL, exR].forEach((ex) => {
          ctx.beginPath(); ctx.moveTo(ex - 5 * sc, ey); ctx.lineTo(ex + 5 * sc, ey); ctx.stroke();
        });
      } else {
        const er = emotion === "shocked" ? 7.0 * sc : 5.3 * sc;
        [exL, exR].forEach((ex) => {
          ctx.fillStyle = "#ffffff";
          ctx.strokeStyle = inkCol;
          ctx.lineWidth = 2 * sc;
          ctx.beginPath(); ctx.arc(ex, ey, er, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
          ctx.fillStyle = inkCol;
          ctx.beginPath(); ctx.arc(ex + f * 1.8 * sc, ey, emotion === "shocked" ? er * 0.36 : er * 0.52, 0, Math.PI * 2); ctx.fill();
          ctx.fillStyle = "#ffffff";
          ctx.beginPath(); ctx.arc(ex + f * 1.2 * sc - 1 * sc, ey - 1.2 * sc, er * 0.2, 0, Math.PI * 2); ctx.fill();
        });
      }
      // Eyebrows
      ctx.strokeStyle = inkCol;
      ctx.lineWidth = 2.6 * sc;
      ctx.lineCap = "round";
      if (emotion === "worried" || emotion === "shocked") {
        ctx.beginPath();
        ctx.moveTo(exL - 6 * sc, ey - 8 * sc); ctx.lineTo(exL + 5 * sc, ey - 13 * sc);
        ctx.moveTo(exR - 5 * sc, ey - 13 * sc); ctx.lineTo(exR + 6 * sc, ey - 8 * sc);
        ctx.stroke();
      } else if (emotion === "intense") {
        ctx.beginPath();
        ctx.moveTo(exL - 6 * sc, ey - 12 * sc); ctx.lineTo(exL + 5 * sc, ey - 8 * sc);
        ctx.moveTo(exR - 5 * sc, ey - 8 * sc); ctx.lineTo(exR + 6 * sc, ey - 12 * sc);
        ctx.stroke();
      }
    }

    // Animated nervous sweat drop on worried/shocked
    if (emotion === "worried" || emotion === "shocked") {
      const swY = head.y - 12 * sc + ((t * 16) % 14) * sc;
      const swX = head.x - f * 24 * sc;
      ctx.fillStyle = "#38bdf8";
      ctx.beginPath();
      ctx.moveTo(swX, swY - 8 * sc);
      ctx.quadraticCurveTo(swX + 5.5 * sc, swY + 2 * sc, swX, swY + 6 * sc);
      ctx.quadraticCurveTo(swX - 5.5 * sc, swY + 2 * sc, swX, swY - 8 * sc);
      ctx.fill();
    }

    // Smooth Lip-Sync Mouth
    const mx = head.x + f * 3 * sc;
    const my = head.y + 12 * sc;
    const vis = speaking ? speech.viseme : "closed";
    ctx.strokeStyle = noirHead ? "#ffffff" : inkCol;
    ctx.lineWidth = 2.4 * sc;
    ctx.fillStyle = noirHead ? rgb(P.accent_primary) : "#b91c1c";
    if (emotion === "shocked" || vis === "round") {
      ctx.beginPath(); ctx.ellipse(mx, my + 1 * sc, 5.2 * sc, 6.8 * sc, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    } else if (vis === "wide") {
      ctx.beginPath(); ctx.arc(mx, my - 1 * sc, 7.8 * sc, 0, Math.PI); ctx.closePath(); ctx.fill(); ctx.stroke();
    } else if (vis === "small") {
      ctx.beginPath(); ctx.ellipse(mx, my + 1 * sc, 4.6 * sc, 3.0 * sc, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    } else if (emotion === "smug") {
      ctx.beginPath(); ctx.arc(mx, my - 2 * sc, 7.6 * sc, 0.14 * Math.PI, 0.86 * Math.PI); ctx.stroke();
    } else {
      ctx.beginPath(); ctx.moveTo(mx - 6 * sc, my + 1 * sc); ctx.lineTo(mx + 6 * sc, my + 1 * sc); ctx.stroke();
    }

    ctx.restore();
    return { head, hip, sh, re };
  }

  function drawSneaker(fx, fy, f, sc, ink, accentArr) {
    ctx.save();
    ctx.fillStyle = "#ffffff";
    ctx.strokeStyle = ink;
    ctx.lineWidth = 2.2 * sc;
    roundRect(fx - 8 * sc + (f > 0 ? 0 : -12 * sc), fy - 9 * sc, 26 * sc, 11 * sc, 5 * sc);
    ctx.fill(); ctx.stroke();
    ctx.fillStyle = rgb(accentArr || P.accent_primary);
    ctx.fillRect(fx - 5 * sc + (f > 0 ? 0 : -12 * sc), fy - 3 * sc, 20 * sc, 4 * sc);
    ctx.restore();
  }

  // --- Data-Driven 60 FPS Interactive Stage Visuals for ALL 8 Props! ---
  function parsePollOptions(caption) {
    const raw = (caption || "").replace(/\r/g, "");
    const lines = raw.split(/\n|\|/).map((s) => s.trim()).filter(Boolean);
    let opt1 = "", opt2 = "";
    for (const ln of lines) {
      const m1 = ln.match(/^(?:1|\(1\))\s*[:.\-–]?\s*(.+)$/i);
      const m2 = ln.match(/^(?:2|\(2\))\s*[:.\-–]?\s*(.+)$/i);
      if (m1 && !opt1) opt1 = m1[1].trim();
      else if (m2 && !opt2) opt2 = m2[1].trim();
    }
    return {
      opt1: opt1 || "CHỌN PHƯƠNG ÁN 1",
      opt2: opt2 || "CHỌN PHƯƠNG ÁN 2",
    };
  }

  function drawStageProp(shot, cx, cy, t, dur, isCover = false) {
    const prop = shot.prop || "none";
    const label = (shot.prop_label || "").toUpperCase();
    const acc1 = rgb(P.accent_primary);
    const acc2 = rgb(P.accent_secondary);
    const u = clamp(t / Math.max(0.5, dur));
    const pop = isCover ? 1.0 : springStep(t, 195, 17);

    if (prop === "none") return;

    ctx.save();
    ctx.translate(cx, cy);
    ctx.scale(pop, pop);

    if (prop === "brain_iq") {
      // Glowing Neural Brain Network + Radar Rings (10M / IQ 500 / Mind-reading!)
      const r = (IS_PORTRAIT ? 155 : 112) * S;
      // Expanding sonar perception rings
      for (let k = 0; k < 3; k++) {
        const age = (t * 0.75 + k * 0.33) % 1.0;
        ctx.strokeStyle = rgb(P.accent_primary, (1 - age) * 0.42);
        ctx.lineWidth = 2.6 * S;
        ctx.beginPath(); ctx.arc(0, 0, r * (0.85 + age * 0.85), 0, Math.PI * 2); ctx.stroke();
      }
      ctx.save();
      ctx.shadowColor = rgb(P.accent_secondary, 0.65);
      ctx.shadowBlur = 24 * S;
      ctx.fillStyle = "rgba(12,20,38,0.88)";
      ctx.strokeStyle = acc2;
      ctx.lineWidth = 3.5 * S;
      ctx.beginPath(); ctx.arc(0, 0, r, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.restore();

      const nodes = [
        [-0.52, -0.24], [-0.18, -0.56], [0.22, -0.52], [0.55, -0.20],
        [-0.58, 0.18], [-0.20, -0.06], [0.22, -0.04], [0.56, 0.22],
        [-0.32, 0.48], [0.02, 0.32], [0.36, 0.46], [0.0, -0.26],
      ].map(([nx, ny]) => ({ x: nx * r, y: ny * r }));
      const edges = [
        [0, 1], [1, 2], [2, 3], [0, 4], [0, 5], [1, 11], [2, 11], [3, 6], [3, 7],
        [4, 5], [5, 6], [6, 7], [4, 8], [5, 9], [6, 9], [7, 10], [8, 9], [9, 10], [11, 5], [11, 6],
      ];
      edges.forEach(([a, b], idx) => {
        const na = nodes[a], nb = nodes[b];
        ctx.strokeStyle = rgb(P.accent_secondary, 0.38);
        ctx.lineWidth = 2.2 * S;
        ctx.beginPath(); ctx.moveTo(na.x, na.y); ctx.lineTo(nb.x, nb.y); ctx.stroke();
        const p = (t * 1.45 + idx * 0.19) % 1.0;
        ctx.fillStyle = idx % 2 === 0 ? acc1 : "#38bdf8";
        ctx.beginPath(); ctx.arc(lerp(na.x, nb.x, p), lerp(na.y, nb.y, p), 4.6 * S, 0, Math.PI * 2); ctx.fill();
      });
      nodes.forEach((nd, idx) => {
        ctx.fillStyle = idx % 3 === 0 ? acc1 : "#7dd3fc";
        ctx.beginPath(); ctx.arc(nd.x, nd.y, (6.5 + Math.sin(t * 7 + idx) * 2) * S, 0, Math.PI * 2); ctx.fill();
      });
      if (label) {
        drawLabelPill(0, r + 32 * S, label, acc1);
      }
    } else if (prop === "speed_meter") {
      // Smooth 60 FPS Radial Telemetry Tachometer Gauge
      const r = (IS_PORTRAIT ? 150 : 112) * S;
      ctx.save();
      roundRect(-r * 1.45, -r * 0.92, r * 2.9, r * 1.65, 22 * S);
      ctx.fillStyle = "rgba(12,18,32,0.92)";
      ctx.fill();
      ctx.strokeStyle = acc1;
      ctx.lineWidth = 3 * S;
      ctx.stroke();

      // Background arc
      ctx.lineWidth = 18 * S;
      ctx.lineCap = "round";
      ctx.strokeStyle = "rgba(148,163,184,0.22)";
      ctx.beginPath(); ctx.arc(0, 26 * S, r * 0.72, Math.PI, 0); ctx.stroke();

      // Animated value sweep
      const val = isCover ? 0.88 : easeOutCubic(clamp(t / 1.8)) * 0.92 + Math.sin(t * 5) * 0.03;
      const gArc = ctx.createLinearGradient(-r, 0, r, 0);
      gArc.addColorStop(0, "#10b981");
      gArc.addColorStop(0.55, acc1);
      gArc.addColorStop(1, "#ef4444");
      ctx.strokeStyle = gArc;
      ctx.beginPath(); ctx.arc(0, 26 * S, r * 0.72, Math.PI, Math.PI + Math.PI * clamp(val)); ctx.stroke();

      // Sweeping Needle
      const ang = Math.PI + Math.PI * clamp(val);
      ctx.strokeStyle = "#ffffff";
      ctx.lineWidth = 5.5 * S;
      ctx.beginPath();
      ctx.moveTo(0, 26 * S);
      ctx.lineTo(Math.cos(ang) * r * 0.62, 26 * S + Math.sin(ang) * r * 0.62);
      ctx.stroke();
      ctx.fillStyle = acc1;
      ctx.beginPath(); ctx.arc(0, 26 * S, 11 * S, 0, Math.PI * 2); ctx.fill();

      ctx.fillStyle = "#ffffff";
      ctx.font = `900 ${Math.round(28 * S)}px "Segoe UI", sans-serif`;
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(label || `${Math.round(val * 100)}%`, 0, r * 0.48);
      ctx.restore();
    } else if (prop === "lightning") {
      // High-Voltage Overload / Audio Interference Wave Monitor!
      const cw = (IS_PORTRAIT ? 560 : 410) * S;
      const ch = (IS_PORTRAIT ? 195 : 148) * S;
      roundRect(-cw / 2, -ch / 2, cw, ch, 18 * S);
      ctx.fillStyle = "rgba(12,18,32,0.92)";
      ctx.fill();
      ctx.strokeStyle = "#ef4444";
      ctx.lineWidth = 3.2 * S;
      ctx.stroke();

      // Live scrolling chaotic audio/signal interference wave!
      ctx.save();
      ctx.beginPath();
      ctx.rect(-cw / 2 + 16 * S, -ch / 2 + 14 * S, cw - 32 * S, ch - 62 * S);
      ctx.clip();
      ctx.strokeStyle = acc1;
      ctx.shadowColor = acc1;
      ctx.shadowBlur = 12 * S;
      ctx.lineWidth = 3.2 * S;
      ctx.beginPath();
      const waveW = cw - 36 * S;
      for (let i = 0; i <= 72; i++) {
        const px = -waveW / 2 + (i / 72) * waveW;
        const amp = (22 + 26 * Math.abs(Math.sin(t * 7 + i * 0.45))) * S;
        const py = -16 * S + Math.sin(i * 1.1 - t * 18) * amp * Math.cos(i * 0.3 + t * 5);
        if (i === 0) ctx.moveTo(px, py);
        else ctx.lineTo(px, py);
      }
      ctx.stroke();
      ctx.restore();

      // Pulsing overload badge at bottom of monitor
      ctx.fillStyle = "#ef4444";
      ctx.font = `900 ${Math.round(26 * S)}px "Segoe UI", sans-serif`;
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(`⚡ ${label || "QUÁ TẢI TÍN HIỆU"}`, 0, ch / 2 - 26 * S);
    } else if (prop === "bar_chart") {
      // Animated 4-Bar Editorial Metric Chart (Rising or Dropping smoothly by emotion!)
      const cw = (IS_PORTRAIT ? 520 : 390) * S;
      const ch = (IS_PORTRAIT ? 220 : 168) * S;
      const dropping = shot.emotion === "worried" || shot.emotion === "shocked";
      roundRect(-cw / 2, -ch / 2, cw, ch, 18 * S);
      ctx.fillStyle = "rgba(12,18,32,0.92)";
      ctx.fill();
      ctx.strokeStyle = dropping ? "#ef4444" : acc1;
      ctx.lineWidth = 3 * S;
      ctx.stroke();

      const targets = dropping ? [0.88, 0.66, 0.42, 0.16] : [0.22, 0.46, 0.72, 0.94];
      const barW = 64 * S, gap = 36 * S;
      const startX = -((barW * 4 + gap * 3) / 2);
      const baseY = ch / 2 - 50 * S;
      const maxH = ch - 96 * S;

      targets.forEach((tg, i) => {
        const sp = isCover ? 1 : easeOutCubic(clamp((t - i * 0.18) / 0.85));
        const bh = Math.max(12 * S, maxH * tg * sp);
        const bx = startX + i * (barW + gap);
        const isLast = i === 3;
        ctx.fillStyle = isLast ? (dropping ? "#ef4444" : acc1) : rgb(P.accent_secondary, 0.85);
        roundRect(bx, baseY - bh, barW, bh, 8 * S);
        ctx.fill();
      });

      ctx.fillStyle = "#ffffff";
      ctx.font = `800 ${Math.round(23 * S)}px "Segoe UI", sans-serif`;
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(label || (dropping ? "SUY GIẢM MẠNH" : "TĂNG TRƯỞNG ĐỘT BIẾN"), 0, ch / 2 - 22 * S);
    } else if (prop === "countdown_clock") {
      // Glowing Red/Gold Digital Wall Countdown Panel!
      const cw = (IS_PORTRAIT ? 480 : 370) * S;
      const ch = (IS_PORTRAIT ? 156 : 124) * S;
      const pulseCol = shot.role === "twist" || P.style_id === "S4_SURVIVAL_CLOCK" ? "#ef4444" : acc1;
      roundRect(-cw / 2, -ch / 2, cw, ch, 18 * S);
      ctx.fillStyle = "rgba(10,14,26,0.95)";
      ctx.fill();
      ctx.strokeStyle = pulseCol;
      ctx.lineWidth = 3.5 * S;
      ctx.stroke();

      ctx.fillStyle = "#94a3b8";
      ctx.font = `700 ${Math.round(18 * S)}px "Segoe UI", sans-serif`;
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText("ĐẾM NGƯỢC THỜI GIAN", 0, -ch * 0.27);

      // Animate ticking seconds if label contains digits, else show crisp label
      let disp = label || "00:05:00";
      if (/^\d{2}:\d{2}:\d{2}$/.test(disp)) {
        const parts = disp.split(":").map(Number);
        const tot = Math.max(0, parts[0] * 3600 + parts[1] * 60 + parts[2] - Math.floor(t));
        disp = `${String(Math.floor(tot / 3600)).padStart(2, "0")}:${String(Math.floor((tot % 3600) / 60)).padStart(2, "0")}:${String(tot % 60).padStart(2, "0")}`;
      }
      ctx.save();
      ctx.shadowColor = pulseCol;
      ctx.shadowBlur = 18 * S;
      ctx.fillStyle = pulseCol;
      ctx.font = `900 ${Math.round(52 * S)}px "Consolas", monospace`;
      ctx.fillText(disp, 0, 14 * S);
      ctx.restore();
    } else if (prop === "lightbulb") {
      // Warm Radiating Idea Lightbulb + Rotating Sunbeams
      const r = (IS_PORTRAIT ? 82 : 64) * S;
      ctx.save();
      ctx.globalCompositeOperation = "lighter";
      ctx.rotate(t * 0.35);
      for (let i = 0; i < 10; i++) {
        ctx.rotate((Math.PI * 2) / 10);
        ctx.fillStyle = rgb(P.accent_primary, 0.22);
        ctx.beginPath();
        ctx.moveTo(-6 * S, -r * 1.1);
        ctx.lineTo(-14 * S, -r * 1.85);
        ctx.lineTo(14 * S, -r * 1.85);
        ctx.lineTo(6 * S, -r * 1.1);
        ctx.closePath(); ctx.fill();
      }
      ctx.restore();

      const gBulb = ctx.createRadialGradient(0, -10 * S, 8 * S, 0, -10 * S, r * 1.2);
      gBulb.addColorStop(0, "#fef08a");
      gBulb.addColorStop(0.6, acc1);
      gBulb.addColorStop(1, acc2);
      ctx.fillStyle = gBulb;
      ctx.strokeStyle = "#1e293b";
      ctx.lineWidth = 3.2 * S;
      ctx.beginPath(); ctx.arc(0, -10 * S, r * 0.82, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      roundRect(-28 * S, r * 0.56, 56 * S, 32 * S, 8 * S);
      ctx.fillStyle = "#64748b"; ctx.fill(); ctx.stroke();
      if (label) drawLabelPill(0, r * 1.35, label, acc1);
    } else if (prop === "aura_rings") {
      // Dramatic Concentric Aura / Mystery Radar Field!
      const maxR = (IS_PORTRAIT ? 185 : 135) * S;
      for (let k = 0; k < 4; k++) {
        const age = (t * 0.9 + k * 0.25) % 1.0;
        const rr = (35 + age * maxR) * S;
        ctx.strokeStyle = rgb(k % 2 === 0 ? P.accent_primary : P.accent_secondary, (1 - age) * 0.85);
        ctx.lineWidth = (5.5 - age * 3) * S;
        ctx.beginPath(); ctx.arc(0, 0, rr, 0, Math.PI * 2); ctx.stroke();
      }
      if (label) drawLabelPill(0, 0, label, shot.role === "twist" ? "#ef4444" : acc1);
    } else if (prop === "cliffhanger_card") {
      // Interactive Bobbing [1] vs [2] Poll Cards tailored directly from shot.caption (100% inside TikTok Safe Zone!)
      const opts = parsePollOptions(shot.caption);
      const bob1 = Math.sin(t * 3.0) * 6 * S;
      const bob2 = Math.sin(t * 3.0 + Math.PI) * 6 * S;
      const cw = (IS_PORTRAIT ? 345 : 300) * S;
      const ch = (IS_PORTRAIT ? 114 : 96) * S;
      const dx = (IS_PORTRAIT ? 186 : 175) * S;
      const safeShiftX = IS_PORTRAIT ? -20 * S : 0;

      function drawChoiceCard(ox, oy, num, txt, col) {
        ctx.save();
        ctx.translate(ox, oy);
        ctx.shadowColor = "rgba(0,0,0,0.32)";
        ctx.shadowBlur = 16 * S;
        roundRect(-cw / 2, -ch / 2, cw, ch, 18 * S);
        ctx.fillStyle = "rgba(12,18,32,0.92)";
        ctx.fill();
        ctx.shadowBlur = 0;
        ctx.strokeStyle = col;
        ctx.lineWidth = 3 * S;
        ctx.stroke();

        ctx.fillStyle = col;
        ctx.beginPath(); ctx.arc(-cw / 2 + 40 * S, 0, 24 * S, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = "#0f172a";
        ctx.font = `900 ${Math.round(28 * S)}px "Segoe UI", sans-serif`;
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText(num, -cw / 2 + 40 * S, 1 * S);

        // Auto-fit option text cleanly inside card
        const maxW = cw - 92 * S;
        let fSz = Math.round((IS_PORTRAIT ? 24 : 20) * S);
        ctx.font = `800 ${fSz}px "Segoe UI", sans-serif`;
        const tw = ctx.measureText(txt).width;
        if (tw > maxW) {
          fSz = Math.max(14, Math.floor(fSz * (maxW / tw)));
          ctx.font = `800 ${fSz}px "Segoe UI", sans-serif`;
        }
        ctx.fillStyle = "#ffffff";
        ctx.textAlign = "left";
        ctx.fillText(txt, -cw / 2 + 78 * S, 1 * S);
        ctx.restore();
      }

      drawChoiceCard(safeShiftX - dx, bob1, "1", opts.opt1, acc1);
      drawChoiceCard(safeShiftX + dx, bob2, "2", opts.opt2, acc2);
    }

    ctx.restore();
  }

  function drawLabelPill(cx, cy, text, accent) {
    ctx.save();
    ctx.font = `800 ${Math.round(24 * S)}px "Segoe UI", sans-serif`;
    const pw = ctx.measureText(text).width + 44 * S;
    const ph = 46 * S;
    roundRect(cx - pw / 2, cy - ph / 2, pw, ph, ph / 2);
    ctx.fillStyle = "rgba(10,14,26,0.92)";
    ctx.fill();
    ctx.strokeStyle = accent;
    ctx.lineWidth = 2.6 * S;
    ctx.stroke();
    ctx.fillStyle = "#ffffff";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(text, cx, cy + 1 * S);
    ctx.restore();
  }

  // --- Safe-Zone Editorial HUD & Karaoke Subtitles (Native Chrome DirectWrite) ---
  function drawHUD(shot, tLocal, tGlobal, speech, silenceLead) {
    const isLight = P.light_mode;
    const textCx = W * (IS_PORTRAIT ? 0.48 : 0.50);
    const maxTextW = W * (IS_PORTRAIT ? 0.78 : 0.86);
    const inSilence = silenceLead >= 0.15 && tLocal < silenceLead;
    const tPost = Math.max(0, tLocal - silenceLead);

    // Top Progress Bar
    const py = H * (IS_PORTRAIT ? 0.086 : 0.042);
    const bl = W * 0.08, br = W * (IS_PORTRAIT ? 0.82 : 0.92);
    roundRect(bl, py, br - bl, 7 * S, 4 * S);
    ctx.fillStyle = isLight ? "rgba(15,23,42,0.18)" : "rgba(255,255,255,0.20)";
    ctx.fill();
    roundRect(bl, py, (br - bl) * clamp(tGlobal / Math.max(0.1, DATA.totalDuration)), 7 * S, 4 * S);
    ctx.fillStyle = rgb(P.accent_primary);
    ctx.fill();

    // Top Badge Pill
    const badge = (shot.sub_badge || DATA.seriesTag || "").toUpperCase();
    if (badge) {
      ctx.font = `800 ${Math.round(23 * S)}px "Segoe UI", system-ui, sans-serif`;
      const bw = ctx.measureText(badge).width + 42 * S;
      const bh = 42 * S;
      const by = H * (IS_PORTRAIT ? 0.112 : 0.068);
      roundRect(textCx - bw / 2, by, bw, bh, bh / 2);
      ctx.fillStyle = shot.role === "twist" ? "rgba(220,38,38,0.95)" : isLight ? "#0f172a" : "rgba(15,23,42,0.90)";
      ctx.strokeStyle = rgb(P.accent_primary, 0.95);
      ctx.lineWidth = 2.4 * S;
      ctx.fill(); ctx.stroke();
      ctx.fillStyle = "#ffffff";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(badge, textCx, by + bh / 2 + 1 * S);
    }

    // Spring-Settled Punchy Headline
    if (shot.headline) {
      const hText = shot.headline.toUpperCase();
      const sp = springStep(tPost, 210, 19);
      const hy = H * (IS_PORTRAIT ? 0.180 : 0.150) + (1 - Math.min(1.04, sp)) * 18 * S;
      let fSize = Math.round((IS_PORTRAIT ? 62 : 46) * S);
      ctx.font = `900 ${fSize}px "Segoe UI", system-ui, sans-serif`;
      const mw = ctx.measureText(hText).width;
      if (mw > maxTextW) {
        fSize = Math.max(24, Math.floor(fSize * (maxTextW / mw)));
        ctx.font = `900 ${fSize}px "Segoe UI", system-ui, sans-serif`;
      }
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.lineJoin = "round";
      ctx.lineWidth = 10 * S;
      ctx.strokeStyle = isLight ? "rgba(255,255,255,0.96)" : "rgba(6,8,16,0.94)";
      ctx.strokeText(hText, textCx, hy);
      ctx.fillStyle = rgb(P.text_highlight);
      ctx.fillText(hText, textCx, hy);
    }

    // Bottom Frosted Obsidian Karaoke Captions strictly inside TikTok Safe Zone (y = 70%..78%)
    const lines = (shot.caption || "").split("\n").map((l) => l.trim()).filter(Boolean).slice(0, 2);
    if (lines.length) {
      let fCap = Math.round((IS_PORTRAIT ? 45 : 35) * S);
      ctx.font = `800 ${fCap}px "Segoe UI", system-ui, sans-serif`;
      let widest = 0;
      for (const ln of lines) widest = Math.max(widest, ctx.measureText(ln).width);
      if (widest > maxTextW - 36 * S) {
        fCap = Math.max(22, Math.floor(fCap * ((maxTextW - 36 * S) / widest)));
        ctx.font = `800 ${fCap}px "Segoe UI", system-ui, sans-serif`;
        widest = 0;
        for (const ln of lines) widest = Math.max(widest, ctx.measureText(ln).width);
      }

      const lineH = fCap * 1.34;
      const boxW = widest + 48 * S;
      const boxH = lines.length * lineH + 26 * S;
      const boxY = H * (IS_PORTRAIT ? 0.698 : 0.805);

      ctx.save();
      ctx.shadowColor = "rgba(0,0,0,0.42)";
      ctx.shadowBlur = 18 * S;
      roundRect(textCx - boxW / 2, boxY, boxW, boxH, 16 * S);
      ctx.fillStyle = "rgba(10,14,26,0.88)";
      ctx.fill();
      ctx.shadowBlur = 0;
      ctx.strokeStyle = rgb(P.accent_primary, 0.55);
      ctx.lineWidth = 2.4 * S;
      ctx.stroke();

      const totalWords = lines.reduce((acc, l) => acc + l.split(/\s+/).length, 0);
      const activeNorm = inSilence ? "" : normToken(speech.word);
      const progIdx = Math.round((inSilence ? 0 : speech.progress) * Math.max(0, totalWords - 1));
      const spW = ctx.measureText(" ").width;
      let runIdx = 0;

      ctx.textAlign = "left";
      ctx.textBaseline = "middle";
      for (let li = 0; li < lines.length; li++) {
        const words = lines[li].split(/\s+/);
        const lw = ctx.measureText(lines[li]).width;
        let curX = textCx - lw / 2;
        const ly = boxY + 13 * S + lineH * (li + 0.5);
        for (let wi = 0; wi < words.length; wi++) {
          const wd = words[wi];
          const gi = runIdx + wi;
          const isHit =
            !inSilence &&
            ((activeNorm && normToken(wd) === activeNorm) ||
              (gi === progIdx && speech.progress > 0 && speech.progress < 0.999));
          ctx.lineWidth = 6 * S;
          ctx.strokeStyle = "rgba(4,7,15,0.94)";
          ctx.strokeText(wd, curX, ly);
          ctx.fillStyle = isHit
            ? li === 0 ? "#ffd84d" : "#38bdf8"
            : li === 0 ? "#ffffff" : "#ffe27a";
          ctx.fillText(wd, curX, ly);
          curX += ctx.measureText(wd).width + spW;
        }
        runIdx += words.length;
      }
      ctx.restore();
    }
  }

  // --- Render One Choreographed Shot at 60 FPS ---
  function renderShot(shot, tLocal, dur, tGlobal, speech, silenceLead) {
    const inSilence = silenceLead >= 0.15 && tLocal < silenceLead;
    const tPost = Math.max(0, tLocal - silenceLead);
    const u = easeInOutSine(clamp(tLocal / Math.max(0.5, dur)));

    // Silence -> Blackout Spotlight Tension Beat (right before Twist payoff!)
    if (inSilence) {
      ctx.fillStyle = "#04060d";
      ctx.fillRect(0, 0, W, H);
      const spot = ctx.createRadialGradient(W * 0.5, H * 0.56, 20 * S, W * 0.5, H * 0.56, 360 * S);
      spot.addColorStop(0, rgb(P.accent_primary, 0.28));
      spot.addColorStop(1, "rgba(4,6,13,0)");
      ctx.fillStyle = spot;
      ctx.fillRect(0, 0, W, H);
      drawStickmanHero({
        x: W * 0.5,
        y: H * (IS_PORTRAIT ? 0.655 : 0.78),
        scale: S * 1.06,
        facing: 1,
        pose: "shocked",
        emotion: "shocked",
        t: tLocal,
        speaking: false,
      });
      return;
    }

    // Smooth camera choreography (push_in, pull_out, pan_right, shake on twist/impact!)
    let zoom = 1.0;
    let panX = 0;
    let shakeX = 0, shakeY = 0;
    if (shot.camera_motion === "push_in") zoom = lerp(1.0, 1.06, u);
    else if (shot.camera_motion === "pull_out") zoom = lerp(1.06, 1.0, u);
    else if (shot.camera_motion === "pan_right") panX = lerp(-24, 24, u) * S;

    if ((shot.camera_motion === "shake" || shot.role === "twist") && tPost < 0.72) {
      const dec = 1 - tPost / 0.72;
      shakeX = Math.sin(tPost * 54) * 12 * dec * S;
      shakeY = Math.cos(tPost * 46) * 8 * dec * S;
    }

    ctx.save();
    ctx.translate(W * 0.5 + panX + shakeX, H * 0.5 + shakeY);
    ctx.scale(zoom, zoom);
    ctx.translate(-W * 0.5, -H * 0.5);

    const stage = drawStyledStage(tLocal, shot, u);

    // Upper-mid stage interactive visual prop (cleanly above standing character!)
    const propCx = IS_PORTRAIT ? W * 0.50 : W * 0.34;
    const propCy = IS_PORTRAIT ? stage.by + 205 * S : H * 0.49;
    drawStageProp(shot, propCx, propCy, tPost, dur, false);

    // Character positioning & smooth travel choreography
    const heroY = stage.floorY + (IS_PORTRAIT ? 52 : 24) * S;
    let heroX = IS_PORTRAIT ? W * 0.50 : W * 0.70;
    let heroFacing = IS_PORTRAIT ? 1 : -1;

    if (shot.pose === "running") {
      heroX = IS_PORTRAIT ? lerp(W * 0.34, W * 0.62, u) : lerp(W * 0.56, W * 0.78, u);
      heroFacing = 1;
    } else if (shot.role === "twist" && (shot.prop === "aura_rings" || shot.emotion === "shocked")) {
      // Dramatic Twist: Protagonist recoils left while eerie glowing-eyed shadow figure steps in from right!
      heroX = IS_PORTRAIT ? lerp(W * 0.46, W * 0.36, easeOutCubic(clamp(tPost / 1.1))) : W * 0.62;
      heroFacing = 1;
      const shadX = IS_PORTRAIT ? lerp(W * 0.56, W * 0.68, easeOutCubic(clamp(tPost / 1.3))) : W * 0.80;
      const shadRig = drawStickmanHero({
        x: shadX,
        y: stage.floorY - 6 * S,
        scale: S * 1.12,
        facing: -1,
        pose: "shadow_whisper",
        t: tPost,
        shadowOnly: true,
      });
      // Whisper/danger arcs traveling from mystery figure toward hero
      for (let w = 0; w < 3; w++) {
        const age = (tPost * 1.3 + w * 0.33) % 1.0;
        const wx = lerp(shadRig.head.x - 30 * S, heroX + 34 * S, age);
        const wy = shadRig.head.y + 10 * S + Math.sin(age * 10) * 10 * S;
        ctx.strokeStyle = rgb(P.accent_primary, (1 - age) * 0.65);
        ctx.lineWidth = 3 * S;
        ctx.beginPath(); ctx.arc(wx, wy, (14 + age * 26) * S, Math.PI * 0.72, Math.PI * 1.28); ctx.stroke();
      }
    }

    drawStickmanHero({
      x: heroX,
      y: heroY,
      scale: S * (IS_PORTRAIT ? 1.04 : 0.96),
      facing: heroFacing,
      pose: shot.pose,
      emotion: shot.emotion,
      t: tPost,
      speech,
      speaking: true,
    });

    // Dodging bullet trail visual when pose === "dodging_bullet"
    if (shot.pose === "dodging_bullet") {
      const bx = lerp(-60 * S, W + 80 * S, (tLocal * 0.9) % 1.0);
      const by = heroY - 145 * S;
      const gB = ctx.createLinearGradient(bx - 160 * S, by, bx, by);
      gB.addColorStop(0, "rgba(255,214,0,0)");
      gB.addColorStop(1, "#ffd84d");
      ctx.strokeStyle = gB;
      ctx.lineWidth = 8 * S;
      ctx.lineCap = "round";
      ctx.beginPath(); ctx.moveTo(bx - 160 * S, by); ctx.lineTo(bx, by); ctx.stroke();
      ctx.fillStyle = "#ffffff";
      ctx.beginPath(); ctx.ellipse(bx, by, 12 * S, 5 * S, 0, 0, Math.PI * 2); ctx.fill();
    }

    ctx.restore();

    // Payoff radial flash right after Silence->Twist hit!
    if (silenceLead >= 0.15 && tPost < 0.28) {
      ctx.fillStyle = rgb(P.accent_primary, (1 - tPost / 0.28) * 0.42);
      ctx.fillRect(0, 0, W, H);
    }

    drawHUD(shot, tLocal, tGlobal, speech, silenceLead);

    // Smooth cinematic 0.22s fade-in transition between shots
    if (tLocal < 0.22 && !inSilence) {
      ctx.fillStyle = `rgba(6,8,16,${(1 - tLocal / 0.22) * 0.62})`;
      ctx.fillRect(0, 0, W, H);
    }
  }

  // --- Scroll-Stopping Cover Poster / Thumbnail (9:16 & 16:9 Native DirectWrite!) ---
  function renderCover() {
    const hookShot = DATA.shots[0] || {
      pose: "aura_powerup", prop: "brain_iq", prop_label: "", emotion: "intense", headline: DATA.thumbnailHeadline,
    };
    const stage = drawStyledStage(1.6, hookShot, 0.35);

    if (IS_PORTRAIT) {
      // Dramatic prop + hero below headline
      drawStageProp(hookShot, W * 0.50, stage.by + 205 * S, 1.6, 5.0, true);
      drawStickmanHero({
        x: W * 0.50,
        y: stage.floorY + 55 * S,
        scale: S * 1.12,
        facing: 1,
        pose: hookShot.pose === "shocked" ? "aura_powerup" : hookShot.pose,
        emotion: "intense",
        t: 1.6,
        speaking: false,
      });

      const scrim = ctx.createLinearGradient(0, 0, 0, H * 0.34);
      scrim.addColorStop(0, "rgba(8,12,24,0.86)");
      scrim.addColorStop(0.75, "rgba(8,12,24,0.58)");
      scrim.addColorStop(1, "rgba(8,12,24,0)");
      ctx.fillStyle = scrim;
      ctx.fillRect(0, 0, W, H * 0.34);

      // Top-left Series Pill
      const tag = (DATA.seriesTag || "PART 1").toUpperCase();
      ctx.font = `800 ${Math.round(28 * S)}px "Segoe UI", system-ui, sans-serif`;
      const bw = ctx.measureText(tag).width + 44 * S;
      roundRect(52 * S, 54 * S, bw, 50 * S, 14 * S);
      ctx.fillStyle = "#dc2626";
      ctx.strokeStyle = rgb(P.accent_primary);
      ctx.lineWidth = 3 * S;
      ctx.fill(); ctx.stroke();
      ctx.fillStyle = "#ffffff";
      ctx.textAlign = "left";
      ctx.textBaseline = "middle";
      ctx.fillText(tag, 74 * S, 80 * S);

      // Auto-fitted Giant Cover Headline + Subline Pill
      const maxW = W * 0.88;
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.lineJoin = "round";
      const head = (DATA.thumbnailHeadline || hookShot.headline || "WHAT IF?").toUpperCase();
      let fHead = Math.round(114 * S);
      ctx.font = `900 ${fHead}px "Segoe UI", system-ui, sans-serif`;
      const hw = ctx.measureText(head).width;
      if (hw > maxW) {
        fHead = Math.max(40, Math.floor(fHead * (maxW / hw)));
        ctx.font = `900 ${fHead}px "Segoe UI", system-ui, sans-serif`;
      }
      ctx.lineWidth = Math.max(8, fHead * 0.14);
      ctx.strokeStyle = "#080c16";
      ctx.strokeText(head, W * 0.5, H * 0.172);
      ctx.fillStyle = rgb(P.accent_primary);
      ctx.fillText(head, W * 0.5, H * 0.172);

      if (DATA.thumbnailSubline) {
        const sub = DATA.thumbnailSubline.toUpperCase();
        let fSub = Math.round(44 * S);
        ctx.font = `800 ${fSub}px "Segoe UI", system-ui, sans-serif`;
        const sw = ctx.measureText(sub).width;
        if (sw > maxW - 44 * S) {
          fSub = Math.max(22, Math.floor(fSub * ((maxW - 44 * S) / sw)));
          ctx.font = `800 ${fSub}px "Segoe UI", system-ui, sans-serif`;
        }
        const pw = Math.min(maxW, ctx.measureText(sub).width + 46 * S);
        const ph = fSub + 24 * S;
        const subY = H * 0.246;
        roundRect(W * 0.5 - pw / 2, subY - ph / 2, pw, ph, ph / 2);
        ctx.fillStyle = "rgba(10,14,26,0.88)";
        ctx.strokeStyle = rgb(P.accent_primary, 0.85);
        ctx.lineWidth = 2.6 * S;
        ctx.fill(); ctx.stroke();
        ctx.fillStyle = "#ffffff";
        ctx.fillText(sub, W * 0.5, subY + 1 * S);
      }
    } else {
      // 16:9 YouTube Thumbnail Layout: Giant left typography + right hero/prop
      drawStageProp(hookShot, W * 0.62, H * 0.50, 1.6, 5.0, true);
      drawStickmanHero({
        x: W * 0.86,
        y: stage.floorY + 34 * S,
        scale: S * 1.06,
        facing: -1,
        pose: hookShot.pose === "shocked" ? "aura_powerup" : hookShot.pose,
        emotion: "intense",
        t: 1.6,
        speaking: false,
      });

      const leftScrim = ctx.createLinearGradient(0, 0, W * 0.54, 0);
      leftScrim.addColorStop(0, "rgba(8,12,24,0.86)");
      leftScrim.addColorStop(1, "rgba(8,12,24,0)");
      ctx.fillStyle = leftScrim;
      ctx.fillRect(0, 0, W * 0.54, H);

      const tag = (DATA.seriesTag || "PART 1").toUpperCase();
      ctx.font = `800 ${Math.round(24 * S)}px "Segoe UI", system-ui, sans-serif`;
      const bw = ctx.measureText(tag).width + 36 * S;
      roundRect(48 * S, 48 * S, bw, 44 * S, 12 * S);
      ctx.fillStyle = "#dc2626";
      ctx.fill();
      ctx.fillStyle = "#ffffff";
      ctx.textAlign = "left";
      ctx.textBaseline = "middle";
      ctx.fillText(tag, 66 * S, 71 * S);

      const maxW = W * 0.44;
      const head = (DATA.thumbnailHeadline || hookShot.headline || "WHAT IF?").toUpperCase();
      let fHead = Math.round(92 * S);
      ctx.font = `900 ${fHead}px "Segoe UI", system-ui, sans-serif`;
      const hw = ctx.measureText(head).width;
      if (hw > maxW) {
        fHead = Math.max(36, Math.floor(fHead * (maxW / hw)));
        ctx.font = `900 ${fHead}px "Segoe UI", system-ui, sans-serif`;
      }
      ctx.lineJoin = "round";
      ctx.lineWidth = Math.max(8, fHead * 0.14);
      ctx.strokeStyle = "#080c16";
      ctx.strokeText(head, 48 * S, H * 0.42);
      ctx.fillStyle = rgb(P.accent_primary);
      ctx.fillText(head, 48 * S, H * 0.42);

      if (DATA.thumbnailSubline) {
        const sub = DATA.thumbnailSubline.toUpperCase();
        let fSub = Math.round(42 * S);
        ctx.font = `800 ${fSub}px "Segoe UI", system-ui, sans-serif`;
        const sw = ctx.measureText(sub).width;
        if (sw > maxW) {
          fSub = Math.max(20, Math.floor(fSub * (maxW / sw)));
          ctx.font = `800 ${fSub}px "Segoe UI", system-ui, sans-serif`;
        }
        ctx.lineWidth = 7 * S;
        ctx.strokeText(sub, 48 * S, H * 0.58);
        ctx.fillStyle = "#ffffff";
        ctx.fillText(sub, 48 * S, H * 0.58);
      }
    }
  }

  // --- Main Deterministic Frame Entrypoint ---
  const shotById = {};
  for (const s of DATA.shots) shotById[s.shot_id] = s;

  window.renderCoverOnly = function renderCoverOnly() {
    renderCover();
    return true;
  };

  window.renderAt = function renderAt(tGlobal) {
    if (DATA.introSec > 0 && tGlobal < DATA.introSec) {
      renderCover();
      return true;
    }

    const timings = DATA.timings;
    let active = timings[timings.length - 1];
    for (let i = 0; i < timings.length; i++) {
      if (tGlobal >= timings[i].start && tGlobal < timings[i].end) {
        active = timings[i];
        break;
      }
    }
    const shot = shotById[active.shot_id];
    const tLocal = Math.max(0, tGlobal - active.start);
    const dur = active.duration;
    const silenceLead = active.silence_lead || 0;
    const speech = resolveSpeech(active.word_timings, tLocal);
    renderShot(shot, tLocal, dur, tGlobal, speech, silenceLead);
    return true;
  };
})();
