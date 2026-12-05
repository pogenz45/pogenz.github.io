(() => {
  "use strict";

  const DATA = window.__MOTION_DATA__;
  const canvas = document.getElementById("stage");
  const ctx = canvas.getContext("2d", { alpha: false });
  const W = DATA.width;
  const H = DATA.height;
  const IS_PORTRAIT = H > W;
  const S = IS_PORTRAIT ? W / 1080 : H / 720;

  // --- Smooth Math & Easing (pure floating-point, on 1s, zero stutter) ---
  const clamp = (v, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const easeOutCubic = (t) => 1 - Math.pow(1 - clamp(t), 3);
  const easeInOutSine = (t) => -(Math.cos(Math.PI * clamp(t)) - 1) / 2;
  const easeOutQuart = (t) => 1 - Math.pow(1 - clamp(t), 4);
  const springStep = (t, k = 175, d = 17) => {
    if (t <= 0) return 0;
    if (t >= 1.6) return 1;
    const w0 = Math.sqrt(k);
    const z = clamp(d / (2 * w0), 0.3, 0.95);
    const wd = w0 * Math.sqrt(1 - z * z);
    return clamp(1 - Math.exp(-z * w0 * t) * (Math.cos(wd * t) + ((z * w0) / wd) * Math.sin(wd * t)), 0, 1.12);
  };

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
    return (s || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^a-z0-9]/g, "");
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

  // --- Clean Rounded Rect Helper ---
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

  // --- Organic Bezier Limb ---
  function drawLimb(x0, y0, jx, jy, x2, y2, width, color) {
    ctx.save();
    ctx.strokeStyle = color;
    ctx.lineWidth = width;
    ctx.lineCap = "round";
    ctx.lineJoin = "round";
    ctx.beginPath();
    ctx.moveTo(x0, y0);
    // Smooth quadratic curve bending gracefully through IK joint
    const cx = jx * 1.15 - (x0 + x2) * 0.075;
    const cy = jy * 1.15 - (y0 + y2) * 0.075;
    ctx.quadraticCurveTo(cx, cy, x2, y2);
    ctx.stroke();
    ctx.restore();
  }

  function drawTaperedSleeve(x0, y0, x1, y1, w0, w1, fill, stroke) {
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

  const PALETTES = {
    general_vn: {
      tunic: "#b82026",
      tunicDark: "#7f1419",
      trim: "#f4c542",
      cape: "#92171d",
      pants: "#282e3c",
      head: "#fdf8ee",
      ink: "#161218",
      rim: "rgba(255,212,110,0.45)",
      hat: "general_vn",
    },
    soldier_vn: {
      tunic: "#9c3228",
      tunicDark: "#6a1f18",
      trim: "#dfb262",
      cape: null,
      pants: "#322e2b",
      head: "#fbf4e6",
      ink: "#1a1514",
      rim: "rgba(255,205,120,0.3)",
      hat: "conical",
    },
    enemy_general: {
      tunic: "#2c385a",
      tunicDark: "#1a223a",
      trim: "#cfd8e8",
      cape: "#1c2440",
      pants: "#171c2b",
      head: "#edf0f7",
      ink: "#10131e",
      rim: "rgba(140,190,255,0.4)",
      hat: "enemy_helm",
    },
    enemy_soldier: {
      tunic: "#3a4668",
      tunicDark: "#242c44",
      trim: "#9eb0cc",
      cape: null,
      pants: "#1e2333",
      head: "#e6eaf2",
      ink: "#121520",
      rim: "rgba(140,190,255,0.25)",
      hat: "iron_cap",
    },
  };

  // --- Studio-Grade 2-Bone IK Stickman Actor ---
  function drawStickActor(opts) {
    const {
      x, y, scale = 1, facing = 1, costume = "general_vn",
      action = "idle", t = 0, speech = { energy: 0, viseme: "closed" },
      speaking = false, handProp = "none", emotion = "focused",
      phase = 0, lookDx = null, lookDy = null,
    } = opts;

    const pal = PALETTES[costume] || PALETTES.general_vn;
    const tp = t + phase;
    const f = facing;
    const sc = scale;

    const uLeg = 48 * sc, lLeg = 48 * sc;
    const uArm = 40 * sc, lArm = 40 * sc;
    const torsoH = 78 * sc;
    const headR = 30 * sc;
    const limbW = 10.5 * sc;

    let hipH = 88 * sc;
    let lean = 5 * f * sc;
    let lfT = { x: x - 20 * f * sc, y };
    let rfT = { x: x + 22 * f * sc, y };
    let lhT = { x: x - 26 * f * sc, y: y - hipH - 18 * sc };
    let rhT = { x: x + 42 * f * sc, y: y - hipH - 28 * sc };

    const spE = speaking ? speech.energy : 0;

    if (action === "walk" || action === "charge") {
      const spd = action === "walk" ? 5.6 : 8.2;
      const cyc = tp * spd;
      const stride = (action === "walk" ? 34 : 44) * sc;
      const lift = (action === "walk" ? 18 : 26) * sc;
      const s1 = Math.sin(cyc), c1 = Math.cos(cyc);
      hipH = 86 * sc + Math.abs(s1) * 6 * sc;
      lean = (action === "walk" ? 10 : 20) * f * sc;
      lfT = { x: x + f * stride * s1, y: y - Math.max(0, c1) * lift };
      rfT = { x: x - f * stride * s1, y: y - Math.max(0, -c1) * lift };
      if (action === "charge") {
        lhT = { x: x + f * 28 * sc, y: y - hipH - 44 * sc + s1 * 5 * sc };
        rhT = { x: x + f * 64 * sc, y: y - hipH - 54 * sc - s1 * 5 * sc };
      } else {
        lhT = { x: x - f * 24 * s1 * sc, y: y - hipH - 16 * sc };
        rhT = { x: x + f * 28 * s1 * sc, y: y - hipH - 20 * sc };
      }
    } else if (action === "sword_command") {
      const breath = Math.sin(tp * 2.2) * 3.5 * sc;
      const thrust = easeOutCubic(clamp(t / 1.1));
      hipH = 88 * sc + breath * 0.4;
      lean = (10 + 6 * thrust) * f * sc;
      lfT = { x: x - 30 * f * sc, y };
      rfT = { x: x + 32 * f * sc, y };
      lhT = { x: x - 24 * f * sc, y: y - hipH - 12 * sc };
      rhT = {
        x: x + f * (54 + 22 * thrust) * sc,
        y: y - hipH - (54 + 34 * thrust + Math.sin(tp * 3.1) * 5) * sc,
      };
    } else if (action === "row") {
      const cyc = tp * 3.6;
      const s1 = Math.sin(cyc), c1 = Math.cos(cyc);
      hipH = 74 * sc;
      lean = (8 + s1 * 14) * f * sc;
      lfT = { x: x - 18 * f * sc, y };
      rfT = { x: x + 24 * f * sc, y };
      rhT = { x: x + f * (42 + s1 * 20) * sc, y: y - hipH - (20 + c1 * 12) * sc };
      lhT = { x: rhT.x - f * 14 * sc, y: rhT.y + 4 * sc };
    } else if (action === "point_map") {
      const reach = easeOutCubic(clamp(t / 1.0));
      const nod = Math.sin(tp * 2.6) * 4 * sc + spE * 6 * sc;
      hipH = 87 * sc;
      lean = (12 + 8 * reach) * f * sc;
      lhT = { x: x - 18 * f * sc, y: y - hipH - 14 * sc };
      rhT = { x: x + f * (42 + 44 * reach) * sc, y: y - hipH - (22 + 12 * reach + nod) * sc };
    } else if (action === "hammer") {
      // Smooth realistic weighted hammer swing onto actual stake top!
      const p = (tp * 0.95) % 1.0;
      let hx, hy;
      if (p < 0.52) {
        const u = easeInOutSine(p / 0.52);
        lean = (8 - 20 * u) * f * sc;
        hipH = (86 + 5 * u) * sc;
        hx = x + f * (34 - 46 * u) * sc;
        hy = y - hipH - (24 + 82 * u) * sc;
      } else if (p < 0.68) {
        const u = Math.pow((p - 0.52) / 0.16, 2.2);
        lean = (-12 + 34 * u) * f * sc;
        hipH = (91 - 12 * u) * sc;
        hx = x + f * (-12 + 78 * u) * sc;
        hy = y - hipH - (106 - 92 * u) * sc;
      } else {
        const u = easeOutCubic((p - 0.68) / 0.32);
        lean = (22 - 14 * u) * f * sc;
        hipH = (79 + 7 * u) * sc;
        hx = x + f * (66 - 32 * u) * sc;
        hy = y - hipH - (14 + 10 * u) * sc;
      }
      lfT = { x: x - 30 * f * sc, y };
      rfT = { x: x + 32 * f * sc, y };
      rhT = { x: hx, y: hy };
      lhT = { x: hx - f * 12 * sc, y: hy + 6 * sc };
    } else if (action === "stagger_shock") {
      // Dramatic SINGLE smooth recoil + stagger back (zero broken pogo loop!)
      const u = easeOutQuart(clamp(t / 0.9));
      const tremble = Math.sin(tp * 14) * 2.5 * sc * Math.max(0, 1 - t * 0.25);
      hipH = (88 - 8 * Math.sin(u * Math.PI)) * sc;
      lean = (-18 * u) * f * sc + tremble;
      lfT = { x: x - (24 + 14 * u) * f * sc, y };
      rfT = { x: x + (22 - 8 * u) * f * sc, y };
      lhT = { x: x - f * (28 + 18 * u) * sc, y: y - hipH - (34 + 54 * u) * sc + tremble };
      rhT = { x: x + f * (32 + 16 * u) * sc, y: y - hipH - (36 + 58 * u) * sc - tremble };
    } else if (action === "raise_flag") {
      const lift = springStep(t, 130, 16);
      hipH = 88 * sc + Math.sin(tp * 2.2) * 2.5 * sc;
      lean = 6 * f * sc;
      lfT = { x: x - 28 * f * sc, y };
      rfT = { x: x + 30 * f * sc, y };
      const sx = x + f * 42 * sc;
      lhT = { x: sx - f * 5 * sc, y: y - hipH - (30 + 18 * lift) * sc };
      rhT = { x: sx, y: y - hipH - (54 + 28 * lift) * sc };
    } else if (action === "cheer") {
      const lift = easeOutCubic(clamp(t / 0.7));
      const wave = Math.sin(tp * 4.5) * 8 * sc;
      hipH = 88 * sc + Math.abs(Math.sin(tp * 2.4)) * 7 * sc;
      lean = 4 * f * sc;
      lhT = { x: x - f * 42 * sc, y: y - hipH - (46 + 48 * lift) * sc + wave };
      rhT = { x: x + f * 44 * sc, y: y - hipH - (48 + 52 * lift) * sc - wave };
    } else {
      // Smooth storytelling talk_gesturing
      const breath = Math.sin(tp * 2.4) * 3 * sc;
      const gY = Math.sin(tp * 3.1) * 10 * sc + spE * 16 * sc;
      const gX = Math.cos(tp * 2.2) * 8 * sc + spE * 12 * sc;
      hipH = 88 * sc + breath * 0.4;
      lean = (5 + spE * 5) * f * sc;
      lhT = { x: x - f * (24 - gX * 0.25) * sc, y: y - hipH - (22 + gY * 0.35) * sc };
      rhT = { x: x + f * (48 + gX) * sc, y: y - hipH - (34 + gY) * sc };
    }

    const hip = { x, y: y - hipH };
    const sh = { x: x + lean, y: hip.y - torsoH };
    const head = { x: sh.x + lean * 0.1, y: sh.y - headR - 7 * sc };

    const lk = solveIK(hip.x - 7 * f * sc, hip.y, lfT.x, lfT.y, uLeg, lLeg, -f);
    const rk = solveIK(hip.x + 7 * f * sc, hip.y, rfT.x, rfT.y, uLeg, lLeg, -f);
    const le = solveIK(sh.x - 14 * f * sc, sh.y + 6 * sc, lhT.x, lhT.y, uArm, lArm, f);
    const re = solveIK(sh.x + 14 * f * sc, sh.y + 6 * sc, rhT.x, rhT.y, uArm, lArm, f);

    ctx.save();

    // Soft contact ground shadow
    ctx.fillStyle = "rgba(0,0,0,0.28)";
    ctx.beginPath();
    ctx.ellipse(x, y + 2 * sc, 42 * sc, 8 * sc, 0, 0, Math.PI * 2);
    ctx.fill();

    // Flowing multi-wave silk cloak behind torso
    if (pal.cape) {
      const w1 = Math.sin(tp * 4.4) * 12 * sc;
      const w2 = Math.sin(tp * 4.4 - 1.3) * 18 * sc;
      const gCape = ctx.createLinearGradient(sh.x, sh.y, sh.x - f * 90 * sc, hip.y + 65 * sc);
      gCape.addColorStop(0, pal.tunic);
      gCape.addColorStop(1, pal.cape);
      ctx.fillStyle = gCape;
      ctx.beginPath();
      ctx.moveTo(sh.x - f * 10 * sc, sh.y + 2 * sc);
      ctx.quadraticCurveTo(sh.x - f * 48 * sc, sh.y + 38 * sc + w1, hip.x - f * 84 * sc, hip.y + 52 * sc + w2);
      ctx.quadraticCurveTo(hip.x - f * 46 * sc, hip.y + 58 * sc + w1 * 0.6, hip.x - f * 14 * sc, hip.y + 38 * sc);
      ctx.closePath();
      ctx.fill();
    }

    // Back leg + Back arm
    drawLimb(hip.x - 7 * f * sc, hip.y, lk.jx, lk.jy, lk.ex, lk.ey, limbW, pal.ink);
    drawTaperedSleeve(hip.x - 7 * f * sc, hip.y, lk.jx, lk.jy, 10 * sc, 7.5 * sc, pal.pants, pal.ink);
    drawLimb(sh.x - 14 * f * sc, sh.y + 6 * sc, le.jx, le.jy, le.ex, le.ey, limbW, pal.ink);
    drawTaperedSleeve(sh.x - 14 * f * sc, sh.y + 6 * sc, le.jx, le.jy, 10.5 * sc, 8 * sc, pal.tunicDark, pal.ink);

    // Front leg
    drawLimb(hip.x + 7 * f * sc, hip.y, rk.jx, rk.jy, rk.ex, rk.ey, limbW, pal.ink);
    drawTaperedSleeve(hip.x + 7 * f * sc, hip.y, rk.jx, rk.jy, 10 * sc, 7.5 * sc, pal.pants, pal.ink);

    // Armored Torso with gradient lighting & golden sash
    const gT = ctx.createLinearGradient(sh.x - 28 * sc, sh.y, sh.x + 28 * sc, hip.y);
    gT.addColorStop(0, pal.tunic);
    gT.addColorStop(1, pal.tunicDark);
    ctx.beginPath();
    ctx.moveTo(sh.x - 24 * sc, sh.y - 3 * sc);
    ctx.lineTo(sh.x + 24 * sc, sh.y - 3 * sc);
    ctx.lineTo(hip.x + 30 * sc, hip.y + 16 * sc);
    ctx.lineTo(hip.x - 30 * sc, hip.y + 16 * sc);
    ctx.closePath();
    ctx.fillStyle = gT;
    ctx.shadowColor = pal.rim;
    ctx.shadowBlur = 12 * sc;
    ctx.fill();
    ctx.shadowBlur = 0;
    ctx.strokeStyle = pal.ink;
    ctx.lineWidth = 2.6 * sc;
    ctx.stroke();

    // Belt sash
    ctx.strokeStyle = pal.trim;
    ctx.lineWidth = 6 * sc;
    ctx.beginPath();
    ctx.moveTo(hip.x - 27 * sc, hip.y - 3 * sc);
    ctx.lineTo(hip.x + 27 * sc, hip.y - 3 * sc);
    ctx.stroke();

    // Front arm + Hand Prop
    drawLimb(sh.x + 14 * f * sc, sh.y + 6 * sc, re.jx, re.jy, re.ex, re.ey, limbW, pal.ink);
    drawTaperedSleeve(sh.x + 14 * f * sc, sh.y + 6 * sc, re.jx, re.jy, 10.5 * sc, 8 * sc, pal.tunic, pal.ink);
    drawActorProp(handProp, re.ex, re.ey, re.jx, re.jy, f, sc, tp);

    // Head with subtle rim glow
    ctx.save();
    ctx.shadowColor = pal.rim;
    ctx.shadowBlur = 10 * sc;
    ctx.fillStyle = pal.head;
    ctx.strokeStyle = pal.ink;
    ctx.lineWidth = 3.2 * sc;
    ctx.beginPath();
    ctx.arc(head.x, head.y, headR, 0, Math.PI * 2);
    ctx.fill();
    ctx.shadowBlur = 0;
    ctx.stroke();
    ctx.restore();

    // Expressive Eye-Tracking & Blink
    const blink = (tp % 3.8) > 3.68;
    let gx = f * 3.5 * sc, gy = 0;
    if (lookDx !== null) {
      const ld = Math.max(1, Math.hypot(lookDx, lookDy || 0));
      gx = (lookDx / ld) * 4.5 * sc;
      gy = ((lookDy || 0) / ld) * 2.5 * sc;
    }
    const exL = head.x + f * 3 * sc - 9.5 * sc;
    const exR = head.x + f * 3 * sc + 9.5 * sc;
    const ey = head.y - 3 * sc;

    if (blink) {
      ctx.strokeStyle = pal.ink;
      ctx.lineWidth = 2.6 * sc;
      ctx.lineCap = "round";
      [exL, exR].forEach((ex) => {
        ctx.beginPath();
        ctx.moveTo(ex - 5 * sc, ey);
        ctx.lineTo(ex + 5 * sc, ey);
        ctx.stroke();
      });
    } else {
      const er = emotion === "shocked" ? 6.8 * sc : 5.2 * sc;
      [exL, exR].forEach((ex) => {
        ctx.fillStyle = "#ffffff";
        ctx.strokeStyle = pal.ink;
        ctx.lineWidth = 1.8 * sc;
        ctx.beginPath();
        ctx.arc(ex, ey, er, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        ctx.fillStyle = pal.ink;
        ctx.beginPath();
        ctx.arc(ex + gx * 0.55, ey + gy * 0.55, er * 0.5, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = "rgba(255,255,255,0.9)";
        ctx.beginPath();
        ctx.arc(ex + gx * 0.55 - 1.2 * sc, ey + gy * 0.55 - 1.2 * sc, er * 0.2, 0, Math.PI * 2);
        ctx.fill();
      });
      // Eyebrows
      ctx.strokeStyle = pal.ink;
      ctx.lineWidth = 2.6 * sc;
      ctx.lineCap = "round";
      if (emotion === "fierce" || emotion === "focused") {
        ctx.beginPath();
        ctx.moveTo(exL - 6 * sc, ey - 10 * sc); ctx.lineTo(exL + 5 * sc, ey - 7 * sc);
        ctx.moveTo(exR - 5 * sc, ey - 7 * sc); ctx.lineTo(exR + 6 * sc, ey - 10 * sc);
        ctx.stroke();
      } else if (emotion === "shocked" || emotion === "worried") {
        ctx.beginPath();
        ctx.moveTo(exL - 6 * sc, ey - 7 * sc); ctx.lineTo(exL + 5 * sc, ey - 12 * sc);
        ctx.moveTo(exR - 5 * sc, ey - 12 * sc); ctx.lineTo(exR + 6 * sc, ey - 7 * sc);
        ctx.stroke();
      }
    }

    // Smooth Lip-Sync Mouth
    const mx = head.x + f * 3 * sc;
    const my = head.y + 11.5 * sc;
    const vis = speaking ? speech.viseme : "closed";
    ctx.strokeStyle = pal.ink;
    ctx.lineWidth = 2.4 * sc;
    ctx.fillStyle = "#8e2228";
    if (emotion === "shocked" || vis === "round") {
      ctx.beginPath();
      ctx.ellipse(mx, my + 1 * sc, 5.2 * sc, 6.8 * sc, 0, 0, Math.PI * 2);
      ctx.fill(); ctx.stroke();
    } else if (vis === "wide") {
      ctx.beginPath();
      ctx.arc(mx, my - 1 * sc, 8 * sc, 0, Math.PI);
      ctx.closePath();
      ctx.fill(); ctx.stroke();
    } else if (vis === "small") {
      ctx.beginPath();
      ctx.ellipse(mx, my + 1 * sc, 4.8 * sc, 3.2 * sc, 0, 0, Math.PI * 2);
      ctx.fill(); ctx.stroke();
    } else if (emotion === "smug" || emotion === "proud") {
      ctx.beginPath();
      ctx.arc(mx, my - 2 * sc, 7.5 * sc, 0.15 * Math.PI, 0.85 * Math.PI);
      ctx.stroke();
    } else {
      ctx.beginPath();
      ctx.moveTo(mx - 6 * sc, my + 1 * sc);
      ctx.lineTo(mx + 6 * sc, my + 1 * sc);
      ctx.stroke();
    }

    // Historical Helmet
    drawHelmet(pal.hat, head.x, head.y, headR, f, pal, sc, tp);
    ctx.restore();
  }

  function drawHelmet(type, hx, hy, r, f, pal, sc, t) {
    ctx.save();
    ctx.strokeStyle = pal.ink;
    ctx.lineWidth = 2.4 * sc;
    if (type === "general_vn") {
      // Golden dome crest + flowing crimson silk plume
      const g = ctx.createLinearGradient(hx - r, hy - r * 1.4, hx + r, hy);
      g.addColorStop(0, "#ffe47a");
      g.addColorStop(1, "#c88a1e");
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.moveTo(hx - r * 1.15, hy - r * 0.25);
      ctx.quadraticCurveTo(hx - r * 0.9, hy - r * 1.3, hx, hy - r * 1.52);
      ctx.quadraticCurveTo(hx + r * 0.9, hy - r * 1.3, hx + r * 1.15, hy - r * 0.25);
      ctx.closePath();
      ctx.fill(); ctx.stroke();
      const w = Math.sin(t * 6.5) * 9 * sc;
      ctx.fillStyle = pal.tunic;
      ctx.beginPath();
      ctx.moveTo(hx, hy - r * 1.5);
      ctx.quadraticCurveTo(hx - f * 24 * sc, hy - r * 1.85 + w, hx - f * 48 * sc, hy - r * 1.2 + w * 1.2);
      ctx.quadraticCurveTo(hx - f * 22 * sc, hy - r * 1.25, hx, hy - r * 1.35);
      ctx.closePath();
      ctx.fill();
    } else if (type === "conical") {
      ctx.fillStyle = pal.trim;
      ctx.beginPath();
      ctx.moveTo(hx - r * 1.28, hy - r * 0.28);
      ctx.lineTo(hx, hy - r * 1.42);
      ctx.lineTo(hx + r * 1.28, hy - r * 0.28);
      ctx.closePath();
      ctx.fill(); ctx.stroke();
    } else if (type === "enemy_helm") {
      ctx.fillStyle = pal.tunic;
      ctx.beginPath();
      ctx.arc(hx, hy - r * 0.22, r * 1.08, Math.PI, 0);
      ctx.closePath();
      ctx.fill(); ctx.stroke();
      ctx.fillStyle = pal.trim;
      [-1, 1].forEach((s) => {
        ctx.beginPath();
        ctx.moveTo(hx + s * r * 0.85, hy - r * 0.65);
        ctx.lineTo(hx + s * r * 1.48, hy - r * 1.35);
        ctx.lineTo(hx + s * r * 0.65, hy - r * 0.98);
        ctx.closePath();
        ctx.fill(); ctx.stroke();
      });
    } else if (type === "iron_cap") {
      ctx.fillStyle = pal.tunic;
      ctx.beginPath();
      ctx.arc(hx, hy - r * 0.2, r * 1.06, Math.PI, 0);
      ctx.closePath();
      ctx.fill(); ctx.stroke();
    }
    ctx.restore();
  }

  function drawActorProp(prop, hx, hy, ex, ey, f, sc, t) {
    if (!prop || prop === "none") return;
    ctx.save();
    if (prop === "sword") {
      const tipX = hx + f * 78 * sc;
      const tipY = hy - 72 * sc;
      ctx.shadowColor = "rgba(210,235,255,0.65)";
      ctx.shadowBlur = 10 * sc;
      ctx.strokeStyle = "#eef4fc";
      ctx.lineWidth = 6.5 * sc;
      ctx.lineCap = "round";
      ctx.beginPath(); ctx.moveTo(hx, hy); ctx.lineTo(tipX, tipY); ctx.stroke();
      ctx.shadowBlur = 0;
      ctx.strokeStyle = "#f4c542";
      ctx.lineWidth = 5 * sc;
      ctx.beginPath(); ctx.moveTo(hx - 11 * sc, hy - 9 * sc); ctx.lineTo(hx + 11 * sc, hy + 9 * sc); ctx.stroke();
    } else if (prop === "spear") {
      const bx = hx - f * 44 * sc, by = hy + 24 * sc;
      const tx = hx + f * 124 * sc, ty = hy - 54 * sc;
      ctx.strokeStyle = "#7a4e28";
      ctx.lineWidth = 5.5 * sc;
      ctx.beginPath(); ctx.moveTo(bx, by); ctx.lineTo(tx, ty); ctx.stroke();
      ctx.fillStyle = "#e6eef8";
      ctx.beginPath();
      ctx.moveTo(tx + f * 24 * sc, ty - 11 * sc);
      ctx.lineTo(tx - f * 4 * sc, ty - 8 * sc);
      ctx.lineTo(tx, ty + 7 * sc);
      ctx.closePath();
      ctx.fill();
      const w = Math.sin(t * 7.5) * 7 * sc;
      ctx.strokeStyle = "#d92626";
      ctx.lineWidth = 4 * sc;
      ctx.beginPath();
      ctx.moveTo(tx - f * 8 * sc, ty + 4 * sc);
      ctx.quadraticCurveTo(tx - f * 18 * sc, ty + 14 * sc + w, tx - f * 28 * sc, ty + 20 * sc + w);
      ctx.stroke();
    } else if (prop === "war_flag") {
      const botY = hy + 96 * sc;
      const topY = hy - 165 * sc;
      ctx.strokeStyle = "#8a5c2e";
      ctx.lineWidth = 7 * sc;
      ctx.beginPath(); ctx.moveTo(hx, botY); ctx.lineTo(hx, topY); ctx.stroke();
      // Smooth continuous traveling sine wave silk flag!
      const gF = ctx.createLinearGradient(hx, topY, hx - f * 145 * sc, topY + 85 * sc);
      gF.addColorStop(0, "#d42027");
      gF.addColorStop(1, "#9a141a");
      ctx.fillStyle = gF;
      ctx.strokeStyle = "#f5c842";
      ctx.lineWidth = 3 * sc;
      ctx.beginPath();
      ctx.moveTo(hx, topY + 6 * sc);
      for (let i = 1; i <= 10; i++) {
        const u = i / 10;
        const fx = hx - f * 145 * sc * u;
        const fy = topY + 6 * sc + Math.sin(t * 5.2 - u * 4.2) * 14 * sc * u;
        ctx.lineTo(fx, fy);
      }
      for (let i = 10; i >= 0; i--) {
        const u = i / 10;
        const fx = hx - f * 145 * sc * u;
        const fy = topY + 90 * sc + Math.sin(t * 5.2 - u * 4.2) * 14 * sc * u;
        ctx.lineTo(fx, fy);
      }
      ctx.closePath();
      ctx.fill(); ctx.stroke();
      // Golden sun emblem
      const exE = hx - f * 56 * sc;
      const eyE = topY + 48 * sc + Math.sin(t * 5.2 - 1.6) * 5 * sc;
      ctx.fillStyle = "#ffd954";
      ctx.beginPath(); ctx.arc(exE, eyE, 14 * sc, 0, Math.PI * 2); ctx.fill();
    } else if (prop === "pointer") {
      const tx = hx + f * 86 * sc, ty = hy + 30 * sc;
      ctx.strokeStyle = "#986332";
      ctx.lineWidth = 4.2 * sc;
      ctx.beginPath(); ctx.moveTo(hx, hy); ctx.lineTo(tx, ty); ctx.stroke();
      ctx.fillStyle = "#ef4444";
      ctx.beginPath(); ctx.arc(tx, ty, 5 * sc, 0, Math.PI * 2); ctx.fill();
    } else if (prop === "hammer") {
      const tx = hx + f * 42 * sc, ty = hy - 28 * sc;
      ctx.strokeStyle = "#7a4e26";
      ctx.lineWidth = 6 * sc;
      ctx.beginPath(); ctx.moveTo(hx, hy); ctx.lineTo(tx, ty); ctx.stroke();
      ctx.fillStyle = "#5a3a1e";
      ctx.strokeStyle = "#1c120a";
      ctx.lineWidth = 2.5 * sc;
      roundRect(tx - 22 * sc, ty - 16 * sc, 44 * sc, 32 * sc, 5 * sc);
      ctx.fill(); ctx.stroke();
    } else if (prop === "torch") {
      const tx = hx + f * 16 * sc, ty = hy - 62 * sc;
      ctx.strokeStyle = "#6e421e";
      ctx.lineWidth = 6 * sc;
      ctx.beginPath(); ctx.moveTo(hx, hy); ctx.lineTo(tx, ty); ctx.stroke();
      const flk = Math.sin(t * 14) * 5 * sc;
      ctx.save();
      ctx.globalCompositeOperation = "lighter";
      const glow = ctx.createRadialGradient(tx, ty - 14 * sc, 4 * sc, tx, ty - 14 * sc, 130 * sc);
      glow.addColorStop(0, "rgba(255,190,64,0.65)");
      glow.addColorStop(0.45, "rgba(255,112,24,0.22)");
      glow.addColorStop(1, "rgba(255,80,0,0)");
      ctx.fillStyle = glow;
      ctx.beginPath(); ctx.arc(tx, ty - 14 * sc, 130 * sc, 0, Math.PI * 2); ctx.fill();
      ctx.restore();
      ctx.fillStyle = "#ffae24";
      ctx.beginPath();
      ctx.moveTo(tx - 12 * sc, ty);
      ctx.quadraticCurveTo(tx + flk, ty - 38 * sc, tx + 12 * sc, ty);
      ctx.closePath();
      ctx.fill();
      ctx.fillStyle = "#fff19c";
      ctx.beginPath();
      ctx.moveTo(tx - 6 * sc, ty);
      ctx.quadraticCurveTo(tx + flk * 0.5, ty - 22 * sc, tx + 6 * sc, ty);
      ctx.closePath();
      ctx.fill();
    } else if (prop === "scroll") {
      ctx.fillStyle = "#f7e8c6";
      ctx.strokeStyle = "#7a5228";
      ctx.lineWidth = 2.2 * sc;
      roundRect(hx - 18 * sc, hy - 12 * sc, 36 * sc, 24 * sc, 4 * sc);
      ctx.fill(); ctx.stroke();
    }
    ctx.restore();
  }

  // --- Atmospheric Karst Mountains + Animated Shimmering River ---
  function drawKarstBackdrops(horizonY, panFar, panMid, theme) {
    const farColor = theme === "dusk" ? "#3b1720" : theme === "night" ? "#0f192d" : theme === "dawn" ? "#4e3447" : "#213c58";
    const midColor = theme === "dusk" ? "#260f16" : theme === "night" ? "#0b1322" : theme === "dawn" ? "#342231" : "#162b40";

    // Far Ha Long / Bach Dang karst peaks (smooth cubic curves!)
    ctx.fillStyle = farColor;
    ctx.beginPath();
    ctx.moveTo(-200, horizonY + 10);
    const ptsFar = [[-120, 120], [90, 210], [280, 110], [490, 245], [710, 130], [930, 220], [1160, 125], [1380, 195]];
    for (let i = 0; i < ptsFar.length; i++) {
      const px = ptsFar[i][0] * S + panFar;
      const py = horizonY - ptsFar[i][1] * S;
      if (i === 0) ctx.lineTo(px, py);
      else {
        const prevX = ptsFar[i - 1][0] * S + panFar;
        const prevY = horizonY - ptsFar[i - 1][1] * S;
        const midX = (prevX + px) / 2;
        ctx.quadraticCurveTo(prevX, prevY, midX, (prevY + py) / 2);
      }
    }
    ctx.lineTo(W + 250, horizonY + 10);
    ctx.closePath();
    ctx.fill();

    // Soft atmospheric mist layer between mountains
    const mist = ctx.createLinearGradient(0, horizonY - 140 * S, 0, horizonY + 20 * S);
    mist.addColorStop(0, "rgba(255,255,255,0)");
    mist.addColorStop(1, theme === "dusk" ? "rgba(255,130,60,0.18)" : theme === "night" ? "rgba(120,165,220,0.12)" : "rgba(180,220,245,0.18)");
    ctx.fillStyle = mist;
    ctx.fillRect(0, horizonY - 140 * S, W, 160 * S);

    // Mid hills
    ctx.fillStyle = midColor;
    ctx.beginPath();
    ctx.moveTo(-200, horizonY + 10);
    const ptsMid = [[-140, 72], [110, 118], [340, 62], [580, 114], [840, 68], [1120, 108], [1380, 75]];
    for (let i = 0; i < ptsMid.length; i++) {
      const px = ptsMid[i][0] * S + panMid;
      const py = horizonY - ptsMid[i][1] * S;
      if (i === 0) ctx.lineTo(px, py);
      else {
        const prevX = ptsMid[i - 1][0] * S + panMid;
        const prevY = horizonY - ptsMid[i - 1][1] * S;
        ctx.quadraticCurveTo(prevX, prevY, (prevX + px) / 2, (prevY + py) / 2);
      }
    }
    ctx.lineTo(W + 250, horizonY + 10);
    ctx.closePath();
    ctx.fill();
  }

  function drawRiverWater(waterTop, t, panMid, theme, alpha = 0.94) {
    ctx.save();
    ctx.globalAlpha = alpha;
    const gW = ctx.createLinearGradient(0, waterTop, 0, H);
    if (theme === "dusk") {
      gW.addColorStop(0, "#4c2224");
      gW.addColorStop(0.45, "#2b141a");
      gW.addColorStop(1, "#12090e");
    } else if (theme === "night") {
      gW.addColorStop(0, "#122947");
      gW.addColorStop(0.5, "#0b1a30");
      gW.addColorStop(1, "#060e1a");
    } else {
      gW.addColorStop(0, "#245578");
      gW.addColorStop(0.45, "#153652");
      gW.addColorStop(1, "#0a1c2e");
    }
    ctx.fillStyle = gW;
    ctx.fillRect(0, waterTop, W, H - waterTop);

    // Smooth glistening sine waves
    const waveCol = theme === "dusk" ? "rgba(255,176,88,0.28)" : theme === "night" ? "rgba(175,215,255,0.20)" : "rgba(205,238,255,0.26)";
    ctx.strokeStyle = waveCol;
    ctx.lineCap = "round";
    for (let row = 0; row < 10; row++) {
      const depth = row / 9;
      const wy = waterTop + (12 + Math.pow(depth, 1.35) * (H - waterTop - 40));
      ctx.lineWidth = (1.6 + depth * 2.4) * S;
      const spd = (24 + row * 7) * (row % 2 === 0 ? 1 : -1);
      for (let seg = 0; seg < 6; seg++) {
        const wx = ((seg * 230 + t * spd + panMid * (0.4 + depth * 0.6)) % (W + 240)) - 120;
        const ww = (68 + depth * 64) * S;
        ctx.beginPath();
        ctx.moveTo(wx, wy);
        ctx.quadraticCurveTo(wx + ww * 0.5, wy - (4 + depth * 3) * S * Math.sin(t * 2.2 + seg + row), wx + ww, wy);
        ctx.stroke();
      }
    }
    ctx.restore();
  }

  // --- Detailed Parented Historical War Junk (Actors locked squarely on deck!) ---
  function drawWarJunk(x, y, sc, t, opts = {}) {
    const {
      tilting = 0, burning = false, isFar = false,
      crewFn = null,
    } = opts;
    const rockY = Math.sin(t * 1.9 + x * 0.005) * 6 * sc;
    const roll = Math.sin(t * 1.9 + x * 0.005) * 0.025 + tilting;

    ctx.save();
    ctx.translate(x, y + rockY);
    ctx.rotate(roll);

    // Subtle water shadow beneath hull
    ctx.fillStyle = "rgba(0,0,0,0.34)";
    ctx.beginPath();
    ctx.ellipse(0, 18 * sc, 235 * sc, 20 * sc, 0, 0, Math.PI * 2);
    ctx.fill();

    // Tall Mast + Ribbed Billowing Lug-Sail
    ctx.strokeStyle = "#4b2e16";
    ctx.lineWidth = 10 * sc;
    ctx.beginPath(); ctx.moveTo(-18 * sc, -26 * sc); ctx.lineTo(-18 * sc, -275 * sc); ctx.stroke();

    const billow = Math.sin(t * 2.6) * 12 * sc;
    const gSail = ctx.createLinearGradient(-115 * sc, -255 * sc, 95 * sc, -110 * sc);
    gSail.addColorStop(0, isFar ? "#313d59" : "#445175");
    gSail.addColorStop(1, isFar ? "#1f273c" : "#262f4a");
    ctx.fillStyle = gSail;
    ctx.strokeStyle = "#d4ba88";
    ctx.lineWidth = 2.6 * sc;
    ctx.beginPath();
    ctx.moveTo(-110 * sc, -252 * sc);
    ctx.quadraticCurveTo(-10 * sc, -264 * sc, 82 * sc, -248 * sc);
    ctx.quadraticCurveTo(106 * sc + billow, -184 * sc, 92 * sc + billow * 0.7, -116 * sc);
    ctx.quadraticCurveTo(-14 * sc, -124 * sc, -104 * sc, -116 * sc);
    ctx.quadraticCurveTo(-92 * sc + billow * 0.4, -184 * sc, -110 * sc, -252 * sc);
    ctx.closePath();
    ctx.fill(); ctx.stroke();

    // Sail bamboo battens
    ctx.strokeStyle = "rgba(26,32,48,0.65)";
    ctx.lineWidth = 2.5 * sc;
    for (let b = 1; b <= 4; b++) {
      const by = -252 * sc + b * 27 * sc;
      ctx.beginPath();
      ctx.moveTo(-102 * sc, by);
      ctx.quadraticCurveTo(0, by - 4 * sc, 92 * sc + billow * 0.4, by);
      ctx.stroke();
    }

    // Top fluttering war pennant
    const pf = Math.sin(t * 6.2) * 10 * sc;
    ctx.fillStyle = "#2b385c";
    ctx.beginPath();
    ctx.moveTo(-18 * sc, -275 * sc);
    ctx.quadraticCurveTo(-55 * sc, -280 * sc + pf, -94 * sc, -266 * sc + pf);
    ctx.lineTo(-18 * sc, -254 * sc);
    ctx.closePath();
    ctx.fill();

    // Render parented actors standing squarely ON the deck (deck level = -46 * sc) BEFORE front gunwale rim!
    if (crewFn) crewFn(-42 * sc);

    // Multi-layered Curved Wooden Hull
    const gHull = ctx.createLinearGradient(0, -60 * sc, 0, 22 * sc);
    gHull.addColorStop(0, "#7c4b25");
    gHull.addColorStop(0.5, "#593418");
    gHull.addColorStop(1, "#321c0c");
    ctx.fillStyle = gHull;
    ctx.strokeStyle = "#221208";
    ctx.lineWidth = 3 * sc;
    ctx.beginPath();
    ctx.moveTo(-228 * sc, -58 * sc);
    ctx.quadraticCurveTo(0, -34 * sc, 238 * sc, -66 * sc);
    ctx.lineTo(186 * sc, 18 * sc);
    ctx.quadraticCurveTo(0, 28 * sc, -176 * sc, 18 * sc);
    ctx.closePath();
    ctx.fill(); ctx.stroke();

    // Golden hull trim + round war shields along gunwale
    ctx.strokeStyle = "#dfb35c";
    ctx.lineWidth = 3.5 * sc;
    ctx.beginPath();
    ctx.moveTo(-208 * sc, -32 * sc);
    ctx.quadraticCurveTo(0, -14 * sc, 214 * sc, -38 * sc);
    ctx.stroke();
    for (let sh = -3; sh <= 3; sh++) {
      ctx.fillStyle = "#2b3552";
      ctx.strokeStyle = "#cfd8e8";
      ctx.lineWidth = 2 * sc;
      ctx.beginPath();
      ctx.arc(sh * 48 * sc, -30 * sc, 11 * sc, 0, Math.PI * 2);
      ctx.fill(); ctx.stroke();
    }

    // 6 Synchronized Rowing Oars smoothly dipping into the water!
    if (!burning && !isFar) {
      for (let o = 0; o < 6; o++) {
        const ox = (-118 + o * 44) * sc;
        const oy = -10 * sc;
        const ang = Math.sin(t * 3.4 + o * 0.35) * 0.45;
        const tipX = ox - Math.sin(ang) * 46 * sc;
        const tipY = oy + 46 * sc + Math.cos(t * 3.4 + o * 0.35) * 8 * sc;
        ctx.strokeStyle = "#9e6b3a";
        ctx.lineWidth = 4 * sc;
        ctx.beginPath(); ctx.moveTo(ox, oy); ctx.lineTo(tipX, tipY); ctx.stroke();
        if (tipY > 14 * sc) {
          ctx.strokeStyle = "rgba(220,242,255,0.45)";
          ctx.lineWidth = 2 * sc;
          ctx.beginPath();
          ctx.ellipse(tipX, 22 * sc, 14 * sc, 4 * sc, 0, 0, Math.PI * 2);
          ctx.stroke();
        }
      }
    }

    // Bow foam splash
    if (!burning) {
      ctx.fillStyle = "rgba(232,246,255,0.52)";
      for (let k = 0; k < 3; k++) {
        const r = (9 + k * 5) * sc;
        ctx.beginPath();
        ctx.ellipse(196 * sc + k * 14 * sc, 16 * sc + Math.sin(t * 7 + k) * 3 * sc, r * 1.4, r * 0.55, 0, 0, Math.PI * 2);
        ctx.fill();
      }
    }

    // Volumetric Fire & Smoke Plumes when impaled on stakes!
    if (burning) {
      for (let sm = 0; sm < 6; sm++) {
        const age = ((t * 0.7 + sm * 0.17) % 1.0);
        const sx = (-80 + sm * 34) * sc - age * 35 * sc;
        const sy = -40 * sc - age * 190 * sc;
        const sr = (22 + age * 46) * sc;
        ctx.fillStyle = `rgba(34,26,28,${(1 - age) * 0.45})`;
        ctx.beginPath(); ctx.arc(sx, sy, sr, 0, Math.PI * 2); ctx.fill();
      }
      ctx.save();
      ctx.globalCompositeOperation = "lighter";
      const fg = ctx.createRadialGradient(0, -50 * sc, 10 * sc, 0, -50 * sc, 195 * sc);
      fg.addColorStop(0, "rgba(255,196,64,0.55)");
      fg.addColorStop(0.5, "rgba(255,96,24,0.22)");
      fg.addColorStop(1, "rgba(255,60,0,0)");
      ctx.fillStyle = fg;
      ctx.beginPath(); ctx.arc(0, -50 * sc, 195 * sc, 0, Math.PI * 2); ctx.fill();
      ctx.restore();
      for (let f = 0; f < 5; f++) {
        const fx = (-95 + f * 48) * sc;
        const flk = Math.sin(t * 14 + f * 1.7) * 14 * sc;
        const fh = (75 + (f % 2) * 32) * sc + Math.cos(t * 11 + f) * 10 * sc;
        ctx.fillStyle = "rgba(255,128,24,0.88)";
        ctx.beginPath();
        ctx.moveTo(fx - 26 * sc, -26 * sc);
        ctx.quadraticCurveTo(fx + flk, -26 * sc - fh, fx + 26 * sc, -26 * sc);
        ctx.closePath(); ctx.fill();
        ctx.fillStyle = "rgba(255,232,110,0.92)";
        ctx.beginPath();
        ctx.moveTo(fx - 13 * sc, -26 * sc);
        ctx.quadraticCurveTo(fx + flk * 0.5, -26 * sc - fh * 0.65, fx + 13 * sc, -26 * sc);
        ctx.closePath(); ctx.fill();
      }
    }

    ctx.restore();
  }

  function drawScoutBoat(x, y, sc, t, crewFn) {
    const rockY = Math.sin(t * 3.1) * 4.5 * sc;
    const roll = Math.sin(t * 3.1) * 0.022;
    ctx.save();
    ctx.translate(x, y + rockY);
    ctx.rotate(roll);

    // Foaming wake trail behind fast scout boat!
    const wake = ctx.createLinearGradient(-220 * sc, 10 * sc, -60 * sc, 10 * sc);
    wake.addColorStop(0, "rgba(220,244,255,0)");
    wake.addColorStop(1, "rgba(220,244,255,0.52)");
    ctx.fillStyle = wake;
    ctx.beginPath();
    ctx.moveTo(-90 * sc, 4 * sc);
    ctx.lineTo(-240 * sc, -4 * sc);
    ctx.lineTo(-240 * sc, 20 * sc);
    ctx.lineTo(-90 * sc, 14 * sc);
    ctx.closePath();
    ctx.fill();

    if (crewFn) crewFn(-18 * sc);

    const gH = ctx.createLinearGradient(0, -24 * sc, 0, 14 * sc);
    gH.addColorStop(0, "#a86430");
    gH.addColorStop(1, "#5c3314");
    ctx.fillStyle = gH;
    ctx.strokeStyle = "#2b1608";
    ctx.lineWidth = 2.6 * sc;
    ctx.beginPath();
    ctx.moveTo(-125 * sc, -24 * sc);
    ctx.quadraticCurveTo(0, -14 * sc, 132 * sc, -28 * sc);
    ctx.lineTo(94 * sc, 12 * sc);
    ctx.quadraticCurveTo(0, 18 * sc, -92 * sc, 12 * sc);
    ctx.closePath();
    ctx.fill(); ctx.stroke();

    // Red fluttering scout pennant at stern
    ctx.strokeStyle = "#6e421e";
    ctx.lineWidth = 4 * sc;
    ctx.beginPath(); ctx.moveTo(-88 * sc, -20 * sc); ctx.lineTo(-88 * sc, -95 * sc); ctx.stroke();
    const w = Math.sin(t * 8.5) * 9 * sc;
    ctx.fillStyle = "#d92626";
    ctx.beginPath();
    ctx.moveTo(-88 * sc, -94 * sc);
    ctx.quadraticCurveTo(-116 * sc, -86 * sc + w, -142 * sc, -78 * sc + w);
    ctx.lineTo(-88 * sc, -64 * sc);
    ctx.closePath();
    ctx.fill();
    ctx.restore();
  }

  function drawIronStakes(cx, baseY, sc, exposeRatio, count = 7, underwaterAlpha = 1.0) {
    ctx.save();
    ctx.globalAlpha = underwaterAlpha;
    const half = Math.floor(count / 2);
    for (let i = -half; i <= half; i++) {
      const sx = cx + i * 58 * sc;
      const h = (128 + (Math.abs(i) % 2) * 24) * sc * clamp(exposeRatio, 0.08, 1);
      const w = 15 * sc;
      const topY = baseY - h;
      // Wood pole gradient
      const gw = ctx.createLinearGradient(sx - w / 2, topY, sx + w / 2, topY);
      gw.addColorStop(0, "#7a4e28");
      gw.addColorStop(1, "#442812");
      ctx.fillStyle = gw;
      ctx.fillRect(sx - w / 2, topY + 28 * sc * clamp(exposeRatio, 0.2, 1), w, Math.max(0, h - 22 * sc));
      // Sharpened gleaming iron tip!
      const gi = ctx.createLinearGradient(sx - w * 0.6, topY, sx + w * 0.6, topY + 32 * sc);
      gi.addColorStop(0, "#f2f6fc");
      gi.addColorStop(0.5, "#9fb0c6");
      gi.addColorStop(1, "#445064");
      ctx.fillStyle = gi;
      ctx.strokeStyle = "#1a202c";
      ctx.lineWidth = 2 * sc;
      ctx.beginPath();
      ctx.moveTo(sx, topY);
      ctx.lineTo(sx - w * 0.62, topY + 32 * sc * clamp(exposeRatio, 0.25, 1));
      ctx.lineTo(sx + w * 0.62, topY + 32 * sc * clamp(exposeRatio, 0.25, 1));
      ctx.closePath();
      ctx.fill(); ctx.stroke();
    }
    ctx.restore();
  }

  // --- Scene Choreography Functions (all smooth 60fps on 1s!) ---
  function renderScene1(t, dur, speech, isCover = false) {
    const u = easeInOutSine(clamp(t / Math.max(0.5, dur)));
    const horizonY = H * (IS_PORTRAIT ? 0.56 : 0.66);

    // Twilight teal-gold atmospheric sky
    const gSky = ctx.createLinearGradient(0, 0, 0, horizonY);
    gSky.addColorStop(0, "#0b1629");
    gSky.addColorStop(0.55, "#1f3e5c");
    gSky.addColorStop(1, "#7c949e");
    ctx.fillStyle = gSky;
    ctx.fillRect(0, 0, W, H);

    // Subtle morning sunbeams
    ctx.save();
    ctx.globalCompositeOperation = "lighter";
    const sg = ctx.createRadialGradient(W * 0.78, horizonY - 40 * S, 10, W * 0.78, horizonY - 40 * S, 420 * S);
    sg.addColorStop(0, "rgba(255,214,132,0.34)");
    sg.addColorStop(1, "rgba(255,214,132,0)");
    ctx.fillStyle = sg;
    ctx.fillRect(0, 0, W, horizonY + 120 * S);
    ctx.restore();

    const pan = isCover ? 0 : lerp(-45, 55, u) * S;
    drawKarstBackdrops(horizonY, -pan * 0.25, -pan * 0.5, "day");
    drawRiverWater(horizonY, t, -pan * 0.6, "day");

    // Distant armada ships in depth parallax
    drawWarJunk(W * 0.20 + u * 85 * S, horizonY + 26 * S, S * 0.42, t + 1.2, { isFar: true });
    drawWarJunk(W * 0.80 + u * 65 * S, horizonY + 18 * S, S * 0.36, t + 2.5, { isFar: true });

    // Foreground Hero Flagship gliding smoothly left -> right!
    const shipX = isCover ? W * 0.50 : lerp(W * 0.34, W * 0.60, u);
    const shipY = horizonY + 115 * S;
    drawWarJunk(shipX, shipY, S * 0.96, t, {
      crewFn: (deckY) => {
        drawStickActor({
          x: -92 * S, y: deckY, scale: S * 0.78, facing: 1, costume: "enemy_soldier",
          action: "row", t, handProp: "spear", emotion: "focused", phase: 0.4,
        });
        drawStickActor({
          x: 82 * S, y: deckY, scale: S * 0.92, facing: 1, costume: "enemy_general",
          action: "sword_command", t, speech, speaking: !isCover, handProp: "sword",
          emotion: "smug", lookDx: 200, lookDy: -20,
        });
      },
    });
  }

  function renderScene2(t, dur, speech) {
    const u = easeInOutSine(clamp(t / Math.max(0.5, dur)));
    const floorY = H * (IS_PORTRAIT ? 0.635 : 0.78);

    // Warm antique tactical war room
    const gWall = ctx.createRadialGradient(W * 0.5, H * 0.36, 40 * S, W * 0.5, H * 0.45, W * 0.9);
    gWall.addColorStop(0, "#f5ead4");
    gWall.addColorStop(0.7, "#e2d0ad");
    gWall.addColorStop(1, "#bfa57a");
    ctx.fillStyle = gWall;
    ctx.fillRect(0, 0, W, H);

    // Subtle architectural wood beams & floor
    ctx.fillStyle = "#8a6239";
    ctx.fillRect(0, floorY, W, H - floorY);
    ctx.strokeStyle = "#4d3218";
    ctx.lineWidth = 4 * S;
    ctx.beginPath(); ctx.moveTo(0, floorY); ctx.lineTo(W, floorY); ctx.stroke();

    // Floating Illuminated Tactical Map Panel + Live Tide Clock HUD!
    const mx = W * 0.50;
    const my = H * (IS_PORTRAIT ? 0.365 : 0.38);
    const mw = W * (IS_PORTRAIT ? 0.80 : 0.62);
    const mh = (IS_PORTRAIT ? 330 : 230) * S;

    ctx.save();
    ctx.shadowColor = "rgba(48,28,10,0.28)";
    ctx.shadowBlur = 24 * S;
    ctx.fillStyle = "#faf1dd";
    ctx.strokeStyle = "#7a5228";
    ctx.lineWidth = 4 * S;
    roundRect(mx - mw / 2, my - mh / 2, mw, mh, 18 * S);
    ctx.fill();
    ctx.shadowBlur = 0;
    ctx.stroke();

    // Clip inside map panel
    ctx.save();
    roundRect(mx - mw / 2 + 4, my - mh / 2 + 4, mw - 8, mh - 8, 14 * S);
    ctx.clip();

    // Subtle map grid
    ctx.strokeStyle = "rgba(130,96,54,0.14)";
    ctx.lineWidth = 1;
    for (let gx = mx - mw / 2; gx < mx + mw / 2; gx += 42 * S) {
      ctx.beginPath(); ctx.moveTo(gx, my - mh / 2); ctx.lineTo(gx, my + mh / 2); ctx.stroke();
    }
    for (let gy = my - mh / 2; gy < my + mh / 2; gy += 42 * S) {
      ctx.beginPath(); ctx.moveTo(mx - mw / 2, gy); ctx.lineTo(mx + mw / 2, gy); ctx.stroke();
    }

    // Winding Bach Dang River channel on tactical map
    const rx0 = mx - mw * 0.44, ry0 = my + mh * 0.14;
    ctx.strokeStyle = "#2b7ca3";
    ctx.lineWidth = 34 * S;
    ctx.lineCap = "round";
    ctx.beginPath();
    ctx.moveTo(rx0, ry0);
    ctx.bezierCurveTo(mx - mw * 0.12, my - mh * 0.26, mx + mw * 0.12, my + mh * 0.34, mx + mw * 0.44, my - mh * 0.12);
    ctx.stroke();

    // Animated Red Ambush Arrow drawing smoothly across the river!
    const aProg = easeOutCubic(clamp(t / 2.2));
    ctx.strokeStyle = "#d42027";
    ctx.lineWidth = 6 * S;
    ctx.setLineDash([14 * S, 8 * S]);
    ctx.lineDashOffset = -t * 40 * S;
    ctx.beginPath();
    ctx.moveTo(rx0 + 25 * S, ry0 - 6 * S);
    ctx.lineTo(lerp(rx0 + 25 * S, mx + mw * 0.22, aProg), lerp(ry0 - 6 * S, my + 8 * S, aProg));
    ctx.stroke();
    ctx.setLineDash([]);

    // Map title ribbon top-left + Ambush Choke-Point Label
    ctx.fillStyle = "rgba(62,38,16,0.86)";
    ctx.font = `800 ${Math.round(20 * S)}px "Segoe UI", sans-serif`;
    ctx.textAlign = "left";
    ctx.textBaseline = "top";
    ctx.fillText("SÔNG BẠCH ĐẰNG · 938", mx - mw / 2 + 22 * S, my - mh / 2 + 18 * S);

    // Pulsing Red Ambush Choke-Point Target Ring
    const tx = mx + mw * 0.06, ty = my + mh * 0.05;
    const pulseR = (18 + Math.sin(t * 5.0) * 6) * S;
    ctx.strokeStyle = "rgba(212,32,39,0.75)";
    ctx.lineWidth = 3.5 * S;
    ctx.beginPath(); ctx.arc(tx, ty, pulseR, 0, Math.PI * 2); ctx.stroke();
    ctx.fillStyle = "#d42027";
    ctx.beginPath(); ctx.arc(tx, ty, 7 * S, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = "#b82026";
    ctx.font = `800 ${Math.round(18 * S)}px "Segoe UI", sans-serif`;
    ctx.textAlign = "center";
    ctx.textBaseline = "top";
    ctx.fillText("BÃI CỌC NGẦM", tx, ty + 26 * S);

    // Live Animated Tide Gauge Widget inside right corner of Map!
    const gaugeX = mx + mw * 0.30, gaugeY = my - mh * 0.34;
    const gw = 128 * S, gh = mh * 0.68;
    const tideOsc = 0.5 + 0.42 * Math.sin(t * 1.45);
    ctx.fillStyle = "rgba(22,30,44,0.88)";
    roundRect(gaugeX, gaugeY, gw, gh, 10 * S);
    ctx.fill();
    const fillH = gh * 0.72 * tideOsc;
    ctx.fillStyle = tideOsc > 0.5 ? "#38bdf8" : "#f59e0b";
    roundRect(gaugeX + 12 * S, gaugeY + gh - 14 * S - fillH, gw - 24 * S, fillH, 6 * S);
    ctx.fill();
    ctx.fillStyle = "#ffffff";
    ctx.font = `700 ${Math.round(18 * S)}px "Segoe UI", sans-serif`;
    ctx.textAlign = "center";
    ctx.fillText(tideOsc > 0.5 ? "TRIỀU LÊN" : "TRIỀU RÚT", gaugeX + gw / 2, gaugeY + 24 * S);
    ctx.restore();
    ctx.restore();

    // Wooden Strategy Table + Ngô Quyền smoothly walking up & pointing + Officer watching
    const tableY = floorY;
    ctx.fillStyle = "#6e421e";
    ctx.fillRect(W * 0.38, tableY - 68 * S, 16 * S, 68 * S);
    ctx.fillRect(W * 0.60, tableY - 68 * S, 16 * S, 68 * S);
    ctx.fillStyle = "#8a562a";
    roundRect(W * 0.33, tableY - 82 * S, W * 0.34, 18 * S, 6 * S);
    ctx.fill();

    const nqX = lerp(W * 0.22, W * 0.30, easeOutCubic(clamp(t / 1.4)));
    drawStickActor({
      x: nqX, y: floorY, scale: S * 1.02, facing: 1, costume: "general_vn",
      action: t < 1.2 ? "walk" : "point_map", t, speech, speaking: true,
      handProp: "pointer", emotion: "focused", lookDx: W * 0.50 - nqX, lookDy: -160 * S,
    });
    drawStickActor({
      x: W * 0.72, y: floorY, scale: S * 0.96, facing: -1, costume: "soldier_vn",
      action: "idle", t, handProp: "scroll", emotion: "focused", phase: 1.2,
      lookDx: nqX - W * 0.72, lookDy: -120 * S,
    });
  }

  function renderScene3(t, dur, speech) {
    const u = easeInOutSine(clamp(t / Math.max(0.5, dur)));
    const horizonY = H * (IS_PORTRAIT ? 0.54 : 0.64);

    // Midnight Rainy Sky + Glowing Moon
    const gSky = ctx.createLinearGradient(0, 0, 0, horizonY);
    gSky.addColorStop(0, "#060b18");
    gSky.addColorStop(1, "#182b47");
    ctx.fillStyle = gSky;
    ctx.fillRect(0, 0, W, H);

    const moonX = W * 0.76, moonY = H * 0.24;
    ctx.save();
    ctx.globalCompositeOperation = "lighter";
    const mg = ctx.createRadialGradient(moonX, moonY, 12 * S, moonX, moonY, 190 * S);
    mg.addColorStop(0, "rgba(220,238,255,0.55)");
    mg.addColorStop(0.35, "rgba(140,185,235,0.18)");
    mg.addColorStop(1, "rgba(80,120,180,0)");
    ctx.fillStyle = mg;
    ctx.beginPath(); ctx.arc(moonX, moonY, 190 * S, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
    ctx.fillStyle = "#eef6ff";
    ctx.beginPath(); ctx.arc(moonX, moonY, 34 * S, 0, Math.PI * 2); ctx.fill();

    drawKarstBackdrops(horizonY, -u * 14 * S, -u * 30 * S, "night");

    // Exposed riverbed mudbank + Stakes being hammered in -> Translucent Tide Rising smoothly to conceal them!
    const bankY = horizonY + 130 * S;
    ctx.fillStyle = "#1c1a1c";
    ctx.fillRect(0, horizonY, W, H - horizonY);

    // Stakes planted firmly in riverbed
    drawIronStakes(W * 0.56, bankY + 18 * S, S * 0.96, 0.95, 7, 1.0);

    // Soldiers hammering stakes + Ngô Quyền standing on elevated left embankment holding glowing torch!
    drawStickActor({
      x: W * 0.19, y: bankY - 22 * S, scale: S * 0.94, facing: 1, costume: "general_vn",
      action: "idle", t, speech, speaking: true, handProp: "torch", emotion: "focused",
      lookDx: 300, lookDy: -20,
    });
    drawStickActor({
      x: W * 0.42, y: bankY + 10 * S, scale: S * 0.92, facing: 1, costume: "soldier_vn",
      action: "hammer", t, handProp: "hammer", emotion: "fierce", phase: 0.0,
    });
    drawStickActor({
      x: W * 0.72, y: bankY + 10 * S, scale: S * 0.90, facing: -1, costume: "soldier_vn",
      action: "hammer", t, handProp: "hammer", emotion: "fierce", phase: 0.48,
    });

    // Translucent river tide rising smoothly from bottom up to conceal the iron tips!
    const tideY = lerp(bankY + 26 * S, bankY - 108 * S, easeInOutSine(clamp((t - 1.2) / Math.max(1.0, dur - 1.6))));
    drawRiverWater(tideY, t, -u * 25 * S, "night", 0.76);

    // Moonlight shimmer reflected on rising water
    ctx.fillStyle = "rgba(210,234,255,0.16)";
    for (let k = 0; k < 8; k++) {
      const ry = tideY + (14 + k * 24) * S;
      const rw = (58 - k * 4 + Math.sin(t * 4 + k) * 14) * S;
      ctx.fillRect(moonX - rw / 2, ry, rw, 4 * S);
    }

    // Falling rain streaks + water splash rings
    ctx.strokeStyle = "rgba(195,222,255,0.34)";
    ctx.lineWidth = 1.8 * S;
    for (let i = 0; i < 65; i++) {
      const rx = ((i * 89 + t * 240) % (W + 180)) - 90;
      const ry = ((i * 127 + t * 920) % (H + 140)) - 70;
      ctx.beginPath(); ctx.moveTo(rx, ry); ctx.lineTo(rx - 14 * S, ry + 38 * S); ctx.stroke();
    }
    for (let r = 0; r < 6; r++) {
      const age = (t * 1.4 + r * 0.17) % 1.0;
      const sx = W * (0.14 + r * 0.14);
      const sy = tideY + (28 + (r % 3) * 32) * S;
      ctx.strokeStyle = `rgba(205,232,255,${(1 - age) * 0.45})`;
      ctx.lineWidth = 1.6 * S;
      ctx.beginPath(); ctx.ellipse(sx, sy, (6 + age * 28) * S, (2 + age * 8) * S, 0, 0, Math.PI * 2); ctx.stroke();
    }
  }

  function renderScene4(t, dur, speech) {
    const u = easeInOutSine(clamp(t / Math.max(0.5, dur)));
    const horizonY = H * (IS_PORTRAIT ? 0.56 : 0.66);

    const gSky = ctx.createLinearGradient(0, 0, 0, horizonY);
    gSky.addColorStop(0, "#102238");
    gSky.addColorStop(0.6, "#2c567a");
    gSky.addColorStop(1, "#9cb8c4");
    ctx.fillStyle = gSky;
    ctx.fillRect(0, 0, W, H);

    // Dynamic right-tracking parallax!
    const trackPan = u * 260 * S;
    drawKarstBackdrops(horizonY, -trackPan * 0.3, -trackPan * 0.65, "day");
    drawRiverWater(horizonY, t, -trackPan * 0.85, "day");

    // Faint submerged silhouette of the hidden stakes gliding under the water!
    drawIronStakes(W * 0.68 - u * 80 * S, horizonY + 150 * S, S * 0.90, 0.85, 7, 0.22);

    // Enemy Warship surging forward in hot pursuit!
    const enemyX = lerp(W * 0.26, W * 0.44, u);
    const enemyY = horizonY + 95 * S;
    drawWarJunk(enemyX, enemyY, S * 0.82, t, {
      crewFn: (deckY) => {
        drawStickActor({
          x: 74 * S, y: deckY, scale: S * 0.82, facing: 1, costume: "enemy_general",
          action: "sword_command", t, speech, speaking: true, handProp: "sword",
          emotion: "fierce", lookDx: 260, lookDy: 10,
        });
      },
    });

    // Sleek Vietnamese Decoy Scout Boat darting swiftly ahead!
    const scoutX = lerp(W * 0.68, W * 0.84, u);
    const scoutY = horizonY + 132 * S;
    drawScoutBoat(scoutX, scoutY, S * 0.92, t, (deckY) => {
      drawStickActor({
        x: 6 * S, y: deckY, scale: S * 0.78, facing: 1, costume: "soldier_vn",
        action: "row", t, handProp: "spear", emotion: "smug", lookDx: -160, lookDy: -10,
      });
    });
  }

  function renderScene5(t, dur, speech, silenceLead) {
    const inSilence = silenceLead >= 0.15 && t < silenceLead;
    const tPost = Math.max(0, t - silenceLead);
    const uPost = easeOutCubic(clamp(tPost / Math.max(0.5, dur - silenceLead)));
    const horizonY = H * (IS_PORTRAIT ? 0.55 : 0.65);

    // Damped cinematic impact camera shake right on the payoff hit!
    let sx = 0, sy = 0;
    if (!inSilence && tPost < 0.75) {
      const dec = 1 - tPost / 0.75;
      sx = Math.sin(tPost * 52) * 14 * dec * S;
      sy = Math.cos(tPost * 44) * 10 * dec * S;
    }

    ctx.save();
    // Subtle crash-zoom into the piercing ship!
    const zoom = inSilence ? 1.0 : lerp(1.0, 1.10, easeOutCubic(clamp(tPost / 2.4)));
    ctx.translate(W * 0.5 + sx, H * 0.5 + sy);
    ctx.scale(zoom, zoom);
    ctx.translate(-W * 0.5, -H * 0.5);

    // Burning Sunset Dusk Sky
    const gSky = ctx.createLinearGradient(0, 0, 0, horizonY);
    gSky.addColorStop(0, "#1c0912");
    gSky.addColorStop(0.5, "#7c201c");
    gSky.addColorStop(1, "#e06d2c");
    ctx.fillStyle = gSky;
    ctx.fillRect(-100, -100, W + 200, H + 200);

    // Crimson setting sun
    ctx.save();
    ctx.globalCompositeOperation = "lighter";
    const sg = ctx.createRadialGradient(W * 0.64, horizonY - 40 * S, 10, W * 0.64, horizonY - 40 * S, 340 * S);
    sg.addColorStop(0, "rgba(255,180,72,0.65)");
    sg.addColorStop(1, "rgba(255,90,24,0)");
    ctx.fillStyle = sg;
    ctx.fillRect(0, 0, W, horizonY + 120 * S);
    ctx.restore();

    drawKarstBackdrops(horizonY, -12 * S, -24 * S, "dusk");

    // Receding tide dropping rapidly right as the payoff hits!
    const dropU = inSilence ? clamp(t / silenceLead) * 0.25 : clamp(0.25 + uPost * 0.75);
    const waterTop = lerp(horizonY + 18 * S, horizonY + 135 * S, dropU);
    drawRiverWater(waterTop, t, -20 * S, "dusk");

    // Impaled burning enemy flagship tilting sharply on the exposed stakes!
    const shipX = W * 0.60;
    const shipY = horizonY + 95 * S;
    const tiltAmt = inSilence ? 0.02 : easeOutQuart(clamp(tPost / 0.55)) * 0.21;
    drawWarJunk(shipX, shipY, S * 0.92, t, {
      tilting: tiltAmt,
      burning: !inSilence,
      crewFn: (deckY) => {
        drawStickActor({
          x: 24 * S, y: deckY, scale: S * 0.88, facing: -1, costume: "enemy_general",
          action: inSilence ? "idle" : "stagger_shock", t: tPost, handProp: inSilence ? "sword" : "none",
          emotion: "shocked",
        });
      },
    });

    // Iron-tipped stakes visibly piercing right in front of the hull!
    const stakeExpose = inSilence ? 0.35 : clamp(0.45 + easeOutCubic(clamp(tPost / 0.4)) * 0.55);
    drawIronStakes(shipX, horizonY + 148 * S, S * 1.04, stakeExpose, 7, 1.0);

    // Vietnamese General & Soldiers charging smoothly from the left riverbank!
    const bankY = horizonY + 145 * S;
    drawStickActor({
      x: lerp(W * 0.06, W * 0.28, uPost), y: bankY, scale: S * 0.94, facing: 1, costume: "general_vn",
      action: "charge", t, speech, speaking: !inSilence, handProp: "spear", emotion: "fierce",
      lookDx: 300, lookDy: -20,
    });
    drawStickActor({
      x: lerp(-W * 0.04, W * 0.16, uPost), y: bankY + 8 * S, scale: S * 0.88, facing: 1, costume: "soldier_vn",
      action: "charge", t, handProp: "spear", emotion: "fierce", phase: 0.45,
    });

    // Rising glowing embers
    for (let i = 0; i < 42; i++) {
      const ex = ((i * 107 + Math.sin(t * 2.2 + i) * 35 + t * 34) % (W + 40)) - 20;
      const ey = H - ((i * 83 + t * (105 + (i % 4) * 28)) % (H + 40));
      const r = (2 + (i % 3) * 1.5) * S;
      ctx.fillStyle = i % 2 === 0 ? "rgba(255,210,80,0.85)" : "rgba(255,108,36,0.8)";
      ctx.beginPath(); ctx.arc(ex, ey, r, 0, Math.PI * 2); ctx.fill();
    }

    ctx.restore();

    // Silence tension veil -> Impact Radial Flash!
    if (inSilence) {
      ctx.fillStyle = "rgba(6,6,12,0.28)";
      ctx.fillRect(0, 0, W, H);
    } else if (tPost < 0.32) {
      const a = (1 - tPost / 0.32) * 0.42;
      ctx.fillStyle = `rgba(255,220,130,${a})`;
      ctx.fillRect(0, 0, W, H);
    }
  }

  function renderScene6(t, dur, speech) {
    const u = easeInOutSine(clamp(t / Math.max(0.5, dur)));
    const groundY = H * (IS_PORTRAIT ? 0.635 : 0.77);

    // Golden Sunrise Sky
    const gSky = ctx.createLinearGradient(0, 0, 0, groundY);
    gSky.addColorStop(0, "#151d3d");
    gSky.addColorStop(0.5, "#ad593b");
    gSky.addColorStop(1, "#f7cf78");
    ctx.fillStyle = gSky;
    ctx.fillRect(0, 0, W, H);

    // Volumetric slowly rotating sunrise god-rays!
    const sunX = W * 0.50, sunY = groundY - 125 * S;
    ctx.save();
    ctx.globalCompositeOperation = "lighter";
    ctx.translate(sunX, sunY);
    ctx.rotate(t * 0.06);
    for (let r = 0; r < 12; r++) {
      ctx.rotate((Math.PI * 2) / 12);
      const rg = ctx.createLinearGradient(0, 0, 0, -520 * S);
      rg.addColorStop(0, "rgba(255,232,148,0.22)");
      rg.addColorStop(1, "rgba(255,232,148,0)");
      ctx.fillStyle = rg;
      ctx.beginPath();
      ctx.moveTo(-18 * S, 0);
      ctx.lineTo(-76 * S, -520 * S);
      ctx.lineTo(76 * S, -520 * S);
      ctx.lineTo(18 * S, 0);
      ctx.closePath();
      ctx.fill();
    }
    ctx.restore();

    // Glowing Sunrise Disc
    ctx.save();
    ctx.globalCompositeOperation = "lighter";
    const sGlow = ctx.createRadialGradient(sunX, sunY, 18 * S, sunX, sunY, 220 * S);
    sGlow.addColorStop(0, "rgba(255,244,190,0.92)");
    sGlow.addColorStop(0.4, "rgba(255,196,92,0.35)");
    sGlow.addColorStop(1, "rgba(255,160,60,0)");
    ctx.fillStyle = sGlow;
    ctx.beginPath(); ctx.arc(sunX, sunY, 220 * S, 0, Math.PI * 2); ctx.fill();
    ctx.restore();

    drawKarstBackdrops(groundY, 0, 0, "dawn");

    // Grand Vietnamese Curved-Roof Citadel Gate Silhouette
    const gw = 360 * S, gh = 175 * S;
    ctx.fillStyle = "#362026";
    ctx.fillRect(sunX - gw / 2, groundY - gh, gw, gh);
    ctx.fillStyle = "#1a0f14";
    ctx.beginPath();
    ctx.arc(sunX, groundY, 56 * S, Math.PI, 0);
    ctx.fill();
    // Curved double-tier pagoda roof eaves
    ctx.fillStyle = "#8a2220";
    ctx.strokeStyle = "#f4c542";
    ctx.lineWidth = 3 * S;
    ctx.beginPath();
    ctx.moveTo(sunX - gw * 0.72, groundY - gh + 10 * S);
    ctx.quadraticCurveTo(sunX - gw * 0.42, groundY - gh - 16 * S, sunX - gw * 0.34, groundY - gh - 68 * S);
    ctx.lineTo(sunX + gw * 0.34, groundY - gh - 68 * S);
    ctx.quadraticCurveTo(sunX + gw * 0.42, groundY - gh - 16 * S, sunX + gw * 0.72, groundY - gh + 10 * S);
    ctx.closePath();
    ctx.fill(); ctx.stroke();

    // Stone Citadel Courtyard
    const gGnd = ctx.createLinearGradient(0, groundY, 0, H);
    gGnd.addColorStop(0, "#46352e");
    gGnd.addColorStop(1, "#1e1614");
    ctx.fillStyle = gGnd;
    ctx.fillRect(0, groundY, W, H - groundY);
    ctx.strokeStyle = "rgba(247,207,120,0.6)";
    ctx.lineWidth = 3 * S;
    ctx.beginPath(); ctx.moveTo(0, groundY); ctx.lineTo(W, groundY); ctx.stroke();

    // Ngô Quyền marches to center & plants fluttering Victory Banner + 2 cheering warriors!
    const nqX = lerp(W * 0.40, W * 0.49, easeOutCubic(clamp(t / 1.4)));
    drawStickActor({
      x: W * 0.24, y: groundY + 4 * S, scale: S * 0.90, facing: 1, costume: "soldier_vn",
      action: "cheer", t, handProp: "spear", emotion: "proud", phase: 0.2,
    });
    drawStickActor({
      x: W * 0.76, y: groundY + 4 * S, scale: S * 0.90, facing: -1, costume: "soldier_vn",
      action: "cheer", t, handProp: "spear", emotion: "proud", phase: 0.75,
    });
    drawStickActor({
      x: nqX, y: groundY + 8 * S, scale: S * 1.06, facing: 1, costume: "general_vn",
      action: t < 1.2 ? "walk" : "raise_flag", t, speech, speaking: true,
      handProp: "war_flag", emotion: "proud",
    });

    // Rising golden dust motes
    for (let i = 0; i < 28; i++) {
      const dx = ((i * 127 + Math.sin(t + i) * 25) % W);
      const dy = H - ((i * 97 + t * (48 + (i % 3) * 18)) % H);
      ctx.fillStyle = "rgba(255,232,140,0.55)";
      ctx.beginPath(); ctx.arc(dx, dy, (2 + (i % 3)) * S, 0, Math.PI * 2); ctx.fill();
    }
  }

  // --- Safe-Zone Editorial HUD & Karaoke Subtitles (Native Chrome DirectWrite!) ---
  function drawHUD(scene, tLocal, tGlobal, speech, silenceLead) {
    const isLight = scene.background === "map_war_room";
    const textCx = W * (IS_PORTRAIT ? 0.48 : 0.50);
    const maxTextW = W * (IS_PORTRAIT ? 0.76 : 0.86);
    const inSilence = silenceLead >= 0.15 && tLocal < silenceLead;
    const tPost = Math.max(0, tLocal - silenceLead);

    // Top Progress Bar
    const py = H * (IS_PORTRAIT ? 0.088 : 0.042);
    const bl = W * 0.08, br = W * (IS_PORTRAIT ? 0.82 : 0.92);
    roundRect(bl, py, br - bl, 7 * S, 4 * S);
    ctx.fillStyle = isLight ? "rgba(40,28,16,0.22)" : "rgba(255,255,255,0.22)";
    ctx.fill();
    roundRect(bl, py, (br - bl) * clamp(tGlobal / Math.max(0.1, DATA.totalDuration)), 7 * S, 4 * S);
    ctx.fillStyle = "#f5c842";
    ctx.fill();

    // Era / Year Pill
    const badge = (scene.year_tag || DATA.eraBadge || "").toUpperCase();
    if (badge) {
      ctx.font = `700 ${Math.round(24 * S)}px "Segoe UI", system-ui, sans-serif`;
      const bw = ctx.measureText(badge).width + 40 * S;
      const bh = 42 * S;
      const by = H * (IS_PORTRAIT ? 0.114 : 0.068);
      roundRect(textCx - bw / 2, by, bw, bh, bh / 2);
      ctx.fillStyle = "rgba(184,32,38,0.92)";
      ctx.strokeStyle = "rgba(245,200,66,0.9)";
      ctx.lineWidth = 2.2 * S;
      ctx.fill(); ctx.stroke();
      ctx.fillStyle = "#fffcf0";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(badge, textCx, by + bh / 2 + 1 * S);
    }

    // Spring-Settled Punchy Headline
    if (scene.headline) {
      const hText = scene.headline.toUpperCase();
      const sp = springStep(tPost, 210, 19);
      const hy = H * (IS_PORTRAIT ? 0.185 : 0.155) + (1 - Math.min(1.04, sp)) * 18 * S;
      let fSize = Math.round((IS_PORTRAIT ? 62 : 48) * S);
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
      ctx.strokeStyle = isLight ? "rgba(255,250,240,0.94)" : "rgba(10,12,20,0.94)";
      ctx.strokeText(hText, textCx, hy);
      ctx.fillStyle = isLight ? "#b82026" : "#ffd84d";
      ctx.fillText(hText, textCx, hy);
    }

    // Bottom Frosted-Glass Karaoke Captions inside TikTok Safe Zone (y = 70%..78%)
    const lines = (scene.caption || "").split("\n").map((l) => l.trim()).filter(Boolean).slice(0, 2);
    if (lines.length) {
      let fCap = Math.round((IS_PORTRAIT ? 46 : 36) * S);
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
      const boxY = H * (IS_PORTRAIT ? 0.695 : 0.805);

      ctx.save();
      ctx.shadowColor = "rgba(0,0,0,0.45)";
      ctx.shadowBlur = 18 * S;
      roundRect(textCx - boxW / 2, boxY, boxW, boxH, 16 * S);
      ctx.fillStyle = "rgba(10,14,24,0.78)";
      ctx.fill();
      ctx.shadowBlur = 0;
      ctx.strokeStyle = "rgba(245,200,66,0.42)";
      ctx.lineWidth = 2 * S;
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
          const isHit = !inSilence && ((activeNorm && normToken(wd) === activeNorm) || (gi === progIdx && speech.progress > 0 && speech.progress < 0.999));
          ctx.lineWidth = 6 * S;
          ctx.strokeStyle = "rgba(6,8,14,0.92)";
          ctx.strokeText(wd, curX, ly);
          ctx.fillStyle = isHit ? (li === 0 ? "#ffd84d" : "#70e8ff") : (li === 0 ? "#ffffff" : "#ffe27a");
          ctx.fillText(wd, curX, ly);
          curX += ctx.measureText(wd).width + spW;
        }
        runIdx += words.length;
      }
      ctx.restore();
    }
  }

  function renderCover(t) {
    renderScene1(2.2, 6.5, { energy: 0, viseme: "closed" }, true);
    // Subtle dark gradient top scrim so cover headline pops dramatically
    const topScrim = ctx.createLinearGradient(0, 0, 0, H * 0.36);
    topScrim.addColorStop(0, "rgba(6,10,20,0.72)");
    topScrim.addColorStop(1, "rgba(6,10,20,0)");
    ctx.fillStyle = topScrim;
    ctx.fillRect(0, 0, W, H * 0.36);

    // Single crisp Era pill top-left
    const tag = (DATA.eraBadge || "LỊCH SỬ").toUpperCase();
    ctx.font = `800 ${Math.round(28 * S)}px "Segoe UI", system-ui, sans-serif`;
    const bw = ctx.measureText(tag).width + 44 * S;
    roundRect(52 * S, 54 * S, bw, 50 * S, 14 * S);
    ctx.fillStyle = "#c42424";
    ctx.strokeStyle = "#f5c842";
    ctx.lineWidth = 3 * S;
    ctx.fill(); ctx.stroke();
    ctx.fillStyle = "#ffffff";
    ctx.textAlign = "left";
    ctx.textBaseline = "middle";
    ctx.fillText(tag, 74 * S, 80 * S);

    // Huge bold Cover Headline + Subline (auto-fitted cleanly inside 88% width)
    const maxCoverW = W * 0.88;
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.lineJoin = "round";
    const head = (DATA.thumbnailHeadline || "BẪY THỦY TRIỀU!").toUpperCase();
    let fHead = Math.round((IS_PORTRAIT ? 106 : 86) * S);
    ctx.font = `900 ${fHead}px "Segoe UI", system-ui, sans-serif`;
    const headW = ctx.measureText(head).width;
    if (headW > maxCoverW) {
      fHead = Math.max(36, Math.floor(fHead * (maxCoverW / headW)));
      ctx.font = `900 ${fHead}px "Segoe UI", system-ui, sans-serif`;
    }
    ctx.lineWidth = Math.max(8, fHead * 0.15);
    ctx.strokeStyle = "#080c16";
    ctx.strokeText(head, W * 0.5, H * (IS_PORTRAIT ? 0.175 : 0.18));
    ctx.fillStyle = "#ffd84d";
    ctx.fillText(head, W * 0.5, H * (IS_PORTRAIT ? 0.175 : 0.18));

    if (DATA.thumbnailSubline) {
      const sub = DATA.thumbnailSubline.toUpperCase();
      let fSub = Math.round((IS_PORTRAIT ? 44 : 36) * S);
      ctx.font = `800 ${fSub}px "Segoe UI", system-ui, sans-serif`;
      const subW = ctx.measureText(sub).width;
      if (subW > maxCoverW - 44 * S) {
        fSub = Math.max(20, Math.floor(fSub * ((maxCoverW - 44 * S) / subW)));
        ctx.font = `800 ${fSub}px "Segoe UI", system-ui, sans-serif`;
      }
      const pillW = Math.min(maxCoverW, ctx.measureText(sub).width + 44 * S);
      const pillH = fSub + 26 * S;
      const subY = H * (IS_PORTRAIT ? 0.255 : 0.29);
      roundRect(W * 0.5 - pillW / 2, subY - pillH / 2, pillW, pillH, pillH / 2);
      ctx.fillStyle = "rgba(10,14,24,0.82)";
      ctx.strokeStyle = "rgba(245,200,66,0.75)";
      ctx.lineWidth = 2.6 * S;
      ctx.fill(); ctx.stroke();
      ctx.fillStyle = "#ffffff";
      ctx.fillText(sub, W * 0.5, subY + 1 * S);
    }
  }

  // --- Main Deterministic Frame Entrypoint (called per-frame at 60 FPS by CDP) ---
  const sceneById = {};
  for (const sc of DATA.scenes) sceneById[sc.scene_id] = sc;

  window.renderAt = function renderAt(tGlobal) {
    if (tGlobal < DATA.introSec) {
      renderCover(tGlobal);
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

    if (sc.scene_id === 1) renderScene1(tLocal, dur, speech, false);
    else if (sc.scene_id === 2) renderScene2(tLocal, dur, speech);
    else if (sc.scene_id === 3) renderScene3(tLocal, dur, speech);
    else if (sc.scene_id === 4) renderScene4(tLocal, dur, speech);
    else if (sc.scene_id === 5) renderScene5(tLocal, dur, speech, silenceLead);
    else renderScene6(tLocal, dur, speech);

    drawHUD(sc, tLocal, tGlobal, speech, silenceLead);

    // Smooth cinematic 0.28s fade-in transition between scenes!
    if (tLocal < 0.28) {
      ctx.fillStyle = `rgba(6,8,14,${(1 - tLocal / 0.28) * 0.72})`;
      ctx.fillRect(0, 0, W, H);
    }
    return true;
  };
})();
