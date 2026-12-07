(() => {
  "use strict";

  const DATA = window.__MOTION_DATA__;
  const canvas = document.getElementById("stage");
  const ctx = canvas.getContext("2d", { alpha: false });
  const W = DATA.width;
  const H = DATA.height;
  const IS_PORTRAIT = H > W;
  const S = IS_PORTRAIT ? W / 1080 : H / 720;

  // --- Pure Floating-Point 60 FPS Math & Easing (on 1s, zero jitter) ---
  const clamp = (v, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const easeOutCubic = (t) => 1 - Math.pow(1 - clamp(t), 3);
  const easeInOutSine = (t) => -(Math.cos(Math.PI * clamp(t)) - 1) / 2;
  const easeOutQuart = (t) => 1 - Math.pow(1 - clamp(t), 4);
  const springStep = (t, k = 190, d = 18) => {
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

  // --- Analytical 2-Bone IK Solver ---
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
          viseme: energy > 0.2 ? vowelViseme(w.text || "") : "closed",
        };
      }
    }
    const firstSt = words[0].start_local ?? words[0].start ?? 0;
    return { word: "", progress: tLocal < firstSt ? 0 : 1, energy: 0, viseme: "closed" };
  }

  function roundRect(x, y, w, h, r) {
    const rr = Math.min(r, Math.max(0, w / 2), Math.max(0, h / 2));
    ctx.beginPath();
    ctx.moveTo(x + rr, y);
    ctx.arcTo(x + w, y, x + w, y + h, rr);
    ctx.arcTo(x + w, y + h, x, y + h, rr);
    ctx.arcTo(x, y + h, x, y, rr);
    ctx.arcTo(x, y, x + w, y, rr);
    ctx.closePath();
  }

  function worldToStageX(wx) {
    // Keep all actors inside TikTok left-84% safe column on 9:16, wide cinema framing on 16:9
    const leftPad = IS_PORTRAIT ? W * 0.09 : W * 0.12;
    const rightPad = IS_PORTRAIT ? W * 0.85 : W * 0.88;
    return lerp(leftPad, rightPad, clamp(wx / 1000, -0.1, 1.1));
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
    ctx.lineWidth = Math.max(1.4, w1 * 0.18);
    ctx.stroke();
  }

  // --- Character Costume Palettes (Consistent across all 7 episodes!) ---
  const COSTUME_STYLES = {
    hero_07: {
      topA: "#fb923c", topB: "#ea580c", topDark: "#c2410c",
      pants: "#1e293b", shoeAccent: "#f97316", hair: "#1e293b",
      style: "hoodie", glasses: false, badgeBg: "#0f172a", badgeTxt: "#facc15",
    },
    bully_42: {
      topA: "#ef4444", topB: "#b91c1c", topDark: "#7f1d1d",
      pants: "#18181b", shoeAccent: "#ef4444", hair: "#18181b",
      style: "spiky_jacket", glasses: false, badgeBg: "#18181b", badgeTxt: "#fca5a5",
    },
    medic_19: {
      topA: "#22d3ee", topB: "#0891b2", topDark: "#155e75",
      pants: "#1e293b", shoeAccent: "#06b6d4", hair: "#0f172a",
      style: "ponytail", glasses: false, badgeBg: "#0f172a", badgeTxt: "#67e8f9",
    },
    elder_88: {
      topA: "#8b5cf6", topB: "#5b21b6", topDark: "#4c1d95",
      pants: "#1e1b4b", shoeAccent: "#a78bfa", hair: "#cbd5e1",
      style: "elder_coat", glasses: true, badgeBg: "#1e1b4b", badgeTxt: "#e9d5ff",
    },
    npc_blue: {
      topA: "#60a5fa", topB: "#2563eb", topDark: "#1e40af",
      pants: "#1e293b", shoeAccent: "#3b82f6", hair: "#334155",
      style: "hoodie", glasses: false, badgeBg: "#0f172a", badgeTxt: "#ffffff",
    },
    npc_crimson: {
      topA: "#f43f5e", topB: "#9f1239", topDark: "#881337",
      pants: "#1f2937", shoeAccent: "#f43f5e", hair: "#1f2937",
      style: "spiky_jacket", glasses: false, badgeBg: "#0f172a", badgeTxt: "#fecdd3",
    },
    npc_slate: {
      topA: "#94a3b8", topB: "#475569", topDark: "#334155",
      pants: "#0f172a", shoeAccent: "#94a3b8", hair: "#334155",
      style: "hoodie", glasses: false, badgeBg: "#0f172a", badgeTxt: "#e2e8f0",
    },
  };

  function drawSneaker(fx, fy, f, sc, ink, accent) {
    ctx.save();
    ctx.fillStyle = "#f8fafc";
    ctx.strokeStyle = ink;
    ctx.lineWidth = 2.1 * sc;
    roundRect(fx - 8 * sc + (f > 0 ? 0 : -12 * sc), fy - 9 * sc, 25 * sc, 10.5 * sc, 5 * sc);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = accent;
    ctx.fillRect(fx - 5 * sc + (f > 0 ? 0 : -12 * sc), fy - 3 * sc, 19 * sc, 3.6 * sc);
    ctx.restore();
  }

  function drawWristband(hx, hy, sc, status, t) {
    const colMap = {
      green: "#10b981",
      amber: "#f59e0b",
      red: "#ef4444",
    };
    const col = colMap[status] || "#10b981";
    const pulse = status === "red" ? 0.55 + 0.45 * Math.sin(t * 22) : status === "amber" ? 0.7 + 0.3 * Math.sin(t * 10) : 0.9;
    ctx.save();
    ctx.shadowColor = col;
    ctx.shadowBlur = (status === "red" ? 20 : 10) * sc * pulse;
    ctx.fillStyle = col;
    ctx.beginPath();
    ctx.arc(hx, hy, (status === "red" ? 6.8 : 5.2) * sc, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "#0f172a";
    ctx.lineWidth = 1.6 * sc;
    ctx.stroke();
    ctx.restore();
  }

  function drawHandProp(prop, hx, hy, f, sc, t) {
    if (!prop || prop === "none") return;
    ctx.save();
    ctx.translate(hx, hy);
    if (prop === "steel_tray") {
      ctx.rotate(Math.sin(t * 4) * 0.05);
      const g = ctx.createLinearGradient(-34 * sc, -6 * sc, 34 * sc, 6 * sc);
      g.addColorStop(0, "#e2e8f0");
      g.addColorStop(0.5, "#94a3b8");
      g.addColorStop(1, "#cbd5e1");
      roundRect(-34 * sc, -5 * sc, 68 * sc, 11 * sc, 3 * sc);
      ctx.fillStyle = g;
      ctx.fill();
      ctx.strokeStyle = "#334155";
      ctx.lineWidth = 2 * sc;
      ctx.stroke();
      // Small meal cup on tray
      roundRect(-14 * sc, -17 * sc, 24 * sc, 12 * sc, 3 * sc);
      ctx.fillStyle = "#f97316";
      ctx.fill();
      ctx.stroke();
    } else if (prop === "flashlight") {
      ctx.fillStyle = "#334155";
      ctx.strokeStyle = "#0f172a";
      ctx.lineWidth = 1.8 * sc;
      roundRect(-8 * sc, -5 * sc, 24 * sc * f, 10 * sc, 3 * sc);
      ctx.fill();
      ctx.stroke();
      // Volumetric flashlight beam!
      ctx.save();
      ctx.globalCompositeOperation = "lighter";
      const beamLen = 280 * sc * f;
      const gBeam = ctx.createLinearGradient(14 * sc * f, 0, beamLen, 0);
      gBeam.addColorStop(0, "rgba(254,240,138,0.42)");
      gBeam.addColorStop(0.65, "rgba(254,240,138,0.14)");
      gBeam.addColorStop(1, "rgba(254,240,138,0)");
      ctx.fillStyle = gBeam;
      ctx.beginPath();
      ctx.moveTo(14 * sc * f, -4 * sc);
      ctx.lineTo(beamLen, -74 * sc);
      ctx.lineTo(beamLen, 74 * sc);
      ctx.lineTo(14 * sc * f, 4 * sc);
      ctx.closePath();
      ctx.fill();
      ctx.restore();
    } else if (prop === "secret_note") {
      ctx.rotate(-0.14 + Math.sin(t * 3.5) * 0.06);
      ctx.shadowColor = "rgba(250,204,21,0.55)";
      ctx.shadowBlur = 12 * sc;
      roundRect(-18 * sc, -13 * sc, 36 * sc, 26 * sc, 3 * sc);
      ctx.fillStyle = "#fef9c3";
      ctx.fill();
      ctx.shadowBlur = 0;
      ctx.strokeStyle = "#b45309";
      ctx.lineWidth = 2 * sc;
      ctx.stroke();
      ctx.strokeStyle = "#dc2626";
      ctx.lineWidth = 2 * sc;
      ctx.beginPath();
      ctx.moveTo(-11 * sc, -4 * sc); ctx.lineTo(11 * sc, -4 * sc);
      ctx.moveTo(-11 * sc, 4 * sc); ctx.lineTo(6 * sc, 4 * sc);
      ctx.stroke();
    }
    ctx.restore();
  }

  // --- Multi-Character 2-Bone IK Bunker Stickman Renderer ---
  function drawBunkerStickman(opts) {
    const {
      x, y, scale = 1, facing = 1, costume = "hero_07", roleLabel = "07",
      action = "idle_talk", t = 0, u = 0, speech = { energy: 0, viseme: "closed" },
      speaking = false, emotion = "focused", handProp = "none",
      lookDx = null, lookDy = null, emote = "none", wristband = "green",
      darkMode = true,
    } = opts;

    const pal = COSTUME_STYLES[costume] || COSTUME_STYLES.hero_07;
    const f = facing;
    const sc = scale;
    const spE = speaking ? speech.energy : 0;

    const uLeg = 45 * sc, lLeg = 45 * sc;
    const uArm = 37 * sc, lArm = 37 * sc;
    const torsoH = 72 * sc;
    const headR = 29 * sc;
    const limbW = 10 * sc;

    let hipH = 82 * sc;
    let lean = 4 * f * sc;
    let lfT = { x: x - 18 * f * sc, y };
    let rfT = { x: x + 20 * f * sc, y };
    let lhT = { x: x - 24 * f * sc, y: y - hipH - 18 * sc };
    let rhT = { x: x + 38 * f * sc, y: y - hipH - 20 * sc };

    if (action === "walk" || action === "escort_out") {
      const spd = action === "escort_out" ? 7.2 : 5.4;
      const cyc = t * spd;
      const stride = 30 * sc;
      const lift = 17 * sc;
      const s1 = Math.sin(cyc), c1 = Math.cos(cyc);
      hipH = 80 * sc + Math.abs(s1) * 5 * sc;
      lean = (action === "escort_out" ? 14 : 8) * f * sc;
      lfT = { x: x + f * stride * s1, y: y - Math.max(0, c1) * lift };
      rfT = { x: x - f * stride * s1, y: y - Math.max(0, -c1) * lift };
      lhT = { x: x - f * 24 * s1 * sc, y: y - hipH - 12 * sc };
      rhT = { x: x + f * 24 * s1 * sc, y: y - hipH - 14 * sc };
    } else if (action === "tiptoe_sneak") {
      const cyc = t * 4.2;
      const s1 = Math.sin(cyc), c1 = Math.cos(cyc);
      hipH = 74 * sc + Math.abs(s1) * 4 * sc;
      lean = 16 * f * sc;
      lfT = { x: x + f * 24 * s1 * sc, y: y - Math.max(0, c1) * 14 * sc };
      rfT = { x: x - f * 24 * s1 * sc, y: y - Math.max(0, -c1) * 14 * sc };
      lhT = { x: x - f * 18 * sc, y: y - hipH - 36 * sc };
      rhT =
        handProp === "flashlight"
          ? { x: x + f * 48 * sc, y: y - hipH - 34 * sc + Math.sin(t * 2.5) * 6 * sc }
          : { x: x + f * 16 * sc, y: y - hipH - torsoH - 2 * sc };
    } else if (action === "shush_finger") {
      const bob = Math.sin(t * 3.0) * 2.5 * sc;
      hipH = 81 * sc + bob * 0.4;
      lean = 5 * f * sc;
      lfT = { x: x - 20 * f * sc, y };
      rfT = { x: x + 22 * f * sc, y };
      lhT = { x: x - f * 28 * sc, y: y - hipH - 16 * sc };
      rhT = { x: x + f * 12 * sc, y: y - hipH - torsoH - 6 * sc + bob };
    } else if (action === "whisper_huddle") {
      const sw = Math.sin(t * 3.2) * 4 * sc;
      hipH = 79 * sc;
      lean = 14 * f * sc;
      lhT = { x: x - f * 22 * sc, y: y - hipH - 16 * sc };
      rhT = { x: x + f * (28 + spE * 8) * sc, y: y - hipH - (54 + sw) * sc };
    } else if (action === "smirk_provoke") {
      const sw = Math.sin(t * 2.8) * 6 * sc;
      hipH = 84 * sc;
      lean = -4 * f * sc;
      lfT = { x: x - 24 * f * sc, y };
      rfT = { x: x + 26 * f * sc, y };
      lhT = { x: x - f * 26 * sc, y: y - hipH - 14 * sc };
      rhT = { x: x + f * (50 + sw + spE * 8) * sc, y: y - hipH - (34 + spE * 10) * sc };
    } else if (action === "trip_sabotage") {
      const kick = u > 0.32 && u < 0.68 ? Math.sin(((u - 0.32) / 0.36) * Math.PI) : 0;
      hipH = 80 * sc;
      lean = 10 * f * sc;
      lfT = { x: x - 18 * f * sc, y };
      rfT = { x: x + f * (22 + kick * 42) * sc, y: y - kick * 12 * sc };
      lhT = { x: x - f * 28 * sc, y: y - hipH - 18 * sc };
      rhT = { x: x + f * 30 * sc, y: y - hipH - 22 * sc };
    } else if (action === "trip_drop_tray") {
      const fall = clamp((u - 0.44) / 0.25);
      const stumble = easeOutCubic(fall);
      hipH = lerp(82, 54, stumble) * sc;
      lean = lerp(8, 32, stumble) * f * sc;
      lfT = { x: x - 18 * f * sc, y };
      rfT = { x: x + f * lerp(20, 44, stumble) * sc, y: y - Math.sin(stumble * Math.PI) * 26 * sc };
      lhT = { x: x + f * lerp(36, 56, stumble) * sc, y: y - hipH - lerp(34, 68, stumble) * sc };
      rhT = { x: x + f * lerp(48, 62, stumble) * sc, y: y - hipH - lerp(32, 74, stumble) * sc };
    } else if (action === "panic_scream") {
      const shv = Math.sin(t * 22) * 3.2 * sc;
      const jmp = Math.abs(Math.sin(t * 9.5)) * 18 * sc;
      hipH = 82 * sc + jmp;
      lean = -10 * f * sc + shv;
      lfT = { x: x - 24 * f * sc, y: y - jmp * 0.7 };
      rfT = { x: x + 24 * f * sc, y: y - jmp * 0.7 };
      lhT = { x: x - 24 * sc + shv, y: y - hipH - torsoH - 24 * sc };
      rhT = { x: x + 24 * sc - shv, y: y - hipH - torsoH - 24 * sc };
    } else if (action === "sit_tense") {
      const shiver = Math.sin(t * 10) * 1.6 * sc;
      hipH = 38 * sc;
      lean = (12 * f + shiver) * sc;
      lfT = { x: x + f * 34 * sc, y };
      rfT = { x: x + f * 44 * sc, y };
      lhT = { x: x + f * 34 * sc, y: y - 42 * sc };
      rhT = { x: x + f * 38 * sc, y: y - 48 * sc };
    } else if (action === "step_back_guard") {
      hipH = 78 * sc;
      lean = -10 * f * sc;
      lfT = { x: x - 28 * f * sc, y };
      rfT = { x: x + 26 * f * sc, y };
      lhT = { x: x + f * 32 * sc, y: y - hipH - 46 * sc };
      rhT = { x: x + f * (48 + spE * 8) * sc, y: y - hipH - (42 + Math.sin(t * 4) * 5) * sc };
    } else if (action === "push_alarm_button") {
      const press = clamp(t / 1.4);
      const jumpBack = clamp((t - 1.6) / 1.2);
      hipH = 82 * sc + Math.sin(jumpBack * Math.PI) * 14 * sc;
      lean = lerp(-14, 6, jumpBack) * f * sc;
      lfT = { x: x - 24 * f * sc, y };
      rfT = { x: x + 26 * f * sc, y };
      // Left arm reaches back to smash red alarm button, then swings forward pointing at Hùng!
      lhT =
        t < 1.8
          ? { x: x - f * (44 + press * 18) * sc, y: y - hipH - 54 * sc }
          : { x: x - f * 26 * sc, y: y - hipH - 20 * sc };
      rhT = { x: x + f * (48 + spE * 10) * sc, y: y - hipH - (44 + Math.sin(t * 5) * 6) * sc };
    } else if (action === "pass_secret_note") {
      const reach = easeOutCubic(clamp(t / 1.8));
      hipH = 80 * sc;
      lean = (12 * reach) * f * sc;
      lhT = { x: x - f * 20 * sc, y: y - hipH - 14 * sc };
      rhT = { x: x + f * lerp(26, 62, reach) * sc, y: y - hipH - 36 * sc };
    } else {
      // Smooth expressive storytelling idle
      const breath = Math.sin(t * 2.4) * 2.5 * sc;
      const gY = Math.sin(t * 3.1) * 9 * sc + spE * 14 * sc;
      const gX = Math.cos(t * 2.2) * 6 * sc + spE * 10 * sc;
      hipH = 82 * sc + breath * 0.4;
      lean = (4 + spE * 3.5) * f * sc;
      lhT = { x: x - f * 24 * sc, y: y - hipH - 16 * sc };
      rhT = { x: x + f * (42 + gX) * sc, y: y - hipH - (32 + gY) * sc };
    }

    const hip = { x, y: y - hipH };
    const sh = { x: x + lean, y: hip.y - torsoH };
    const head = { x: sh.x + lean * 0.08, y: sh.y - headR - 7 * sc };

    const lk = solveIK(hip.x - 8 * f * sc, hip.y, lfT.x, lfT.y, uLeg, lLeg, action === "sit_tense" ? f : -f);
    const rk = solveIK(hip.x + 8 * f * sc, hip.y, rfT.x, rfT.y, uLeg, lLeg, action === "sit_tense" ? f : -f);
    const le = solveIK(sh.x - 13 * f * sc, sh.y + 6 * sc, lhT.x, lhT.y, uArm, lArm, f);
    const re = solveIK(sh.x + 13 * f * sc, sh.y + 6 * sc, rhT.x, rhT.y, uArm, lArm, f);

    const ink = "#090d16";
    const rim = darkMode ? "rgba(56,189,248,0.34)" : "rgba(15,23,42,0.18)";

    ctx.save();
    // Floor contact shadow
    ctx.fillStyle = "rgba(0,0,0,0.42)";
    ctx.beginPath();
    ctx.ellipse(x, y + 3 * sc, 42 * sc, 8 * sc, 0, 0, Math.PI * 2);
    ctx.fill();

    // Back leg + sneaker
    drawLimb(hip.x - 8 * f * sc, hip.y, lk.jx, lk.jy, lk.ex, lk.ey, limbW, ink);
    drawTaperedSegment(hip.x - 8 * f * sc, hip.y, lk.jx, lk.jy, 10.5 * sc, 7.5 * sc, pal.pants, ink);
    drawSneaker(lk.ex, lk.ey, f, sc, ink, pal.shoeAccent);

    // Back arm + sleeve
    drawLimb(sh.x - 13 * f * sc, sh.y + 6 * sc, le.jx, le.jy, le.ex, le.ey, limbW, ink);
    drawTaperedSegment(sh.x - 13 * f * sc, sh.y + 6 * sc, le.jx, le.jy, 10.5 * sc, 8 * sc, pal.topDark, ink);

    // Front leg + sneaker
    drawLimb(hip.x + 8 * f * sc, hip.y, rk.jx, rk.jy, rk.ex, rk.ey, limbW, ink);
    drawTaperedSegment(hip.x + 8 * f * sc, hip.y, rk.jx, rk.jy, 10.5 * sc, 7.5 * sc, pal.pants, ink);
    drawSneaker(rk.ex, rk.ey, f, sc, ink, pal.shoeAccent);

    // Torso jacket/hoodie
    const gT = ctx.createLinearGradient(sh.x - 26 * sc, sh.y, sh.x + 26 * sc, hip.y);
    gT.addColorStop(0, pal.topA);
    gT.addColorStop(1, pal.topB);
    ctx.save();
    ctx.shadowColor = rim;
    ctx.shadowBlur = 12 * sc;
    ctx.beginPath();
    ctx.moveTo(sh.x - 23 * sc, sh.y - 3 * sc);
    ctx.lineTo(sh.x + 23 * sc, sh.y - 3 * sc);
    ctx.quadraticCurveTo(hip.x + 30 * sc, hip.y + 4 * sc, hip.x + 25 * sc, hip.y + 14 * sc);
    ctx.lineTo(hip.x - 25 * sc, hip.y + 14 * sc);
    ctx.quadraticCurveTo(hip.x - 30 * sc, hip.y + 4 * sc, sh.x - 23 * sc, sh.y - 3 * sc);
    ctx.closePath();
    ctx.fillStyle = gT;
    ctx.fill();
    ctx.restore();
    ctx.strokeStyle = ink;
    ctx.lineWidth = 2.6 * sc;
    ctx.stroke();

    // Chest Contestant Number Patch (e.g. "07", "42", "19", "88")
    if (roleLabel) {
      const bx = lerp(sh.x, hip.x, 0.45);
      const by = lerp(sh.y, hip.y, 0.46);
      roundRect(bx - 16 * sc, by - 12 * sc, 32 * sc, 23 * sc, 5 * sc);
      ctx.fillStyle = pal.badgeBg;
      ctx.fill();
      ctx.strokeStyle = "rgba(255,255,255,0.65)";
      ctx.lineWidth = 1.6 * sc;
      ctx.stroke();
      ctx.fillStyle = pal.badgeTxt;
      ctx.font = `900 ${Math.round(15 * sc)}px "Consolas", monospace`;
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(roleLabel, bx, by + 0.5 * sc);
    }

    // Front arm + LED Survival Wristband + optional hand prop
    drawLimb(sh.x + 13 * f * sc, sh.y + 6 * sc, re.jx, re.jy, re.ex, re.ey, limbW, ink);
    drawTaperedSegment(sh.x + 13 * f * sc, sh.y + 6 * sc, re.jx, re.jy, 10.5 * sc, 8 * sc, pal.topA, ink);
    drawWristband(lerp(re.jx, re.ex, 0.82), lerp(re.jy, re.ey, 0.82), sc, wristband, t);
    if (action !== "trip_drop_tray" || u < 0.45) {
      drawHandProp(handProp, re.ex, re.ey, f, sc, t);
    }

    // Ponytail behind head for medic_19
    if (pal.style === "ponytail") {
      ctx.fillStyle = pal.hair;
      ctx.beginPath();
      ctx.moveTo(head.x - f * headR * 0.85, head.y - 4 * sc);
      ctx.quadraticCurveTo(head.x - f * (headR + 18 * sc), head.y + 4 * sc, head.x - f * (headR + 12 * sc), head.y + 24 * sc);
      ctx.quadraticCurveTo(head.x - f * (headR + 2 * sc), head.y + 14 * sc, head.x - f * headR * 0.72, head.y + 6 * sc);
      ctx.closePath();
      ctx.fill();
    }

    // Crisp Head
    ctx.save();
    ctx.shadowColor = rim;
    ctx.shadowBlur = 12 * sc;
    ctx.fillStyle = "#ffffff";
    ctx.strokeStyle = ink;
    ctx.lineWidth = 3 * sc;
    ctx.beginPath();
    ctx.arc(head.x, head.y, headR, 0, Math.PI * 2);
    ctx.fill();
    ctx.shadowBlur = 0;
    ctx.stroke();
    ctx.restore();

    // Distinct Character Hair Silhouette
    ctx.fillStyle = pal.hair;
    if (pal.style === "spiky_jacket") {
      ctx.beginPath();
      ctx.moveTo(head.x - 20 * sc, head.y - headR * 0.75);
      ctx.lineTo(head.x - 12 * sc, head.y - headR * 1.45);
      ctx.lineTo(head.x - 2 * sc, head.y - headR * 1.02);
      ctx.lineTo(head.x + 8 * sc, head.y - headR * 1.50);
      ctx.lineTo(head.x + 18 * sc, head.y - headR * 0.82);
      ctx.closePath();
      ctx.fill();
    } else if (pal.style === "elder_coat") {
      ctx.beginPath();
      ctx.arc(head.x, head.y - headR * 0.25, headR * 0.96, Math.PI * 1.08, Math.PI * 1.92);
      ctx.lineWidth = 5 * sc;
      ctx.strokeStyle = pal.hair;
      ctx.stroke();
    } else {
      ctx.beginPath();
      ctx.moveTo(head.x - 16 * sc, head.y - headR * 0.86);
      ctx.quadraticCurveTo(head.x - 2 * sc, head.y - headR * 1.42, head.x + f * 17 * sc, head.y - headR * 1.02);
      ctx.quadraticCurveTo(head.x + f * 3 * sc, head.y - headR * 0.9, head.x - 16 * sc, head.y - headR * 0.86);
      ctx.closePath();
      ctx.fill();
    }

    // Expressive Eye Tracking + Blink + Glasses
    const blink = (t % 3.7) > 3.59 && emotion !== "shocked";
    let gx = f * 3.2 * sc, gy = 0;
    if (lookDx !== null) {
      const ld = Math.max(1, Math.hypot(lookDx, lookDy || 0));
      gx = (lookDx / ld) * 4.2 * sc;
      gy = ((lookDy || 0) / ld) * 2.5 * sc;
    }
    const exL = head.x + f * 3 * sc - 9 * sc;
    const exR = head.x + f * 3 * sc + 9 * sc;
    const ey = head.y - 2 * sc;

    if (blink) {
      ctx.strokeStyle = ink;
      ctx.lineWidth = 2.4 * sc;
      [exL, exR].forEach((ex) => {
        ctx.beginPath(); ctx.moveTo(ex - 5 * sc, ey); ctx.lineTo(ex + 5 * sc, ey); ctx.stroke();
      });
    } else {
      const er = emotion === "shocked" ? 6.8 * sc : 5.0 * sc;
      [exL, exR].forEach((ex) => {
        ctx.fillStyle = "#ffffff";
        ctx.strokeStyle = ink;
        ctx.lineWidth = 1.9 * sc;
        ctx.beginPath(); ctx.arc(ex, ey, er, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
        const pr = emotion === "shocked" ? er * 0.34 : er * 0.52;
        ctx.fillStyle = ink;
        ctx.beginPath(); ctx.arc(ex + gx * 0.5, ey + gy * 0.5, pr, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = "#ffffff";
        ctx.beginPath(); ctx.arc(ex + gx * 0.5 - 1.1 * sc, ey + gy * 0.5 - 1.1 * sc, er * 0.18, 0, Math.PI * 2); ctx.fill();
      });
      // Eyebrows
      ctx.strokeStyle = ink;
      ctx.lineWidth = 2.5 * sc;
      ctx.lineCap = "round";
      if (emotion === "fierce" || emotion === "smug") {
        ctx.beginPath();
        ctx.moveTo(exL - 6 * sc, ey - 12 * sc); ctx.lineTo(exL + 5 * sc, ey - 7 * sc);
        ctx.moveTo(exR - 5 * sc, ey - 7 * sc); ctx.lineTo(exR + 6 * sc, ey - 12 * sc);
        ctx.stroke();
      } else if (emotion === "worried" || emotion === "shocked") {
        ctx.beginPath();
        ctx.moveTo(exL - 6 * sc, ey - 7 * sc); ctx.lineTo(exL + 5 * sc, ey - 12 * sc);
        ctx.moveTo(exR - 5 * sc, ey - 12 * sc); ctx.lineTo(exR + 6 * sc, ey - 7 * sc);
        ctx.stroke();
      } else {
        ctx.beginPath();
        ctx.moveTo(exL - 5 * sc, ey - 10 * sc); ctx.lineTo(exL + 5 * sc, ey - 9 * sc);
        ctx.moveTo(exR - 5 * sc, ey - 9 * sc); ctx.lineTo(exR + 5 * sc, ey - 10 * sc);
        ctx.stroke();
      }
    }

    // Round tactical glasses for Elder 88
    if (pal.glasses) {
      ctx.strokeStyle = "#334155";
      ctx.lineWidth = 2.2 * sc;
      ctx.beginPath(); ctx.arc(exL, ey, 7.6 * sc, 0, Math.PI * 2); ctx.stroke();
      ctx.beginPath(); ctx.arc(exR, ey, 7.6 * sc, 0, Math.PI * 2); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(exL + 7.6 * sc, ey); ctx.lineTo(exR - 7.6 * sc, ey); ctx.stroke();
    }

    // Emote overlays
    if (emote === "sweat") {
      const swY = head.y - 12 * sc + ((t * 15) % 13) * sc;
      const swX = head.x - f * 22 * sc;
      ctx.fillStyle = "#38bdf8";
      ctx.beginPath();
      ctx.moveTo(swX, swY - 7 * sc);
      ctx.quadraticCurveTo(swX + 5 * sc, swY + 2 * sc, swX, swY + 6 * sc);
      ctx.quadraticCurveTo(swX - 5 * sc, swY + 2 * sc, swX, swY - 7 * sc);
      ctx.fill();
    } else if (emote === "exclaim") {
      const pop = 1 + Math.sin(t * 14) * 0.12;
      ctx.save();
      ctx.translate(head.x + f * 28 * sc, head.y - 32 * sc);
      ctx.scale(pop, pop);
      ctx.fillStyle = "#ef4444";
      ctx.font = `900 ${Math.round(30 * sc)}px "Segoe UI", sans-serif`;
      ctx.textAlign = "center";
      ctx.fillText("!", 0, 0);
      ctx.restore();
    } else if (emote === "spark") {
      const rSp = (9 + Math.sin(t * 11) * 3) * sc;
      const sx = head.x + f * 26 * sc, sy = head.y - 26 * sc;
      ctx.fillStyle = "#facc15";
      ctx.beginPath();
      ctx.moveTo(sx, sy - rSp); ctx.lineTo(sx + rSp * 0.3, sy - rSp * 0.3);
      ctx.lineTo(sx + rSp, sy); ctx.lineTo(sx + rSp * 0.3, sy + rSp * 0.3);
      ctx.lineTo(sx, sy + rSp); ctx.lineTo(sx - rSp * 0.3, sy + rSp * 0.3);
      ctx.lineTo(sx - rSp, sy); ctx.lineTo(sx - rSp * 0.3, sy - rSp * 0.3);
      ctx.closePath();
      ctx.fill();
    }

    // Lip-Sync Mouth
    const mx = head.x + f * 3 * sc;
    const my = head.y + 11 * sc;
    const vis = speaking ? speech.viseme : "closed";
    ctx.strokeStyle = ink;
    ctx.lineWidth = 2.3 * sc;
    ctx.fillStyle = "#b91c1c";
    if (action === "panic_scream" || emotion === "shocked" || vis === "round") {
      ctx.beginPath();
      ctx.ellipse(mx, my + 1 * sc, 5.2 * sc, 6.8 * sc, 0, 0, Math.PI * 2);
      ctx.fill(); ctx.stroke();
    } else if (vis === "wide") {
      ctx.beginPath();
      ctx.arc(mx, my - 1 * sc, 7.4 * sc, 0, Math.PI);
      ctx.closePath();
      ctx.fill(); ctx.stroke();
    } else if (vis === "small") {
      ctx.beginPath();
      ctx.ellipse(mx, my + 1 * sc, 4.4 * sc, 3.0 * sc, 0, 0, Math.PI * 2);
      ctx.fill(); ctx.stroke();
    } else if (emotion === "smug" || emotion === "proud") {
      ctx.beginPath();
      ctx.arc(mx, my - 2 * sc, 7.2 * sc, 0.14 * Math.PI, 0.86 * Math.PI);
      ctx.stroke();
    } else if (emotion === "worried" || emotion === "fierce") {
      ctx.beginPath();
      ctx.moveTo(mx - 6 * sc, my + 3 * sc);
      ctx.quadraticCurveTo(mx, my - 2 * sc, mx + 6 * sc, my + 3 * sc);
      ctx.stroke();
    } else {
      ctx.beginPath();
      ctx.moveTo(mx - 5.5 * sc, my + 1 * sc);
      ctx.lineTo(mx + 5.5 * sc, my + 1 * sc);
      ctx.stroke();
    }

    ctx.restore();
    return { head, hip, sh, re, le };
  }

  // --- 4 Reusable Industrial Underground Bunker Environments ---
  function drawBunkerRoom(roomType, cue, t, dur) {
    const bx = W * (IS_PORTRAIT ? 0.085 : 0.105);
    const bw = W - bx * 2;
    const by = H * (IS_PORTRAIT ? 0.220 : 0.188);
    const floorLine = H * (IS_PORTRAIT ? 0.625 : 0.772);
    const bh = floorLine - by;
    const alert = clamp(cue.alert_level ?? 0.2);

    const isNight = roomType === "bunker_night_corridor";
    const isTwist = roomType === "bunker_twist_blueprint";
    const isCafe = roomType === "bunker_cafeteria";

    // Palette per bunker room
    const ceilTop = isTwist ? "#050a18" : isNight ? "#060c19" : isCafe ? "#172030" : "#111827";
    const ceilBot = isTwist ? "#0b1730" : isNight ? "#0d1a30" : isCafe ? "#243044" : "#1e293b";
    const wallSide0 = isTwist ? "#071022" : isNight ? "#081224" : "#151f30";
    const wallSide1 = isTwist ? "#0f1e3b" : isNight ? "#12213b" : "#273449";
    const back0 = isTwist ? "#0e2040" : isNight ? "#10213d" : isCafe ? "#2d3b52" : "#263347";
    const back1 = isTwist ? "#071124" : isNight ? "#091326" : "#172031";

    // Ceiling
    const gC = ctx.createLinearGradient(0, 0, 0, by);
    gC.addColorStop(0, ceilTop);
    gC.addColorStop(1, ceilBot);
    ctx.fillStyle = gC;
    ctx.fillRect(0, 0, W, by);

    // Side Walls
    const gL = ctx.createLinearGradient(0, 0, bx, 0);
    gL.addColorStop(0, wallSide0); gL.addColorStop(1, wallSide1);
    ctx.fillStyle = gL;
    ctx.beginPath();
    ctx.moveTo(0, 0); ctx.lineTo(bx, by); ctx.lineTo(bx, floorLine); ctx.lineTo(0, H);
    ctx.closePath(); ctx.fill();

    const gR = ctx.createLinearGradient(W, 0, W - bx, 0);
    gR.addColorStop(0, wallSide0); gR.addColorStop(1, wallSide1);
    ctx.fillStyle = gR;
    ctx.beginPath();
    ctx.moveTo(W, 0); ctx.lineTo(W - bx, by); ctx.lineTo(W - bx, floorLine); ctx.lineTo(W, H);
    ctx.closePath(); ctx.fill();

    // Industrial Concrete Floor
    const gF = ctx.createLinearGradient(0, floorLine, 0, H);
    gF.addColorStop(0, isNight ? "#111d33" : "#233044");
    gF.addColorStop(0.55, isNight ? "#0b1426" : "#172132");
    gF.addColorStop(1, "#090e1a");
    ctx.fillStyle = gF;
    ctx.beginPath();
    ctx.moveTo(bx, floorLine); ctx.lineTo(W - bx, floorLine); ctx.lineTo(W, H); ctx.lineTo(0, H);
    ctx.closePath(); ctx.fill();

    // Concrete Floor Grid + Hazard Yellow/Black Baseboard Strip
    ctx.strokeStyle = isTwist ? "rgba(56,189,248,0.16)" : "rgba(148,163,184,0.16)";
    ctx.lineWidth = 1.6 * S;
    for (let i = 1; i < 6; i++) {
      ctx.beginPath();
      ctx.moveTo(lerp(bx, W - bx, i / 6), floorLine);
      ctx.lineTo(lerp(-W * 0.2, W * 1.2, i / 6), H);
      ctx.stroke();
    }
    for (let r = 1; r <= 4; r++) {
      const ry = lerp(floorLine, H, Math.pow(r / 4, 1.45));
      ctx.beginPath(); ctx.moveTo(0, ry); ctx.lineTo(W, ry); ctx.stroke();
    }

    // Back Reinforced Bunker Wall
    const gB = ctx.createRadialGradient(W * 0.5, by + bh * 0.3, 30 * S, W * 0.5, by + bh * 0.5, bw * 0.85);
    gB.addColorStop(0, back0); gB.addColorStop(1, back1);
    ctx.fillStyle = gB;
    ctx.fillRect(bx, by, bw, bh);

    // Subtle Blueprint Grid for Twist Room or Steel Panel Seams for Bunker
    if (isTwist) {
      ctx.strokeStyle = "rgba(56,189,248,0.11)";
      ctx.lineWidth = 1.2 * S;
      for (let gx = bx; gx <= W - bx; gx += 42 * S) {
        ctx.beginPath(); ctx.moveTo(gx, by); ctx.lineTo(gx, floorLine); ctx.stroke();
      }
      for (let gy = by; gy <= floorLine; gy += 42 * S) {
        ctx.beginPath(); ctx.moveTo(bx, gy); ctx.lineTo(W - bx, gy); ctx.stroke();
      }
    } else {
      ctx.strokeStyle = "rgba(15,23,42,0.55)";
      ctx.lineWidth = 2.2 * S;
      for (let i = 1; i < 5; i++) {
        const px = lerp(bx, W - bx, i / 5);
        ctx.beginPath(); ctx.moveTo(px, by); ctx.lineTo(px, floorLine); ctx.stroke();
      }
      // Yellow-black hazard warning trim right above floor
      const stripH = 14 * S;
      ctx.save();
      ctx.beginPath(); ctx.rect(bx, floorLine - stripH, bw, stripH); ctx.clip();
      ctx.fillStyle = "#eab308";
      ctx.fillRect(bx, floorLine - stripH, bw, stripH);
      ctx.fillStyle = "#18181b";
      for (let sx = bx - 30 * S; sx < W - bx + 30 * S; sx += 28 * S) {
        ctx.beginPath();
        ctx.moveTo(sx, floorLine); ctx.lineTo(sx + 14 * S, floorLine);
        ctx.lineTo(sx + 24 * S, floorLine - stripH); ctx.lineTo(sx + 10 * S, floorLine - stripH);
        ctx.closePath(); ctx.fill();
      }
      ctx.restore();
    }

    // Room Perspective Seam Lines
    ctx.strokeStyle = "rgba(148,163,184,0.34)";
    ctx.lineWidth = 2.2 * S;
    ctx.beginPath();
    ctx.moveTo(0, 0); ctx.lineTo(bx, by);
    ctx.moveTo(W, 0); ctx.lineTo(W - bx, by);
    ctx.moveTo(0, H); ctx.lineTo(bx, floorLine);
    ctx.moveTo(W, H); ctx.lineTo(W - bx, floorLine);
    ctx.strokeRect(bx, by, bw, bh);
    ctx.stroke();

    // Overhead Industrial Fluorescent Bar + Ceiling Acoustic Sensor Dome!
    const lampCol = isNight ? "rgba(56,189,248,0.55)" : isTwist ? "rgba(56,189,248,0.75)" : "rgba(226,232,240,0.82)";
    ctx.save();
    ctx.fillStyle = lampCol;
    ctx.shadowColor = lampCol;
    ctx.shadowBlur = 18 * S;
    roundRect(W * 0.34, by - 22 * S, W * 0.32, 10 * S, 5 * S);
    ctx.fill();
    ctx.restore();

    // Heavy Blast Door on Back Wall for bunker_hall
    if (roomType === "bunker_hall") {
      const doorMode = cue.door_mode || "locked_red";
      const openRatio = doorMode === "closing" ? clamp(1.0 - easeOutQuart(clamp(t / 1.8))) : 0.0;
      const dw = (IS_PORTRAIT ? 260 : 195) * S;
      const dh = (IS_PORTRAIT ? 290 : 200) * S;
      const dx = W * 0.5 - dw / 2;
      const dy = floorLine - dh;

      ctx.fillStyle = "#090d16";
      ctx.fillRect(dx, dy, dw, dh);
      ctx.save();
      ctx.beginPath(); ctx.rect(dx, dy, dw, dh); ctx.clip();
      const slide = (dw / 2) * openRatio;
      const gD = ctx.createLinearGradient(dx, dy, dx + dw, dy + dh);
      gD.addColorStop(0, "#475569"); gD.addColorStop(0.5, "#334155"); gD.addColorStop(1, "#1e293b");
      ctx.fillStyle = gD;
      ctx.strokeStyle = "#0f172a";
      ctx.lineWidth = 3 * S;
      ctx.fillRect(dx - slide, dy, dw / 2, dh); ctx.strokeRect(dx - slide, dy, dw / 2, dh);
      ctx.fillRect(dx + dw / 2 + slide, dy, dw / 2, dh); ctx.strokeRect(dx + dw / 2 + slide, dy, dw / 2, dh);
      // Giant embossed "07" on bunker vault door
      if (openRatio < 0.2) {
        ctx.fillStyle = "rgba(250,204,21,0.22)";
        ctx.font = `900 ${Math.round(78 * S)}px "Consolas", monospace`;
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText("07", W * 0.5, dy + dh * 0.52);
      }
      ctx.restore();
      ctx.strokeStyle = "#64748b";
      ctx.lineWidth = 5 * S;
      ctx.strokeRect(dx, dy, dw, dh);

      const ledCol = doorMode === "locked_amber" ? "#f59e0b" : "#ef4444";
      ctx.save();
      ctx.fillStyle = ledCol;
      ctx.shadowColor = ledCol;
      ctx.shadowBlur = 14 * S;
      roundRect(W * 0.5 - 42 * S, dy - 20 * S, 84 * S, 13 * S, 6 * S);
      ctx.fill();
      ctx.restore();

      // Background Crowd Silhouettes for Scene 1 ("100 people inside!")
      const crowdCount = cue.crowd_silhouettes || 0;
      if (crowdCount > 0) {
        ctx.save();
        ctx.fillStyle = "rgba(15,23,42,0.58)";
        for (let i = 0; i < crowdCount; i++) {
          const cx = lerp(bx + 44 * S, W - bx - 44 * S, i / Math.max(1, crowdCount - 1));
          const cy = floorLine - 16 * S;
          const bob = Math.sin(t * 2.1 + i * 1.3) * 3 * S;
          ctx.beginPath(); ctx.arc(cx, cy - 82 * S + bob, 14 * S, 0, Math.PI * 2); ctx.fill();
          roundRect(cx - 14 * S, cy - 66 * S + bob, 28 * S, 52 * S, 8 * S); ctx.fill();
        }
        ctx.restore();
      }
    }

    // Cafeteria Long Steel Table in background for bunker_cafeteria
    if (isCafe) {
      const tw = (IS_PORTRAIT ? 520 : 480) * S;
      const tx = W * 0.5 - tw / 2;
      const ty = floorLine - 72 * S;
      ctx.fillStyle = "#334155";
      ctx.strokeStyle = "#0f172a";
      ctx.lineWidth = 2.6 * S;
      roundRect(tx, ty, tw, 16 * S, 4 * S); ctx.fill(); ctx.stroke();
      ctx.fillRect(tx + 28 * S, ty + 16 * S, 12 * S, 64 * S);
      ctx.fillRect(tx + tw - 40 * S, ty + 16 * S, 12 * S, 64 * S);
    }

    // Night Corridor Sweeping Red Acoustic Scanner Laser Beam!
    if (isNight) {
      const scanX = lerp(bx + 80 * S, W - bx - 80 * S, 0.5 + 0.45 * Math.sin(t * 1.25));
      ctx.save();
      ctx.globalCompositeOperation = "lighter";
      const gScan = ctx.createLinearGradient(W * 0.5, by, scanX, floorLine);
      gScan.addColorStop(0, "rgba(239,68,68,0.45)");
      gScan.addColorStop(1, "rgba(239,68,68,0.06)");
      ctx.fillStyle = gScan;
      ctx.beginPath();
      ctx.moveTo(W * 0.5 - 12 * S, by);
      ctx.lineTo(W * 0.5 + 12 * S, by);
      ctx.lineTo(scanX + 95 * S, floorLine + 40 * S);
      ctx.lineTo(scanX - 95 * S, floorLine + 40 * S);
      ctx.closePath();
      ctx.fill();
      ctx.restore();
    }

    // Pulsing Red Emergency Strobe Wash proportional to alert_level
    if (alert > 0.25) {
      const pulse = 0.5 + 0.5 * Math.sin(t * (alert > 0.7 ? 12 : 5));
      const vig = ctx.createRadialGradient(W * 0.5, H * 0.48, W * 0.2, W * 0.5, H * 0.48, W * 0.78);
      vig.addColorStop(0, "rgba(0,0,0,0)");
      vig.addColorStop(1, `rgba(220,38,38,${alert * 0.28 * pulse})`);
      ctx.fillStyle = vig;
      ctx.fillRect(0, 0, W, H);
    }

    return { bx, bw, by, bh, floorLine };
  }

  // --- Reusable 60 FPS Telemetry Wall Widgets (Driven 100% by JSON visual_cue!) ---
  function drawDecibelMeter(cx, cy, w, h, curDb, threshold, t) {
    const over = curDb >= threshold;
    const accent = over ? "#ef4444" : curDb >= threshold - 10 ? "#f59e0b" : "#10b981";
    ctx.save();
    roundRect(cx - w / 2, cy - h / 2, w, h, 14 * S);
    ctx.fillStyle = "rgba(9,13,24,0.92)";
    ctx.fill();
    ctx.strokeStyle = accent;
    ctx.lineWidth = 2.8 * S;
    ctx.stroke();

    // Left readout number
    ctx.fillStyle = accent;
    ctx.font = `900 ${Math.round((IS_PORTRAIT ? 42 : 32) * S)}px "Consolas", monospace`;
    ctx.textAlign = "left";
    ctx.textBaseline = "middle";
    ctx.fillText(`${Math.round(curDb)} dB`, cx - w / 2 + 20 * S, cy - 6 * S);

    ctx.fillStyle = "#94a3b8";
    ctx.font = `700 ${Math.round((IS_PORTRAIT ? 15 : 13) * S)}px "Segoe UI", sans-serif`;
    ctx.fillText(over ? "VƯỢT NGƯỠNG 60 dB!" : "GIỚI HẠN: 60 dB", cx - w / 2 + 20 * S, cy + (IS_PORTRAIT ? 24 : 19) * S);

    // Right animated 18-bar equalizer spectrum
    const bars = 18;
    const bx0 = cx - w * 0.06;
    const bwTot = w * 0.51;
    const barW = (bwTot / bars) * 0.68;
    const step = bwTot / bars;
    const normDb = clamp(curDb / 100);
    for (let i = 0; i < bars; i++) {
      const wave = 0.45 + 0.55 * Math.abs(Math.sin(t * 14 + i * 0.72));
      const bh = Math.max(6 * S, (h - 26 * S) * normDb * wave);
      const bx = bx0 + i * step;
      const by = cy + (h - 22 * S) / 2 - bh;
      const isHot = (i / bars) > 0.6 && over;
      ctx.fillStyle = isHot ? "#ef4444" : accent;
      roundRect(bx, by, barW, bh, 3 * S);
      ctx.fill();
    }
    ctx.restore();
  }

  function drawSceneWidgets(sc, room, t, dur) {
    const cue = sc.visual_cue || {};
    const u = clamp(t / Math.max(0.5, dur));
    const cx = IS_PORTRAIT ? W * 0.48 : W * 0.50;
    const topY = room.by + (IS_PORTRAIT ? 48 : 22) * S;

    // Live Survivor Counter Top Strip (Always shows series continuity!)
    const sStart = cue.survivors_start ?? 100;
    const sEnd = cue.survivors_end ?? sStart;
    const dropU = cue.drop_at_u ?? 0.55;
    const curSurv = u < dropU ? sStart : Math.round(lerp(sStart, sEnd, clamp((u - dropU) / 0.18)));
    const dropped = curSurv < sStart;

    const stripW = (IS_PORTRAIT ? 690 : 610) * S;
    const stripH = (IS_PORTRAIT ? 64 : 40) * S;
    ctx.save();
    roundRect(cx - stripW / 2, topY - stripH / 2, stripW, stripH, 12 * S);
    ctx.fillStyle = "rgba(9,13,24,0.92)";
    ctx.fill();
    ctx.strokeStyle = dropped ? "#ef4444" : "rgba(250,204,21,0.55)";
    ctx.lineWidth = 2.4 * S;
    ctx.stroke();

    ctx.textBaseline = "middle";
    ctx.textAlign = "left";
    ctx.fillStyle = dropped ? "#ef4444" : "#facc15";
    ctx.font = `900 ${Math.round((IS_PORTRAIT ? 26 : 19) * S)}px "Consolas", monospace`;
    ctx.fillText(`CÒN LẠI: ${curSurv}/100`, cx - stripW / 2 + 22 * S, topY + 1 * S);

    ctx.textAlign = "right";
    ctx.fillStyle = "#e2e8f0";
    ctx.font = `800 ${Math.round((IS_PORTRAIT ? 22 : 16) * S)}px "Consolas", monospace`;
    ctx.fillText(cue.clock_text || "QUỸ: 10 TỶ", cx + stripW / 2 - 22 * S, topY + 1 * S);
    ctx.restore();

    const wType = cue.hud_widget || "";
    const midY = topY + (IS_PORTRAIT ? 128 : 74) * S;

    if (wType === "bunker_intro_board") {
      const sp = springStep(t - 0.5, 185, 17);
      const cw = (IS_PORTRAIT ? 620 : 540) * S;
      const ch = (IS_PORTRAIT ? 132 : 96) * S;
      ctx.save();
      ctx.translate(cx, midY + (IS_PORTRAIT ? 18 : 6) * S);
      ctx.scale(sp, sp);
      roundRect(-cw / 2, -ch / 2, cw, ch, 16 * S);
      ctx.fillStyle = "rgba(15,23,42,0.92)";
      ctx.fill();
      ctx.strokeStyle = "#facc15";
      ctx.lineWidth = 3 * S;
      ctx.stroke();
      ctx.fillStyle = "#facc15";
      ctx.font = `900 ${Math.round((IS_PORTRAIT ? 44 : 34) * S)}px "Segoe UI", sans-serif`;
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(cue.prize_label || "QUỸ THƯỞNG: 10 TỶ", 0, -18 * S);
      ctx.fillStyle = "#38bdf8";
      ctx.font = `800 ${Math.round((IS_PORTRAIT ? 23 : 18) * S)}px "Segoe UI", sans-serif`;
      ctx.fillText(cue.sub_metric || "CHIA ĐỀU CHO NGƯỜI TRỤ ĐẾN NGÀY 7", 0, 26 * S);
      ctx.restore();
    } else if (wType === "rule_and_db") {
      const sp = springStep(t - 0.35, 195, 17);
      const cw = (IS_PORTRAIT ? 680 : 600) * S;
      const ch = (IS_PORTRAIT ? 100 : 72) * S;
      ctx.save();
      ctx.translate(cx, midY - (IS_PORTRAIT ? 6 : 12) * S);
      ctx.scale(sp, sp);
      roundRect(-cw / 2, -ch / 2, cw, ch, 14 * S);
      ctx.fillStyle = "rgba(127,29,29,0.92)";
      ctx.fill();
      ctx.strokeStyle = "#ef4444";
      ctx.lineWidth = 3 * S;
      ctx.stroke();
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillStyle = "#ffffff";
      ctx.font = `900 ${Math.round((IS_PORTRAIT ? 28 : 22) * S)}px "Segoe UI", sans-serif`;
      ctx.fillText(cue.rule_title || "LUẬT NGÀY 1: IM LẶNG", 0, -14 * S);
      ctx.fillStyle = "#fde047";
      ctx.font = `800 ${Math.round((IS_PORTRAIT ? 20 : 15) * S)}px "Segoe UI", sans-serif`;
      ctx.fillText(cue.rule_sub || "VƯỢT 60 dB = LOẠI NGAY", 0, 18 * S);
      ctx.restore();

      const spikeU = cue.db_spike_u ?? 0.54;
      const spikeEnv = Math.exp(-Math.pow((u - spikeU) / 0.11, 2));
      const curDb = lerp(cue.db_base ?? 40, cue.db_spike ?? 84, spikeEnv) + Math.sin(t * 17) * 3;
      drawDecibelMeter(cx, midY + (IS_PORTRAIT ? 120 : 68) * S, (IS_PORTRAIT ? 620 : 520) * S, (IS_PORTRAIT ? 94 : 60) * S, curDb, 60, t);
    } else if (wType === "db_safe_meter") {
      const curDb = (cue.db_base ?? 32) + Math.sin(t * 9) * 5;
      drawDecibelMeter(cx, midY - (IS_PORTRAIT ? 10 : 12) * S, (IS_PORTRAIT ? 620 : 520) * S, (IS_PORTRAIT ? 90 : 58) * S, curDb, 60, t);
      const cards = cue.info_cards || [];
      if (cards.length) {
        const cw = (IS_PORTRAIT ? 204 : 178) * S;
        const ch = (IS_PORTRAIT ? 104 : 62) * S;
        const gap = 18 * S;
        const sx = cx - (cw * cards.length + gap * (cards.length - 1)) / 2;
        const cy = midY + (IS_PORTRAIT ? 116 : 58) * S;
        cards.forEach((c, idx) => {
          const sp = springStep(t - (0.5 + idx * 0.45), 190, 17);
          if (sp <= 0.01) return;
          ctx.save();
          ctx.translate(sx + idx * (cw + gap) + cw / 2, cy);
          ctx.scale(sp, sp);
          roundRect(-cw / 2, -ch / 2, cw, ch, 12 * S);
          ctx.fillStyle = "rgba(15,23,42,0.92)";
          ctx.fill();
          ctx.strokeStyle = c.color || "#38bdf8";
          ctx.lineWidth = 2.4 * S;
          ctx.stroke();
          ctx.textAlign = "center";
          ctx.textBaseline = "middle";
          ctx.fillStyle = "#cbd5e1";
          ctx.font = `700 ${Math.round((IS_PORTRAIT ? 17 : 13) * S)}px "Segoe UI", sans-serif`;
          ctx.fillText(c.label, 0, -18 * S);
          ctx.fillStyle = c.color || "#ffffff";
          ctx.font = `900 ${Math.round((IS_PORTRAIT ? 30 : 23) * S)}px "Consolas", monospace`;
          ctx.fillText(c.val, 0, 16 * S);
          ctx.restore();
        });
      }
    } else if (wType === "prize_math_split") {
      const lc = cue.left_card || {};
      const rc = cue.right_card || {};
      const cw = (IS_PORTRAIT ? 330 : 290) * S;
      const ch = (IS_PORTRAIT ? 172 : 122) * S;
      const gap = (IS_PORTRAIT ? 28 : 42) * S;
      const cy = midY + (IS_PORTRAIT ? 32 : 16) * S;
      [
        { card: lc, x: cx - cw / 2 - gap / 2, delay: 0.35 },
        { card: rc, x: cx + cw / 2 + gap / 2, delay: 1.45 },
      ].forEach(({ card, x, delay }) => {
        const sp = springStep(t - delay, 185, 16);
        if (sp <= 0.01) return;
        ctx.save();
        ctx.translate(x, cy);
        ctx.scale(sp, sp);
        roundRect(-cw / 2, -ch / 2, cw, ch, 16 * S);
        ctx.fillStyle = "rgba(9,13,24,0.94)";
        ctx.fill();
        ctx.strokeStyle = card.color || "#38bdf8";
        ctx.lineWidth = 3 * S;
        ctx.stroke();
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillStyle = "#94a3b8";
        ctx.font = `800 ${Math.round((IS_PORTRAIT ? 19 : 15) * S)}px "Segoe UI", sans-serif`;
        ctx.fillText(card.title || "", 0, -ch * 0.28);
        ctx.fillStyle = card.color || "#ffffff";
        ctx.font = `900 ${Math.round((IS_PORTRAIT ? 42 : 32) * S)}px "Segoe UI", sans-serif`;
        ctx.fillText(card.big || "", 0, 4 * S);
        ctx.fillStyle = "#e2e8f0";
        ctx.font = `700 ${Math.round((IS_PORTRAIT ? 17 : 13) * S)}px "Segoe UI", sans-serif`;
        ctx.fillText(card.sub || "", 0, ch * 0.31);
        ctx.restore();
      });
    } else if (wType === "db_crash_alert" || wType === "night_sensor_scan" || wType === "danger_tension_meter") {
      const spikeU = cue.db_spike_u ?? 0.5;
      const env = Math.exp(-Math.pow((u - spikeU) / 0.14, 2));
      const curDb = lerp(cue.db_base ?? 36, cue.db_spike ?? 88, env) + Math.sin(t * 16) * 2.5;
      drawDecibelMeter(cx, midY + (IS_PORTRAIT ? 4 : -6) * S, (IS_PORTRAIT ? 640 : 560) * S, (IS_PORTRAIT ? 104 : 74) * S, curDb, 60, t);

      if (wType === "db_crash_alert" && u > spikeU - 0.04) {
        const sp = springStep((u - (spikeU - 0.04)) * dur, 210, 16);
        ctx.save();
        ctx.translate(cx, midY + (IS_PORTRAIT ? 100 : 62) * S);
        ctx.scale(sp, sp);
        roundRect(-270 * S, -26 * S, 540 * S, 52 * S, 26 * S);
        ctx.fillStyle = "#dc2626";
        ctx.fill();
        ctx.fillStyle = "#ffffff";
        ctx.font = `900 ${Math.round((IS_PORTRAIT ? 24 : 18) * S)}px "Segoe UI", sans-serif`;
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText(cue.crash_label || "PHÁT HIỆN 88 dB!", 0, 1 * S);
        ctx.restore();
      }
    } else if (wType === "fine_print_twist") {
      // Tactical Magnified Loophole Fine-Print Card + 95 dB Red Siren Meter!
      const sp = springStep(t - 0.15, 200, 17);
      const cw = (IS_PORTRAIT ? 700 : 650) * S;
      const ch = (IS_PORTRAIT ? 124 : 84) * S;
      ctx.save();
      ctx.translate(cx, midY + (IS_PORTRAIT ? 6 : -6) * S);
      ctx.scale(sp, sp);
      ctx.shadowColor = "rgba(56,189,248,0.42)";
      ctx.shadowBlur = 22 * S;
      roundRect(-cw / 2, -ch / 2, cw, ch, 16 * S);
      ctx.fillStyle = "rgba(9,19,38,0.96)";
      ctx.fill();
      ctx.shadowBlur = 0;
      ctx.strokeStyle = "#38bdf8";
      ctx.lineWidth = 3 * S;
      ctx.stroke();

      ctx.fillStyle = "#38bdf8";
      ctx.font = `800 ${Math.round((IS_PORTRAIT ? 18 : 14) * S)}px "Consolas", monospace`;
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText("🔍 PHÓNG TO DÒNG CHỮ NHỎ GÓC BẢNG LUẬT", 0, -ch * 0.25);

      ctx.fillStyle = "#facc15";
      let fLine = Math.round((IS_PORTRAIT ? 23 : 19) * S);
      ctx.font = `900 ${fLine}px "Segoe UI", sans-serif`;
      const txt = cue.fine_print_line || "";
      const mw = ctx.measureText(txt).width;
      if (mw > cw - 36 * S) {
        fLine = Math.max(13, Math.floor(fLine * ((cw - 36 * S) / mw)));
        ctx.font = `900 ${fLine}px "Segoe UI", sans-serif`;
      }
      ctx.fillText(txt, 0, ch * 0.16);
      ctx.restore();

      const curDb = 95 - Math.abs(Math.sin(t * 18)) * 4;
      drawDecibelMeter(cx, midY + (IS_PORTRAIT ? 132 : 70) * S, (IS_PORTRAIT ? 620 : 520) * S, (IS_PORTRAIT ? 88 : 56) * S, curDb, 60, t);
    } else if (wType === "cliffhanger_poll") {
      // Next Episode Teaser Banner + 2 Interactive Poll Option Cards!
      const bw = (IS_PORTRAIT ? 690 : 610) * S;
      const bh = (IS_PORTRAIT ? 52 : 34) * S;
      roundRect(cx - bw / 2, topY + (IS_PORTRAIT ? 64 : 40) * S - bh / 2, bw, bh, 12 * S);
      ctx.fillStyle = "rgba(217,119,6,0.92)";
      ctx.fill();
      ctx.fillStyle = "#ffffff";
      ctx.font = `900 ${Math.round((IS_PORTRAIT ? 23 : 17) * S)}px "Segoe UI", sans-serif`;
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(cue.next_rule_banner || "LUẬT NGÀY 2 ĐÃ LỘ DIỆN!", cx, topY + (IS_PORTRAIT ? 65 : 41) * S);

      const opts = cue.poll_options || [];
      const cw = (IS_PORTRAIT ? 336 : 294) * S;
      const ch = (IS_PORTRAIT ? 116 : 74) * S;
      const gap = (IS_PORTRAIT ? 20 : 28) * S;
      const py = topY + (IS_PORTRAIT ? 168 : 102) * S;
      opts.slice(0, 2).forEach((op, idx) => {
        const sp = springStep(t - (0.8 + idx * 0.45), 185, 16);
        if (sp <= 0.01) return;
        const ox = cx + (idx === 0 ? -(cw / 2 + gap / 2) : cw / 2 + gap / 2);
        const bob = Math.sin(t * 3.0 + idx * Math.PI) * 5 * S;
        ctx.save();
        ctx.translate(ox, py + bob);
        ctx.scale(sp, sp);
        roundRect(-cw / 2, -ch / 2, cw, ch, 16 * S);
        ctx.fillStyle = "rgba(9,13,24,0.94)";
        ctx.fill();
        ctx.strokeStyle = op.color || "#facc15";
        ctx.lineWidth = 3 * S;
        ctx.stroke();

        ctx.fillStyle = op.color || "#facc15";
        ctx.beginPath();
        ctx.arc(-cw / 2 + 40 * S, 0, (IS_PORTRAIT ? 24 : 19) * S, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = "#0f172a";
        ctx.font = `900 ${Math.round((IS_PORTRAIT ? 28 : 22) * S)}px "Segoe UI", sans-serif`;
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText(op.num || String(idx + 1), -cw / 2 + 40 * S, 1 * S);

        ctx.textAlign = "left";
        ctx.fillStyle = "#ffffff";
        ctx.font = `800 ${Math.round((IS_PORTRAIT ? 22 : 17) * S)}px "Segoe UI", sans-serif`;
        ctx.fillText(op.title || "", -cw / 2 + 76 * S, -14 * S);
        ctx.fillStyle = op.color || "#facc15";
        ctx.font = `700 ${Math.round((IS_PORTRAIT ? 17 : 13) * S)}px "Segoe UI", sans-serif`;
        ctx.fillText(op.sub || "", -cw / 2 + 76 * S, 16 * S);
        ctx.restore();
      });

      // Secret Note Zoom Callout Pill floating cleanly above/beside Elder 88 with zero head collision!
      if (cue.secret_note_text && t > 2.2) {
        const spN = springStep(t - 2.2, 185, 16);
        const nx = IS_PORTRAIT ? cx + 45 * S : W * 0.78;
        const ny = IS_PORTRAIT ? room.floorLine - 255 * S : room.floorLine - 165 * S;
        const nw = (IS_PORTRAIT ? 300 : 250) * S;
        const nh = (IS_PORTRAIT ? 60 : 48) * S;
        ctx.save();
        ctx.translate(nx, ny);
        ctx.scale(spN, spN);
        ctx.rotate(-0.04);
        roundRect(-nw / 2, -nh / 2, nw, nh, 8 * S);
        ctx.fillStyle = "#fef9c3";
        ctx.fill();
        ctx.strokeStyle = "#dc2626";
        ctx.lineWidth = 3 * S;
        ctx.stroke();
        ctx.fillStyle = "#b91c1c";
        ctx.font = `900 ${Math.round((IS_PORTRAIT ? 24 : 18) * S)}px "Segoe UI", sans-serif`;
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText(`✉ "${cue.secret_note_text}"`, 0, 1 * S);
        ctx.restore();
      }
    }
  }

  // --- Interactive World Props (Falling Trays, Alarm Box, Table Edge Trays) ---
  function drawSceneProps(sc, room, t, dur) {
    const props = sc.props || [];
    const u = clamp(t / Math.max(0.5, dur));
    const charY = room.floorLine + (IS_PORTRAIT ? 65 : 32) * S;

    props.forEach((p) => {
      const px = worldToStageX(p.x ?? 500);
      if (p.prop_type === "falling_trays" && u >= 0.44) {
        const ft = clamp((u - 0.44) / 0.16);
        const bounce = Math.abs(Math.sin(ft * Math.PI * 2.5)) * (1 - ft) * 42 * S;
        const ty = lerp(charY - 120 * S, charY - 6 * S, easeOutCubic(ft)) - bounce;
        // Expanding 88 dB red acoustic shockwave rings!
        for (let r = 0; r < 3; r++) {
          const age = ((u - 0.44) * 3.2 + r * 0.33) % 1.0;
          ctx.strokeStyle = `rgba(239,68,68,${(1 - age) * 0.78})`;
          ctx.lineWidth = 3.5 * S;
          ctx.beginPath();
          ctx.arc(px + 30 * S, charY - 22 * S, (30 + age * 240) * S, 0, Math.PI * 2);
          ctx.stroke();
        }
        // 3 clattering metallic trays
        [-42, 12, 68].forEach((ox, idx) => {
          ctx.save();
          ctx.translate(px + ox * S, ty - idx * 4 * S);
          ctx.rotate((idx - 1) * 0.35 * (1 - ft * 0.7));
          roundRect(-28 * S, -5 * S, 56 * S, 10 * S, 3 * S);
          ctx.fillStyle = "#cbd5e1";
          ctx.fill();
          ctx.strokeStyle = "#334155";
          ctx.lineWidth = 2 * S;
          ctx.stroke();
          ctx.restore();
        });
      } else if (p.prop_type === "alarm_wall_box") {
        const triggered = p.state === "triggered";
        const bx = px - 26 * S;
        const by = charY - (IS_PORTRAIT ? 185 : 155) * S;
        ctx.save();
        roundRect(bx, by, 52 * S, 64 * S, 8 * S);
        ctx.fillStyle = "#1e293b";
        ctx.fill();
        ctx.strokeStyle = triggered ? "#ef4444" : "#94a3b8";
        ctx.lineWidth = 2.6 * S;
        ctx.stroke();
        ctx.fillStyle = "#ef4444";
        ctx.shadowColor = "#ef4444";
        ctx.shadowBlur = (triggered ? 24 : 10) * S;
        ctx.beginPath();
        ctx.arc(px, by + 32 * S, 15 * S, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();

        // Overhead 95 dB siren waves blasting right above Hùng when triggered!
        if (triggered) {
          const spkX = worldToStageX(675);
          const spkY = room.floorLine - (IS_PORTRAIT ? 210 : 145) * S;
          for (let r = 0; r < 3; r++) {
            const age = (t * 2.2 + r * 0.33) % 1.0;
            ctx.strokeStyle = `rgba(239,68,68,${(1 - age) * 0.85})`;
            ctx.lineWidth = 4 * S;
            ctx.beginPath();
            ctx.arc(spkX, spkY, (22 + age * 210) * S, 0, Math.PI * 2);
            ctx.stroke();
          }
        }
      } else if (p.prop_type === "table_edge_trays") {
        const wobble = Math.sin(t * 22) * 0.08;
        const tx = px;
        const ty = charY - 82 * S;
        // Small foreground steel table corner
        ctx.fillStyle = "#475569";
        ctx.strokeStyle = "#0f172a";
        ctx.lineWidth = 2.4 * S;
        roundRect(tx - 65 * S, ty, 130 * S, 14 * S, 3 * S); ctx.fill(); ctx.stroke();
        ctx.fillRect(tx - 52 * S, ty + 14 * S, 10 * S, 68 * S);
        ctx.fillRect(tx + 42 * S, ty + 14 * S, 10 * S, 68 * S);
        // Teetering stack of steel trays right on left edge near Minh!
        ctx.save();
        ctx.translate(tx - 54 * S, ty - 4 * S);
        ctx.rotate(-0.18 + wobble);
        for (let k = 0; k < 3; k++) {
          roundRect(-30 * S, -10 * S * (k + 1), 60 * S, 9 * S, 3 * S);
          ctx.fillStyle = "#e2e8f0";
          ctx.fill();
          ctx.strokeStyle = "#334155";
          ctx.lineWidth = 1.8 * S;
          ctx.stroke();
        }
        ctx.restore();
      }
    });
  }

  // --- Generic Data-Driven Scene Renderer ---
  function renderDataScene(sc, tLocal, dur, speech, silenceLead) {
    const cue = sc.visual_cue || {};
    const inSilence = silenceLead >= 0.15 && tLocal < silenceLead;
    const tPost = Math.max(0, tLocal - silenceLead);
    const u = clamp(tLocal / Math.max(0.5, dur));

    // 0.42s Dead Silence Blackout Spotlight Tension right before Big Twist!
    if (inSilence) {
      ctx.fillStyle = "#04070f";
      ctx.fillRect(0, 0, W, H);
      const spot = ctx.createRadialGradient(W * 0.5, H * 0.56, 20 * S, W * 0.5, H * 0.56, 360 * S);
      spot.addColorStop(0, "rgba(250,204,21,0.28)");
      spot.addColorStop(0.55, "rgba(56,189,248,0.10)");
      spot.addColorStop(1, "rgba(4,7,15,0)");
      ctx.fillStyle = spot;
      ctx.fillRect(0, 0, W, H);
      drawBunkerStickman({
        x: W * 0.5,
        y: H * (IS_PORTRAIT ? 0.65 : 0.77),
        scale: (IS_PORTRAIT ? 1.06 : 0.94) * S,
        facing: 1,
        costume: "hero_07",
        roleLabel: "07",
        action: "step_back_guard",
        t: tLocal,
        emotion: "focused",
        wristband: "amber",
      });
      return;
    }

    // Smooth Camera Zoom + Pan + Impact Shake
    const cam = sc.camera || {};
    const zoom = lerp(cam.start_zoom ?? 1.0, cam.end_zoom ?? 1.04, easeInOutSine(u));
    const panDx = ((cam.start_x ?? 500) - lerp(cam.start_x ?? 500, cam.end_x ?? 500, easeInOutSine(u))) * 0.35 * S;
    let sx = 0, sy = 0;
    const shInt = cam.shake_intensity || 0;
    const shStart = silenceLead > 0 ? silenceLead + (cam.shake_start_sec || 0) : (cam.shake_start_sec || 0);
    const shDur = cam.shake_duration_sec || 0.75;
    if (shInt > 0 && tLocal >= shStart && tLocal < shStart + shDur) {
      const dec = 1 - (tLocal - shStart) / shDur;
      sx = Math.sin((tLocal - shStart) * 58) * shInt * dec * S;
      sy = Math.cos((tLocal - shStart) * 48) * shInt * 0.7 * dec * S;
    }

    ctx.save();
    ctx.translate(W * 0.5 + panDx + sx, H * 0.5 + sy);
    ctx.scale(zoom, zoom);
    ctx.translate(-W * 0.5, -H * 0.5);

    const roomType = cue.room || sc.background || "bunker_hall";
    const room = drawBunkerRoom(roomType, cue, tPost, dur);
    drawSceneWidgets(sc, room, tPost, dur);
    drawSceneProps(sc, room, tPost, dur);

    // Render all multi-character 2-Bone IK actors from JSON
    const charBaseY = room.floorLine + (IS_PORTRAIT ? 65 : 22) * S;
    const baseRatioScale = IS_PORTRAIT ? 1.02 : 0.78;
    const wbMap = cue.wristbands || {};
    const actors = sc.actors || [];

    actors.forEach((a) => {
      const ax = worldToStageX(lerp(a.start_x ?? 500, a.end_x ?? a.start_x ?? 500, easeOutCubic(clamp(u * 1.15))));
      const ay = charBaseY + (a.ground_offset_y || 0) * S;
      const lx = a.look_target_x != null ? worldToStageX(a.look_target_x) - ax : null;
      const ly = a.look_target_y != null ? a.look_target_y * S - ay : -20;
      const wb = wbMap[a.actor_id] || "green";
      const rig = drawBunkerStickman({
        x: ax,
        y: ay,
        scale: (a.scale || 1.0) * baseRatioScale * S,
        facing: a.facing || 1,
        costume: a.costume || "hero_07",
        roleLabel: a.role_label || "",
        action: a.action || "idle_talk",
        t: tPost + (a.phase_offset || 0),
        u,
        speech,
        speaking: Boolean(a.speaking),
        emotion: a.emotion || "focused",
        handProp: a.hand_prop || "none",
        lookDx: lx,
        lookDy: ly,
        emote: a.emote || "none",
        wristband: wb,
      });

      // Red Ceiling Sensor Target Reticle when locked onto hero or eliminated player!
      if (cue.sensor_lock_target === a.actor_id || wb === "red") {
        const pulse = 1 + Math.sin(tPost * 14) * 0.08;
        ctx.save();
        ctx.strokeStyle = "rgba(239,68,68,0.82)";
        ctx.lineWidth = 2.6 * S;
        ctx.setLineDash([8 * S, 6 * S]);
        ctx.beginPath();
        ctx.arc(rig.head.x, rig.head.y, 44 * S * pulse, 0, Math.PI * 2);
        ctx.stroke();
        ctx.restore();
      }
    });

    ctx.restore();

    // Cyan-white impact flash on Twist Payoff hit!
    if (silenceLead >= 0.15 && tPost < 0.28) {
      ctx.fillStyle = `rgba(254,240,138,${(1 - tPost / 0.28) * 0.52})`;
      ctx.fillRect(0, 0, W, H);
    }
  }

  // --- Safe-Zone Editorial HUD & WordBoundary Karaoke Captions (9:16 TikTok & 16:9 YouTube) ---
  function drawHUD(scene, tLocal, tGlobal, speech, silenceLead) {
    const isTwist = scene.role === "twist";
    const textCx = W * (IS_PORTRAIT ? 0.48 : 0.50);
    const maxTextW = W * (IS_PORTRAIT ? 0.78 : 0.86);
    const inSilence = silenceLead >= 0.15 && tLocal < silenceLead;
    const tPost = Math.max(0, tLocal - silenceLead);

    // Top Progress Bar
    const py = H * (IS_PORTRAIT ? 0.084 : 0.036);
    const bl = W * (IS_PORTRAIT ? 0.08 : 0.05);
    const br = W * (IS_PORTRAIT ? 0.82 : 0.95);
    roundRect(bl, py, br - bl, 7 * S, 4 * S);
    ctx.fillStyle = "rgba(255,255,255,0.18)";
    ctx.fill();
    roundRect(bl, py, (br - bl) * clamp(tGlobal / Math.max(0.1, DATA.totalDuration)), 7 * S, 4 * S);
    ctx.fillStyle = isTwist ? "#38bdf8" : "#f97316";
    ctx.fill();

    // Scene Pill Badge (top-center) + Persistent Episode Pill (top-right on 16:9, safely tucked on 9:16)
    const badge = (scene.year_tag || DATA.eraBadge || "").toUpperCase();
    if (badge) {
      ctx.font = `800 ${Math.round((IS_PORTRAIT ? 21 : 17) * S)}px "Segoe UI", system-ui, sans-serif`;
      const bw = Math.min(maxTextW, ctx.measureText(badge).width + 38 * S);
      const bh = (IS_PORTRAIT ? 40 : 32) * S;
      const by = H * (IS_PORTRAIT ? 0.104 : 0.058);
      roundRect(textCx - bw / 2, by, bw, bh, bh / 2);
      ctx.fillStyle = isTwist ? "rgba(14,165,233,0.94)" : "rgba(15,23,42,0.92)";
      ctx.strokeStyle = isTwist ? "#7dd3fc" : "#f97316";
      ctx.lineWidth = 2.2 * S;
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = "#ffffff";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(badge, textCx, by + bh / 2 + 1 * S);
    }

    // Episode Watermark Pill on 16:9 YouTube top-right
    if (!IS_PORTRAIT && DATA.episodeLabel) {
      const epTxt = `${DATA.seriesTag || "HẦM SỐ 7"} · ${DATA.episodeLabel}`.toUpperCase();
      ctx.font = `800 ${Math.round(15 * S)}px "Segoe UI", sans-serif`;
      const ew = ctx.measureText(epTxt).width + 26 * S;
      const eh = 28 * S;
      const ex = W * 0.95 - ew;
      const ey = H * 0.060;
      roundRect(ex, ey, ew, eh, 8 * S);
      ctx.fillStyle = "rgba(234,88,12,0.90)";
      ctx.fill();
      ctx.fillStyle = "#ffffff";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(epTxt, ex + ew / 2, ey + eh / 2 + 0.5 * S);
    }

    // Spring-Settled Punchy Headline
    if (scene.headline) {
      const hText = scene.headline.toUpperCase();
      const sp = springStep(tPost, 210, 19);
      const hy = H * (IS_PORTRAIT ? 0.165 : 0.145) + (1 - Math.min(1.04, sp)) * 16 * S;
      let fSize = Math.round((IS_PORTRAIT ? 56 : 40) * S);
      ctx.font = `900 ${fSize}px "Segoe UI", system-ui, sans-serif`;
      const mw = ctx.measureText(hText).width;
      if (mw > maxTextW) {
        fSize = Math.max(22, Math.floor(fSize * (maxTextW / mw)));
        ctx.font = `900 ${fSize}px "Segoe UI", system-ui, sans-serif`;
      }
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.lineJoin = "round";
      ctx.lineWidth = 9 * S;
      ctx.strokeStyle = "rgba(4,7,15,0.95)";
      ctx.strokeText(hText, textCx, hy);
      ctx.fillStyle = isTwist ? "#38bdf8" : "#facc15";
      ctx.fillText(hText, textCx, hy);
    }

    // Bottom Frosted Obsidian WordBoundary Karaoke Caption Box (9:16 Safe Zone y=70%..78%, 16:9 y=82%..95%)
    const lines = (scene.caption || "").split("\n").map((l) => l.trim()).filter(Boolean).slice(0, 2);
    if (lines.length) {
      let fCap = Math.round((IS_PORTRAIT ? 42 : 31) * S);
      ctx.font = `800 ${fCap}px "Segoe UI", system-ui, sans-serif`;
      let widest = 0;
      for (const ln of lines) widest = Math.max(widest, ctx.measureText(ln).width);
      if (widest > maxTextW - 36 * S) {
        fCap = Math.max(19, Math.floor(fCap * ((maxTextW - 36 * S) / widest)));
        ctx.font = `800 ${fCap}px "Segoe UI", system-ui, sans-serif`;
        widest = 0;
        for (const ln of lines) widest = Math.max(widest, ctx.measureText(ln).width);
      }

      const lineH = fCap * 1.32;
      const boxW = widest + 46 * S;
      const boxH = lines.length * lineH + 22 * S;
      const boxY = H * (IS_PORTRAIT ? 0.700 : 0.822);

      ctx.save();
      ctx.shadowColor = "rgba(0,0,0,0.45)";
      ctx.shadowBlur = 18 * S;
      roundRect(textCx - boxW / 2, boxY, boxW, boxH, 15 * S);
      ctx.fillStyle = "rgba(9,13,24,0.92)";
      ctx.fill();
      ctx.shadowBlur = 0;
      ctx.strokeStyle = isTwist ? "rgba(56,189,248,0.75)" : "rgba(249,115,22,0.72)";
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
        const ly = boxY + 11 * S + lineH * (li + 0.5);
        for (let wi = 0; wi < words.length; wi++) {
          const wd = words[wi];
          const gi = runIdx + wi;
          const isHit =
            !inSilence &&
            ((activeNorm && normToken(wd) === activeNorm) ||
              (gi === progIdx && speech.progress > 0 && speech.progress < 0.999));
          ctx.lineWidth = 5.5 * S;
          ctx.strokeStyle = "rgba(4,7,15,0.96)";
          ctx.strokeText(wd, curX, ly);
          ctx.fillStyle = isHit
            ? li === 0 ? "#facc15" : "#38bdf8"
            : li === 0 ? "#ffffff" : "#fde047";
          ctx.fillText(wd, curX, ly);
          curX += ctx.measureText(wd).width + spW;
        }
        runIdx += words.length;
      }
      ctx.restore();
    }
  }

  // --- High-CTR Cover Poster (9:16 TikTok Grid & 16:9 YouTube Thumbnail!) ---
  function renderCover() {
    const room = drawBunkerRoom("bunker_hall", { door_mode: "locked_red", alert_level: 0.65, crowd_silhouettes: 8 }, 2.0, 10.0);

    // Clean top gradient scrim drawn BEFORE widgets & cover text so 88 dB glows at 100% brightness!
    const topScrim = ctx.createLinearGradient(0, 0, 0, H * (IS_PORTRAIT ? 0.27 : 0.34));
    topScrim.addColorStop(0, "rgba(4,7,15,0.94)");
    topScrim.addColorStop(0.76, "rgba(9,13,24,0.72)");
    topScrim.addColorStop(1, "rgba(9,13,24,0)");
    ctx.fillStyle = topScrim;
    ctx.fillRect(0, 0, W, H * (IS_PORTRAIT ? 0.27 : 0.34));

    // Dramatic bright-red decibel bar mounted clearly beneath subline pill!
    const dbY = IS_PORTRAIT ? room.by + 148 * S : room.by + 168 * S;
    drawDecibelMeter(W * 0.5, dbY, (IS_PORTRAIT ? 640 : 540) * S, (IS_PORTRAIT ? 104 : 74) * S, 88, 60, 1.4);

    // Dramatic Face-Off: Minh (07 - Hero Orange) vs Hùng (42 - Bully Red) in foreground!
    const fy = room.floorLine + (IS_PORTRAIT ? 75 : 26) * S;
    const scHero = (IS_PORTRAIT ? 1.18 : 0.96) * S;
    drawBunkerStickman({
      x: W * (IS_PORTRAIT ? 0.34 : 0.28),
      y: fy,
      scale: scHero,
      facing: 1,
      costume: "hero_07",
      roleLabel: "07",
      action: "shush_finger",
      t: 1.2,
      emotion: "focused",
      wristband: "green",
      lookDx: 260,
    });
    drawBunkerStickman({
      x: W * (IS_PORTRAIT ? 0.66 : 0.72),
      y: fy,
      scale: scHero,
      facing: -1,
      costume: "bully_42",
      roleLabel: "42",
      action: "smirk_provoke",
      t: 1.2,
      emotion: "fierce",
      handProp: "steel_tray",
      wristband: "red",
      lookDx: -260,
      emote: "exclaim",
    });

    // Top-left Series Pill
    const seriesTag = (DATA.seriesTag || DATA.eraBadge || "HẦM TRÚ ẨN SỐ 7").toUpperCase();
    ctx.font = `900 ${Math.round((IS_PORTRAIT ? 25 : 22) * S)}px "Segoe UI", sans-serif`;
    const sw = ctx.measureText(seriesTag).width + 42 * S;
    const sh = (IS_PORTRAIT ? 46 : 42) * S;
    roundRect(48 * S, 48 * S, sw, sh, 12 * S);
    ctx.fillStyle = "#ea580c";
    ctx.strokeStyle = "#facc15";
    ctx.lineWidth = 2.6 * S;
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = "#ffffff";
    ctx.textAlign = "left";
    ctx.textBaseline = "middle";
    ctx.fillText(seriesTag, 69 * S, 48 * S + sh / 2 + 1 * S);

    // Top-Right Episode Pill ("TẬP 1/7" — never covered by TikTok bottom-left view count!)
    const epTag = (DATA.episodeLabel || "TẬP 1/7").toUpperCase();
    ctx.font = `900 ${Math.round((IS_PORTRAIT ? 26 : 24) * S)}px "Segoe UI", sans-serif`;
    const ew = ctx.measureText(epTag).width + 42 * S;
    roundRect(W - 48 * S - ew, 48 * S, ew, sh, 12 * S);
    ctx.fillStyle = "#dc2626";
    ctx.strokeStyle = "#ffffff";
    ctx.lineWidth = 2.6 * S;
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = "#ffffff";
    ctx.textAlign = "center";
    ctx.fillText(epTag, W - 48 * S - ew / 2, 48 * S + sh / 2 + 1 * S);

    // Giant Auto-Fitted Cover Power Headline (preserve exact scientific 'dB' casing!)
    const maxW = W * 0.88;
    const head = (DATA.thumbnailHeadline || "QUÁ 60 dB LÀ LOẠI!").toUpperCase().replace(/\bDB\b/g, "dB");
    let fHead = Math.round((IS_PORTRAIT ? 106 : 86) * S);
    ctx.font = `900 ${fHead}px "Segoe UI", system-ui, sans-serif`;
    const hw = ctx.measureText(head).width;
    if (hw > maxW) {
      fHead = Math.max(36, Math.floor(fHead * (maxW / hw)));
      ctx.font = `900 ${fHead}px "Segoe UI", system-ui, sans-serif`;
    }
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.lineJoin = "round";
    ctx.lineWidth = Math.max(9, fHead * 0.16);
    ctx.strokeStyle = "#04070f";
    ctx.strokeText(head, W * 0.5, H * (IS_PORTRAIT ? 0.155 : 0.184));
    ctx.fillStyle = "#facc15";
    ctx.fillText(head, W * 0.5, H * (IS_PORTRAIT ? 0.155 : 0.184));

    // Cover Subline Pill
    if (DATA.thumbnailSubline) {
      const sub = DATA.thumbnailSubline.toUpperCase();
      let fSub = Math.round((IS_PORTRAIT ? 36 : 29) * S);
      ctx.font = `800 ${fSub}px "Segoe UI", sans-serif`;
      const mw = ctx.measureText(sub).width;
      if (mw > maxW - 44 * S) {
        fSub = Math.max(18, Math.floor(fSub * ((maxW - 44 * S) / mw)));
        ctx.font = `800 ${fSub}px "Segoe UI", sans-serif`;
      }
      const pw = Math.min(maxW, ctx.measureText(sub).width + 44 * S);
      const ph = fSub + 22 * S;
      const sy = H * (IS_PORTRAIT ? 0.224 : 0.288);
      roundRect(W * 0.5 - pw / 2, sy - ph / 2, pw, ph, ph / 2);
      ctx.fillStyle = "rgba(9,13,24,0.92)";
      ctx.strokeStyle = "rgba(250,204,21,0.85)";
      ctx.lineWidth = 2.6 * S;
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = "#ffffff";
      ctx.fillText(sub, W * 0.5, sy + 1 * S);
    }
  }

  // --- Main Deterministic 60 FPS Entrypoint ---
  const sceneById = {};
  for (const sc of DATA.scenes) sceneById[sc.scene_id] = sc;

  window.renderAt = function renderAt(tGlobal) {
    if (tGlobal < DATA.introSec) {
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
    const sc = sceneById[active.scene_id];
    const tLocal = Math.max(0, tGlobal - active.start);
    const dur = active.duration;
    const silenceLead = active.silence_lead || 0;
    const speech = resolveSpeech(active.word_timings, tLocal);

    renderDataScene(sc, tLocal, dur, speech, silenceLead);
    drawHUD(sc, tLocal, tGlobal, speech, silenceLead);

    // Crisp 0.22s cinematic cross-fade on scene cut
    if (tLocal < 0.22) {
      ctx.fillStyle = `rgba(9,13,24,${(1 - tLocal / 0.22) * 0.62})`;
      ctx.fillRect(0, 0, W, H);
    }
    return true;
  };
})();
