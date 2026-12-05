(() => {
  "use strict";

  const DATA = window.__MOTION_DATA__;
  const canvas = document.getElementById("stage");
  const ctx = canvas.getContext("2d", { alpha: false });
  const W = DATA.width;
  const H = DATA.height;
  const IS_PORTRAIT = H > W;
  const S = IS_PORTRAIT ? W / 1080 : H / 720;

  // --- Pure Floating-Point Smooth Math & Easing (on 1s, 60 FPS, zero jitter) ---
  const clamp = (v, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const easeOutCubic = (t) => 1 - Math.pow(1 - clamp(t), 3);
  const easeInOutSine = (t) => -(Math.cos(Math.PI * clamp(t)) - 1) / 2;
  const easeOutQuart = (t) => 1 - Math.pow(1 - clamp(t), 4);
  const springStep = (t, k = 185, d = 18) => {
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

  // --- Modern Streetwear 2-Bone IK Stickman (Vibrant Orange Hoodie + Sneakers) ---
  function drawModernStickman(opts) {
    const {
      x, y, scale = 1, facing = 1, action = "idle", t = 0,
      speech = { energy: 0, viseme: "closed" }, speaking = false,
      emotion = "confident", handProp = "none", lookDx = null, lookDy = null,
      darkMode = false, shadowOnly = false,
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
    let lean = 4 * f * sc;
    let lfT = { x: x - 20 * f * sc, y };
    let rfT = { x: x + 22 * f * sc, y };
    let lhT = { x: x - 28 * f * sc, y: y - hipH - 18 * sc };
    let rhT = { x: x + 42 * f * sc, y: y - hipH - 22 * sc };

    if (action === "walk_confident" || action === "pace_anxious") {
      const fast = action === "pace_anxious";
      const spd = fast ? 7.4 : 5.4;
      const cyc = t * spd;
      const stride = (fast ? 30 : 34) * sc;
      const lift = (fast ? 16 : 20) * sc;
      const s1 = Math.sin(cyc), c1 = Math.cos(cyc);
      hipH = 86 * sc + Math.abs(s1) * 6 * sc;
      lean = (fast ? 13 : 9) * f * sc;
      lfT = { x: x + f * stride * s1, y: y - Math.max(0, c1) * lift };
      rfT = { x: x - f * stride * s1, y: y - Math.max(0, -c1) * lift };
      if (handProp === "briefcase") {
        lhT = { x: x - f * 20 * s1 * sc, y: y - hipH - 12 * sc };
        rhT = { x: x + f * 30 * sc, y: y - hipH + 14 * sc + s1 * 4 * sc };
      } else if (fast) {
        // Checking bare wrist nervously + scratching temple
        lhT = { x: x + f * 26 * sc, y: y - hipH - 44 * sc };
        rhT = { x: x + f * 18 * sc, y: y - hipH - 86 * sc + Math.sin(t * 9) * 3 * sc };
      } else {
        lhT = { x: x - f * 26 * s1 * sc, y: y - hipH - 14 * sc };
        rhT = { x: x + f * 26 * s1 * sc, y: y - hipH - 16 * sc };
      }
    } else if (action === "stretch_relax") {
      const sw = Math.sin(t * 2.1);
      hipH = 88 * sc + Math.abs(sw) * 4 * sc;
      lean = -6 * f * sc;
      lfT = { x: x - 26 * f * sc, y };
      rfT = { x: x + 28 * f * sc, y };
      // Relaxed arms behind head / stretching out happily
      lhT = { x: x - f * 34 * sc, y: y - hipH - (78 + sw * 8) * sc };
      rhT = { x: x + f * (36 + sw * 10) * sc, y: y - hipH - (82 - sw * 6) * sc };
    } else if (action === "hug_knees") {
      // Curled sitting on floor rocking softly in isolation
      const rock = Math.sin(t * 2.2) * 5 * sc;
      hipH = 34 * sc;
      lean = (18 * f + rock) * sc;
      lfT = { x: x + f * 38 * sc, y };
      rfT = { x: x + f * 48 * sc, y };
      lhT = { x: x + f * 40 * sc, y: y - 40 * sc };
      rhT = { x: x + f * 44 * sc, y: y - 46 * sc };
    } else if (action === "cover_ears") {
      // Recoiling slightly & covering ears from phantom whispers
      const shiver = Math.sin(t * 15) * 2.2 * sc;
      hipH = 83 * sc;
      lean = -12 * f * sc + shiver;
      lfT = { x: x - 30 * f * sc, y };
      rfT = { x: x + 24 * f * sc, y };
      lhT = { x: x - 20 * sc + shiver, y: y - hipH - torsoH - 18 * sc };
      rhT = { x: x + 20 * sc - shiver, y: y - hipH - torsoH - 18 * sc };
    } else if (action === "shock_epiphany") {
      const u = easeOutQuart(clamp(t / 0.7));
      const pulse = Math.sin(t * 9) * 2.5 * sc;
      hipH = (86 - 5 * Math.sin(u * Math.PI)) * sc;
      lean = (-10 * u) * f * sc + pulse;
      lfT = { x: x - 28 * f * sc, y };
      rfT = { x: x + 30 * f * sc, y };
      lhT = { x: x - f * 34 * sc, y: y - hipH - (54 + 34 * u) * sc };
      rhT = { x: x + f * 38 * sc, y: y - hipH - (56 + 38 * u) * sc };
    } else if (action === "shield_sunlight") {
      const lift = easeOutCubic(clamp(t / 0.9));
      hipH = 88 * sc + Math.sin(t * 2.2) * 2.5 * sc;
      lean = 5 * f * sc;
      lfT = { x: x - 24 * f * sc, y };
      rfT = { x: x + 26 * f * sc, y };
      lhT = { x: x - f * 26 * sc, y: y - hipH - 12 * sc };
      // Right hand raised gracefully to forehead shielding golden sunlight
      rhT = { x: x + f * 16 * sc, y: y - hipH - torsoH - (10 + 26 * lift) * sc };
    } else if (action === "shadow_whisper") {
      // Eerie slightly elongated wall shadow reaching out toward him
      const sway = Math.sin(t * 2.4) * 10 * sc;
      hipH = 92 * sc;
      lean = (16 * f + sway * 0.4) * sc;
      lfT = { x: x - 20 * f * sc, y };
      rfT = { x: x + 24 * f * sc, y };
      lhT = { x: x - f * 20 * sc, y: y - hipH - 22 * sc };
      rhT = { x: x + f * (68 + sway) * sc, y: y - hipH - (52 + Math.cos(t * 2.6) * 8) * sc };
    } else {
      // Confident storytelling idle
      const breath = Math.sin(t * 2.3) * 3 * sc;
      const gY = Math.sin(t * 3.0) * 10 * sc + spE * 14 * sc;
      const gX = Math.cos(t * 2.1) * 7 * sc + spE * 10 * sc;
      hipH = 88 * sc + breath * 0.4;
      lean = (4 + spE * 4) * f * sc;
      lhT = { x: x - f * 26 * sc, y: y - hipH - 18 * sc };
      rhT =
        handProp === "briefcase"
          ? { x: x + f * 30 * sc, y: y - hipH + 14 * sc }
          : { x: x + f * (46 + gX) * sc, y: y - hipH - (34 + gY) * sc };
    }

    const hip = { x, y: y - hipH };
    const sh = { x: x + lean, y: hip.y - torsoH };
    const head = { x: sh.x + lean * 0.08, y: sh.y - headR - 7 * sc };

    const lk = solveIK(hip.x - 8 * f * sc, hip.y, lfT.x, lfT.y, uLeg, lLeg, action === "hug_knees" ? f : -f);
    const rk = solveIK(hip.x + 8 * f * sc, hip.y, rfT.x, rfT.y, uLeg, lLeg, action === "hug_knees" ? f : -f);
    const le = solveIK(sh.x - 14 * f * sc, sh.y + 6 * sc, lhT.x, lhT.y, uArm, lArm, f);
    const re = solveIK(sh.x + 14 * f * sc, sh.y + 6 * sc, rhT.x, rhT.y, uArm, lArm, f);

    ctx.save();

    if (shadowOnly) {
      // Translucent smoky detached shadow silhouette on the white wall
      ctx.globalAlpha = 0.72;
      const sInk = "#111827";
      drawLimb(hip.x - 8 * f * sc, hip.y, lk.jx, lk.jy, lk.ex, lk.ey, limbW * 1.15, sInk);
      drawLimb(hip.x + 8 * f * sc, hip.y, rk.jx, rk.jy, rk.ex, rk.ey, limbW * 1.15, sInk);
      drawLimb(sh.x - 14 * f * sc, sh.y + 6 * sc, le.jx, le.jy, le.ex, le.ey, limbW * 1.1, sInk);
      ctx.fillStyle = sInk;
      ctx.beginPath();
      ctx.moveTo(sh.x - 24 * sc, sh.y - 4 * sc);
      ctx.lineTo(sh.x + 24 * sc, sh.y - 4 * sc);
      ctx.lineTo(hip.x + 28 * sc, hip.y + 14 * sc);
      ctx.lineTo(hip.x - 28 * sc, hip.y + 14 * sc);
      ctx.closePath();
      ctx.fill();
      drawLimb(sh.x + 14 * f * sc, sh.y + 6 * sc, re.jx, re.jy, re.ex, re.ey, limbW * 1.1, sInk);
      ctx.beginPath();
      ctx.arc(head.x, head.y, headR * 1.04, 0, Math.PI * 2);
      ctx.fill();
      // Eerie glowing white eyes in the detached shadow!
      ctx.globalAlpha = 0.95;
      ctx.fillStyle = "#f8fafc";
      ctx.shadowColor = "#38bdf8";
      ctx.shadowBlur = 10 * sc;
      ctx.beginPath();
      ctx.ellipse(head.x + f * 6 * sc - 8 * sc, head.y - 3 * sc, 5 * sc, 3.2 * sc, 0, 0, Math.PI * 2);
      ctx.ellipse(head.x + f * 6 * sc + 8 * sc, head.y - 3 * sc, 5 * sc, 3.2 * sc, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
      return { head, hip, sh, re };
    }

    const ink = darkMode ? "#0b1120" : "#111827";
    const hoodieA = "#fb923c";
    const hoodieB = "#ea580c";
    const hoodieDark = "#c2410c";
    const pantsCol = "#1e293b";
    const rim = darkMode ? "rgba(56,189,248,0.65)" : "rgba(15,23,42,0.16)";

    // Soft clinical floor contact shadow
    ctx.fillStyle = darkMode ? "rgba(0,0,0,0.45)" : "rgba(15,23,42,0.14)";
    ctx.beginPath();
    ctx.ellipse(x, y + 3 * sc, 46 * sc, 9 * sc, 0, 0, Math.PI * 2);
    ctx.fill();

    // Back leg + sneaker
    drawLimb(hip.x - 8 * f * sc, hip.y, lk.jx, lk.jy, lk.ex, lk.ey, limbW, ink);
    drawTaperedSegment(hip.x - 8 * f * sc, hip.y, lk.jx, lk.jy, 11 * sc, 8 * sc, pantsCol, ink);
    drawSneaker(lk.ex, lk.ey, f, sc, ink);

    // Back arm + sleeve
    drawLimb(sh.x - 14 * f * sc, sh.y + 6 * sc, le.jx, le.jy, le.ex, le.ey, limbW, ink);
    drawTaperedSegment(sh.x - 14 * f * sc, sh.y + 6 * sc, le.jx, le.jy, 11 * sc, 8.5 * sc, hoodieDark, ink);

    // Front leg + sneaker
    drawLimb(hip.x + 8 * f * sc, hip.y, rk.jx, rk.jy, rk.ex, rk.ey, limbW, ink);
    drawTaperedSegment(hip.x + 8 * f * sc, hip.y, rk.jx, rk.jy, 11 * sc, 8 * sc, pantsCol, ink);
    drawSneaker(rk.ex, rk.ey, f, sc, ink);

    // Vibrant Modern Hoodie Torso
    const gH = ctx.createLinearGradient(sh.x - 28 * sc, sh.y, sh.x + 28 * sc, hip.y);
    gH.addColorStop(0, hoodieA);
    gH.addColorStop(1, hoodieB);
    ctx.save();
    ctx.shadowColor = rim;
    ctx.shadowBlur = (darkMode ? 18 : 10) * sc;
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
    ctx.strokeStyle = ink;
    ctx.lineWidth = 2.8 * sc;
    ctx.stroke();

    // Hoodie collar + white drawstrings + kangaroo pocket line
    ctx.strokeStyle = "#fff7ed";
    ctx.lineWidth = 2.6 * sc;
    ctx.lineCap = "round";
    ctx.beginPath();
    ctx.moveTo(sh.x - 7 * sc, sh.y + 2 * sc);
    ctx.lineTo(sh.x - 9 * sc, sh.y + 24 * sc);
    ctx.moveTo(sh.x + 7 * sc, sh.y + 2 * sc);
    ctx.lineTo(sh.x + 9 * sc, sh.y + 24 * sc);
    ctx.stroke();
    ctx.strokeStyle = "rgba(124,45,18,0.45)";
    ctx.lineWidth = 2.2 * sc;
    ctx.beginPath();
    ctx.moveTo(hip.x - 16 * sc, hip.y - 12 * sc);
    ctx.lineTo(hip.x + 16 * sc, hip.y - 12 * sc);
    ctx.stroke();

    // Front arm + optional metallic 1 TỶ briefcase!
    drawLimb(sh.x + 14 * f * sc, sh.y + 6 * sc, re.jx, re.jy, re.ex, re.ey, limbW, ink);
    drawTaperedSegment(sh.x + 14 * f * sc, sh.y + 6 * sc, re.jx, re.jy, 11 * sc, 8.5 * sc, hoodieA, ink);
    if (handProp === "briefcase") {
      drawMoneyBriefcase(re.ex, re.ey, sc, t);
    }

    // Crisp Head
    ctx.save();
    ctx.shadowColor = rim;
    ctx.shadowBlur = (darkMode ? 16 : 8) * sc;
    ctx.fillStyle = "#ffffff";
    ctx.strokeStyle = ink;
    ctx.lineWidth = 3.2 * sc;
    ctx.beginPath();
    ctx.arc(head.x, head.y, headR, 0, Math.PI * 2);
    ctx.fill();
    ctx.shadowBlur = 0;
    ctx.stroke();
    ctx.restore();

    // Modern Hair Tuft on crown
    ctx.fillStyle = "#1e293b";
    ctx.beginPath();
    ctx.moveTo(head.x - 16 * sc, head.y - headR * 0.88);
    ctx.quadraticCurveTo(head.x - 2 * sc, head.y - headR * 1.48, head.x + f * 18 * sc, head.y - headR * 1.05);
    ctx.quadraticCurveTo(head.x + f * 4 * sc, head.y - headR * 0.92, head.x - 16 * sc, head.y - headR * 0.88);
    ctx.closePath();
    ctx.fill();

    // Expressive Eye-Tracking + Blink + Stress Bags
    const blink = (t % 3.9) > 3.78 && emotion !== "shocked";
    let gx = f * 3.5 * sc, gy = 0;
    if (lookDx !== null) {
      const ld = Math.max(1, Math.hypot(lookDx, lookDy || 0));
      gx = (lookDx / ld) * 4.5 * sc;
      gy = ((lookDy || 0) / ld) * 2.8 * sc;
    }
    const exL = head.x + f * 3 * sc - 9.5 * sc;
    const exR = head.x + f * 3 * sc + 9.5 * sc;
    const ey = head.y - 2 * sc;

    if (blink) {
      ctx.strokeStyle = ink;
      ctx.lineWidth = 2.6 * sc;
      ctx.lineCap = "round";
      [exL, exR].forEach((ex) => {
        ctx.beginPath();
        ctx.moveTo(ex - 5 * sc, ey);
        ctx.lineTo(ex + 5 * sc, ey);
        ctx.stroke();
      });
    } else {
      const er = emotion === "shocked" ? 7.2 * sc : 5.4 * sc;
      [exL, exR].forEach((ex) => {
        ctx.fillStyle = "#ffffff";
        ctx.strokeStyle = ink;
        ctx.lineWidth = 2 * sc;
        ctx.beginPath();
        ctx.arc(ex, ey, er, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        const pr = emotion === "shocked" ? er * 0.34 : er * 0.52;
        ctx.fillStyle = ink;
        ctx.beginPath();
        ctx.arc(ex + gx * 0.52, ey + gy * 0.52, pr, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = "#ffffff";
        ctx.beginPath();
        ctx.arc(ex + gx * 0.52 - 1.2 * sc, ey + gy * 0.52 - 1.2 * sc, er * 0.18, 0, Math.PI * 2);
        ctx.fill();
      });
      // Tired dark under-eye rings when stressed/shocked
      if (emotion === "anxious" || emotion === "shocked") {
        ctx.strokeStyle = "rgba(100,116,139,0.55)";
        ctx.lineWidth = 2 * sc;
        [exL, exR].forEach((ex) => {
          ctx.beginPath();
          ctx.arc(ex, ey + 2.5 * sc, er * 0.95, 0.18 * Math.PI, 0.82 * Math.PI);
          ctx.stroke();
        });
      }
      // Eyebrows
      ctx.strokeStyle = ink;
      ctx.lineWidth = 2.6 * sc;
      ctx.lineCap = "round";
      if (emotion === "anxious" || emotion === "shocked") {
        ctx.beginPath();
        ctx.moveTo(exL - 6 * sc, ey - 8 * sc); ctx.lineTo(exL + 5 * sc, ey - 13 * sc);
        ctx.moveTo(exR - 5 * sc, ey - 13 * sc); ctx.lineTo(exR + 6 * sc, ey - 8 * sc);
        ctx.stroke();
      } else {
        ctx.beginPath();
        ctx.moveTo(exL - 6 * sc, ey - 10 * sc); ctx.lineTo(exL + 5 * sc, ey - 9 * sc);
        ctx.moveTo(exR - 5 * sc, ey - 9 * sc); ctx.lineTo(exR + 6 * sc, ey - 10 * sc);
        ctx.stroke();
      }
    }

    // Nervous animated sweat drop
    if (emotion === "anxious" || emotion === "shocked") {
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
    ctx.strokeStyle = ink;
    ctx.lineWidth = 2.4 * sc;
    ctx.fillStyle = "#b91c1c";
    if (emotion === "shocked" || vis === "round") {
      ctx.beginPath();
      ctx.ellipse(mx, my + 1 * sc, 5.4 * sc, 7 * sc, 0, 0, Math.PI * 2);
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
    } else if (emotion === "confident" || emotion === "relieved") {
      ctx.beginPath();
      ctx.arc(mx, my - 2 * sc, 7.8 * sc, 0.14 * Math.PI, 0.86 * Math.PI);
      ctx.stroke();
    } else if (emotion === "anxious") {
      ctx.beginPath();
      ctx.moveTo(mx - 7 * sc, my + 3 * sc);
      ctx.quadraticCurveTo(mx, my - 3 * sc, mx + 7 * sc, my + 3 * sc);
      ctx.stroke();
    } else {
      ctx.beginPath();
      ctx.moveTo(mx - 6 * sc, my + 1 * sc);
      ctx.lineTo(mx + 6 * sc, my + 1 * sc);
      ctx.stroke();
    }

    ctx.restore();
    return { head, hip, sh, re };
  }

  function drawSneaker(fx, fy, f, sc, ink) {
    ctx.save();
    ctx.fillStyle = "#ffffff";
    ctx.strokeStyle = ink;
    ctx.lineWidth = 2.2 * sc;
    roundRect(fx - 8 * sc + (f > 0 ? 0 : -12 * sc), fy - 9 * sc, 26 * sc, 11 * sc, 5 * sc);
    ctx.fill(); ctx.stroke();
    ctx.fillStyle = "#f97316";
    ctx.fillRect(fx - 5 * sc + (f > 0 ? 0 : -12 * sc), fy - 3 * sc, 20 * sc, 4 * sc);
    ctx.restore();
  }

  function drawMoneyBriefcase(hx, hy, sc, t) {
    ctx.save();
    const sway = Math.sin(t * 4.2) * 0.06;
    ctx.translate(hx, hy);
    ctx.rotate(sway);
    // Handle
    ctx.strokeStyle = "#334155";
    ctx.lineWidth = 3.5 * sc;
    ctx.beginPath();
    ctx.arc(0, 6 * sc, 10 * sc, Math.PI, 0);
    ctx.stroke();
    // Glowing silver-slate metallic case
    const g = ctx.createLinearGradient(-34 * sc, 8 * sc, 34 * sc, 56 * sc);
    g.addColorStop(0, "#475569");
    g.addColorStop(0.5, "#1e293b");
    g.addColorStop(1, "#0f172a");
    ctx.shadowColor = "rgba(250,204,21,0.45)";
    ctx.shadowBlur = 14 * sc;
    roundRect(-34 * sc, 10 * sc, 68 * sc, 46 * sc, 7 * sc);
    ctx.fillStyle = g;
    ctx.fill();
    ctx.shadowBlur = 0;
    ctx.strokeStyle = "#facc15";
    ctx.lineWidth = 2.4 * sc;
    ctx.stroke();
    // Crisp "1 TỶ" gold emblem on briefcase
    ctx.fillStyle = "#facc15";
    ctx.font = `900 ${Math.round(20 * sc)}px "Segoe UI", sans-serif`;
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText("1 TỶ", 0, 34 * sc);
    ctx.restore();
  }

  // --- 1-Point Perspective Sterile White Chamber Architecture ---
  function drawWhiteChamber(opts = {}) {
    const {
      flicker = 1.0,
      stressTint = 0.0,
      doorOpenRatio = 0.0, // 0 = closed, 1 = fully open with golden sunlight!
      warpAmp = 0.0,
      t = 0,
    } = opts;

    const bx = W * (IS_PORTRAIT ? 0.11 : 0.16);
    const bw = W - bx * 2;
    const by = H * (IS_PORTRAIT ? 0.255 : 0.20);
    const floorLine = H * (IS_PORTRAIT ? 0.625 : 0.74);
    const bh = floorLine - by;

    // Slight psychological wall warp in Scene 4
    const wx = warpAmp * Math.sin(t * 2.8) * 14 * S;

    // Base bright sterile room fill
    const gCeiling = ctx.createLinearGradient(0, 0, 0, by);
    gCeiling.addColorStop(0, "#dbe4ee");
    gCeiling.addColorStop(1, "#f1f5f9");
    ctx.fillStyle = gCeiling;
    ctx.fillRect(0, 0, W, by);

    // Perspective Side Walls (cool clinical gray-blue shading)
    const gLeft = ctx.createLinearGradient(0, 0, bx, 0);
    gLeft.addColorStop(0, "#cbd5e1");
    gLeft.addColorStop(1, "#e8eef5");
    ctx.fillStyle = gLeft;
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.lineTo(bx + wx, by);
    ctx.lineTo(bx - wx, floorLine);
    ctx.lineTo(0, H);
    ctx.closePath();
    ctx.fill();

    const gRight = ctx.createLinearGradient(W, 0, W - bx, 0);
    gRight.addColorStop(0, "#cbd5e1");
    gRight.addColorStop(1, "#e8eef5");
    ctx.fillStyle = gRight;
    ctx.beginPath();
    ctx.moveTo(W, 0);
    ctx.lineTo(W - bx + wx, by);
    ctx.lineTo(W - bx - wx, floorLine);
    ctx.lineTo(W, H);
    ctx.closePath();
    ctx.fill();

    // Perspective Sterile Floor
    const gFloor = ctx.createLinearGradient(0, floorLine, 0, H);
    gFloor.addColorStop(0, "#eef3f8");
    gFloor.addColorStop(0.5, "#dde6f0");
    gFloor.addColorStop(1, "#c4d1df");
    ctx.fillStyle = gFloor;
    ctx.beginPath();
    ctx.moveTo(bx - wx, floorLine);
    ctx.lineTo(W - bx - wx, floorLine);
    ctx.lineTo(W, H);
    ctx.lineTo(0, H);
    ctx.closePath();
    ctx.fill();

    // Crisp perspective tile grid on floor
    ctx.strokeStyle = "rgba(148,163,184,0.34)";
    ctx.lineWidth = 1.6 * S;
    for (let i = 1; i < 6; i++) {
      const fTopX = lerp(bx - wx, W - bx - wx, i / 6);
      const fBotX = lerp(-W * 0.25, W * 1.25, i / 6);
      ctx.beginPath();
      ctx.moveTo(fTopX, floorLine);
      ctx.lineTo(fBotX, H);
      ctx.stroke();
    }
    for (let r = 1; r <= 5; r++) {
      const u = Math.pow(r / 5, 1.45);
      const ry = lerp(floorLine, H, u);
      ctx.beginPath();
      ctx.moveTo(0, ry);
      ctx.lineTo(W, ry);
      ctx.stroke();
    }

    // Back Wall (brightest sterile white surface)
    const gBack = ctx.createRadialGradient(W * 0.5, by + bh * 0.2, 20 * S, W * 0.5, by + bh * 0.5, bw * 0.85);
    gBack.addColorStop(0, "#ffffff");
    gBack.addColorStop(1, "#e8eef5");
    ctx.fillStyle = gBack;
    ctx.beginPath();
    ctx.moveTo(bx + wx, by);
    ctx.lineTo(W - bx + wx, by);
    ctx.lineTo(W - bx - wx, floorLine);
    ctx.lineTo(bx - wx, floorLine);
    ctx.closePath();
    ctx.fill();

    // Architectural room corner seams
    ctx.strokeStyle = "rgba(148,163,184,0.62)";
    ctx.lineWidth = 2.4 * S;
    ctx.beginPath();
    ctx.moveTo(0, 0); ctx.lineTo(bx + wx, by);
    ctx.moveTo(W, 0); ctx.lineTo(W - bx + wx, by);
    ctx.moveTo(0, H); ctx.lineTo(bx - wx, floorLine);
    ctx.moveTo(W, H); ctx.lineTo(W - bx - wx, floorLine);
    ctx.moveTo(bx + wx, by); ctx.lineTo(W - bx + wx, by);
    ctx.lineTo(W - bx - wx, floorLine); ctx.lineTo(bx - wx, floorLine);
    ctx.closePath();
    ctx.stroke();

    // Overhead Recessed Fluorescent Ceiling Panel + Soft Cone
    ctx.save();
    ctx.globalAlpha = clamp(flicker, 0.35, 1.0);
    const lx0 = W * 0.32, lx1 = W * 0.68;
    const ly0 = by - 58 * S, ly1 = by - 22 * S;
    ctx.fillStyle = "#ffffff";
    ctx.shadowColor = "rgba(255,255,255,0.95)";
    ctx.shadowBlur = 26 * S;
    ctx.beginPath();
    ctx.moveTo(lx0 - 26 * S, ly0);
    ctx.lineTo(lx1 + 26 * S, ly0);
    ctx.lineTo(lx1, ly1);
    ctx.lineTo(lx0, ly1);
    ctx.closePath();
    ctx.fill();
    ctx.shadowBlur = 0;

    // Soft downward light wash
    const cone = ctx.createLinearGradient(0, ly1, 0, floorLine + 140 * S);
    cone.addColorStop(0, "rgba(255,255,255,0.35)");
    cone.addColorStop(1, "rgba(255,255,255,0)");
    ctx.fillStyle = cone;
    ctx.beginPath();
    ctx.moveTo(lx0, ly1);
    ctx.lineTo(lx1, ly1);
    ctx.lineTo(W - bx * 0.6, floorLine + 120 * S);
    ctx.lineTo(bx * 0.6, floorLine + 120 * S);
    ctx.closePath();
    ctx.fill();
    ctx.restore();

    // Heavy Hydraulic Blast Door Frame on Back Wall (when openRatio >= 0)
    if (doorOpenRatio !== null) {
      const dw = (IS_PORTRAIT ? 280 : 210) * S;
      const dh = (IS_PORTRAIT ? 340 : 250) * S;
      const dx = W * 0.5 - dw / 2;
      const dy = floorLine - dh;

      // Doorway interior (warm sunlit outdoors when opening!)
      const gOut = ctx.createLinearGradient(W * 0.5, dy, W * 0.5, floorLine);
      gOut.addColorStop(0, "#fef3c7");
      gOut.addColorStop(0.5, "#fcd34d");
      gOut.addColorStop(1, "#f59e0b");
      ctx.fillStyle = doorOpenRatio > 0.02 ? gOut : "#0f172a";
      ctx.fillRect(dx, dy, dw, dh);

      // Sliding dual steel door leaves
      ctx.save();
      ctx.beginPath();
      ctx.rect(dx, dy, dw, dh);
      ctx.clip();
      const slide = (dw / 2) * clamp(doorOpenRatio);
      const gSteel = ctx.createLinearGradient(dx, dy, dx + dw, dy + dh);
      gSteel.addColorStop(0, "#cbd5e1");
      gSteel.addColorStop(0.5, "#94a3b8");
      gSteel.addColorStop(1, "#64748b");
      ctx.fillStyle = gSteel;
      ctx.strokeStyle = "#334155";
      ctx.lineWidth = 3 * S;
      // Left leaf
      ctx.fillRect(dx - slide, dy, dw / 2, dh);
      ctx.strokeRect(dx - slide, dy, dw / 2, dh);
      // Right leaf
      ctx.fillRect(dx + dw / 2 + slide, dy, dw / 2, dh);
      ctx.strokeRect(dx + dw / 2 + slide, dy, dw / 2, dh);
      // Hazard center seam stripe
      ctx.fillStyle = "#475569";
      ctx.fillRect(dx + dw / 2 - slide - 10 * S, dy + dh * 0.42, 8 * S, dh * 0.16);
      ctx.fillRect(dx + dw / 2 + slide + 2 * S, dy + dh * 0.42, 8 * S, dh * 0.16);
      ctx.restore();

      // Heavy outer frame + LED Lock status beacon
      ctx.strokeStyle = "#334155";
      ctx.lineWidth = 6 * S;
      ctx.strokeRect(dx, dy, dw, dh);
      const locked = doorOpenRatio < 0.08;
      ctx.save();
      ctx.fillStyle = locked ? "#ef4444" : "#22c55e";
      ctx.shadowColor = locked ? "rgba(239,68,68,0.85)" : "rgba(34,197,94,0.85)";
      ctx.shadowBlur = 14 * S;
      roundRect(W * 0.5 - 48 * S, dy - 26 * S, 96 * S, 18 * S, 9 * S);
      ctx.fill();
      ctx.restore();

      // Golden volumetric sunlight shaft pouring across floor when door opens!
      if (doorOpenRatio > 0.05) {
        ctx.save();
        ctx.globalCompositeOperation = "lighter";
        const gRay = ctx.createLinearGradient(W * 0.5, dy, W * 0.5, H * 0.92);
        gRay.addColorStop(0, `rgba(254,240,138,${0.48 * doorOpenRatio})`);
        gRay.addColorStop(0.6, `rgba(251,191,36,${0.18 * doorOpenRatio})`);
        gRay.addColorStop(1, "rgba(251,191,36,0)");
        ctx.fillStyle = gRay;
        ctx.beginPath();
        ctx.moveTo(W * 0.5 - slide, dy);
        ctx.lineTo(W * 0.5 + slide, dy);
        ctx.lineTo(W * 0.5 + slide * 3.1, H * 0.95);
        ctx.lineTo(W * 0.5 - slide * 3.1, H * 0.95);
        ctx.closePath();
        ctx.fill();
        ctx.restore();
      }
    }

    // Subtle psychological claustrophobia vignette as sanity drops
    if (stressTint > 0.01) {
      const vig = ctx.createRadialGradient(W * 0.5, H * 0.52, W * 0.18, W * 0.5, H * 0.52, W * 0.78);
      vig.addColorStop(0, "rgba(0,0,0,0)");
      vig.addColorStop(1, `rgba(127,29,29,${stressTint * 0.36})`);
      ctx.fillStyle = vig;
      ctx.fillRect(0, 0, W, H);
    }

    return { bx, bw, by, bh, floorLine };
  }

  // --- Clean Telemetry Widgets (Mounted smoothly on Back Wall!) ---
  function drawDigitalWallClock(cx, cy, label, timeStr, accent = "#ef4444") {
    const cw = 360 * S, ch = 112 * S;
    ctx.save();
    ctx.shadowColor = "rgba(15,23,42,0.18)";
    ctx.shadowBlur = 18 * S;
    roundRect(cx - cw / 2, cy - ch / 2, cw, ch, 16 * S);
    ctx.fillStyle = "#0f172a";
    ctx.fill();
    ctx.shadowBlur = 0;
    ctx.strokeStyle = accent;
    ctx.lineWidth = 3 * S;
    ctx.stroke();

    ctx.fillStyle = "#94a3b8";
    ctx.font = `700 ${Math.round(18 * S)}px "Segoe UI", sans-serif`;
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(label, cx, cy - 30 * S);

    ctx.save();
    ctx.shadowColor = accent;
    ctx.shadowBlur = 16 * S;
    ctx.fillStyle = accent;
    ctx.font = `900 ${Math.round(52 * S)}px "Consolas", monospace`;
    ctx.fillText(timeStr, cx, cy + 16 * S);
    ctx.restore();
    ctx.restore();
  }

  function drawSanityBar(cx, cy, pct, width = 380 * S) {
    const col = pct > 65 ? "#10b981" : pct > 35 ? "#f59e0b" : "#ef4444";
    const h = 44 * S;
    ctx.save();
    roundRect(cx - width / 2, cy - h / 2, width, h, 12 * S);
    ctx.fillStyle = "#0f172a";
    ctx.fill();
    ctx.strokeStyle = "rgba(148,163,184,0.45)";
    ctx.lineWidth = 2 * S;
    ctx.stroke();

    // Inner fill bar
    const pad = 6 * S;
    const innerW = (width - pad * 2) * clamp(pct / 100);
    roundRect(cx - width / 2 + pad, cy - h / 2 + pad, Math.max(14 * S, innerW), h - pad * 2, 8 * S);
    ctx.fillStyle = col;
    ctx.fill();

    ctx.fillStyle = "#ffffff";
    ctx.font = `800 ${Math.round(20 * S)}px "Segoe UI", sans-serif`;
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(`ĐỘ TỈNH TÁO (SANITY): ${Math.round(pct)}%`, cx, cy + 1 * S);
    ctx.restore();
  }

  function drawAnalogClock(cx, cy, r, hourAngle, minAngle, accent) {
    ctx.save();
    ctx.fillStyle = "#0f172a";
    ctx.strokeStyle = accent;
    ctx.lineWidth = 3.5 * S;
    ctx.beginPath();
    ctx.arc(cx, cy, r, 0, Math.PI * 2);
    ctx.fill(); ctx.stroke();

    // 12 tick marks
    ctx.strokeStyle = "rgba(226,232,240,0.45)";
    ctx.lineWidth = 2 * S;
    for (let i = 0; i < 12; i++) {
      const a = (i * Math.PI) / 6;
      ctx.beginPath();
      ctx.moveTo(cx + Math.cos(a) * r * 0.78, cy + Math.sin(a) * r * 0.78);
      ctx.lineTo(cx + Math.cos(a) * r * 0.90, cy + Math.sin(a) * r * 0.90);
      ctx.stroke();
    }
    // Hour hand
    ctx.strokeStyle = "#ffffff";
    ctx.lineWidth = 4 * S;
    ctx.lineCap = "round";
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.lineTo(cx + Math.cos(hourAngle) * r * 0.48, cy + Math.sin(hourAngle) * r * 0.48);
    ctx.stroke();
    // Minute hand
    ctx.strokeStyle = accent;
    ctx.lineWidth = 3 * S;
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.lineTo(cx + Math.cos(minAngle) * r * 0.72, cy + Math.sin(minAngle) * r * 0.72);
    ctx.stroke();
    ctx.fillStyle = accent;
    ctx.beginPath(); ctx.arc(cx, cy, 4.5 * S, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  }

  // --- 6 Distinct Non-History 60 FPS Scenes ---
  function renderScene1(t, dur, speech, isCover = false) {
    const u = easeInOutSine(clamp(t / Math.max(0.5, dur)));
    // Heavy steel door slams smoothly shut over the first 1.5s!
    const doorOpen = isCover ? 0.32 : clamp(1.0 - easeOutQuart(clamp(t / 1.45)), 0, 1);
    const room = drawWhiteChamber({ doorOpenRatio: doorOpen, t });

    // Glowing giant wall countdown timer above the blast door
    const secLeft = isCover ? 72 * 3600 : Math.max(0, Math.floor(72 * 3600 - t));
    const hh = String(Math.floor(secLeft / 3600)).padStart(2, "0");
    const mm = String(Math.floor((secLeft % 3600) / 60)).padStart(2, "0");
    const ss = String(secLeft % 60).padStart(2, "0");
    drawDigitalWallClock(W * 0.5, room.by + 88 * S, "THỜI GIAN CÒN LẠI", `${hh}:${mm}:${ss}`, "#ef4444");

    // Floating warning badge pops in at t=2.8s
    if (!isCover && t > 2.4) {
      const sp = springStep(t - 2.4, 180, 16);
      ctx.save();
      ctx.translate(W * 0.5, room.by + 195 * S);
      ctx.scale(sp, sp);
      roundRect(-195 * S, -26 * S, 390 * S, 52 * S, 26 * S);
      ctx.fillStyle = "rgba(220,38,38,0.92)";
      ctx.fill();
      ctx.fillStyle = "#ffffff";
      ctx.font = `800 ${Math.round(23 * S)}px "Segoe UI", sans-serif`;
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText("⚠ 90% BỎ CUỘC TRƯỚC 24 GIỜ", 0, 1 * S);
      ctx.restore();
    }

    // Modern orange-hoodie protagonist walks confidently to center carrying 1 TỶ briefcase!
    const charX = isCover ? W * 0.50 : lerp(W * 0.30, W * 0.52, easeOutCubic(clamp(t / 2.2)));
    const charY = room.floorLine + (IS_PORTRAIT ? 60 : 38) * S;
    drawModernStickman({
      x: charX,
      y: charY,
      scale: S * 1.06,
      facing: 1,
      action: isCover ? "idle" : t < 2.2 ? "walk_confident" : "idle",
      t,
      speech,
      speaking: !isCover,
      emotion: "confident",
      handProp: "briefcase",
      lookDx: 180,
      lookDy: -30,
    });
  }

  function renderScene2(t, dur, speech) {
    const room = drawWhiteChamber({ doorOpenRatio: null, t });
    const wallCx = W * 0.5;

    // Clean sleek 3-Rule Cards popping sequentially on the bright white wall!
    drawSanityBar(wallCx, room.by + 64 * S, lerp(100, 95, clamp(t / dur)), 440 * S);

    const rules = [
      { label: "KHÔNG ĐIỆN THOẠI", sub: "Cắt 100% kết nối", delay: 0.4 },
      { label: "KHÔNG ĐỒNG HỒ", sub: "Không biết sáng tối", delay: 1.5 },
      { label: "KHÔNG BÓNG TỐI", sub: "Đèn trắng sáng 24/24", delay: 2.6 },
    ];
    const cardW = (IS_PORTRAIT ? 225 : 210) * S;
    const cardH = (IS_PORTRAIT ? 168 : 138) * S;
    const gap = 22 * S;
    const startX = wallCx - (cardW * 3 + gap * 2) / 2;
    const cardY = room.by + 128 * S;

    rules.forEach((r, idx) => {
      const sp = springStep(t - r.delay, 190, 17);
      if (sp <= 0.01) return;
      const cx = startX + idx * (cardW + gap) + cardW / 2;
      const cy = cardY + cardH / 2;
      ctx.save();
      ctx.translate(cx, cy);
      ctx.scale(sp, sp);
      ctx.shadowColor = "rgba(15,23,42,0.14)";
      ctx.shadowBlur = 16 * S;
      roundRect(-cardW / 2, -cardH / 2, cardW, cardH, 16 * S);
      ctx.fillStyle = "#0f172a";
      ctx.fill();
      ctx.shadowBlur = 0;
      ctx.strokeStyle = "#ef4444";
      ctx.lineWidth = 2.6 * S;
      ctx.stroke();

      // Big red prohibition circle + slash
      ctx.strokeStyle = "#ef4444";
      ctx.lineWidth = 4 * S;
      ctx.beginPath(); ctx.arc(0, -34 * S, 24 * S, 0, Math.PI * 2); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(-16 * S, -50 * S); ctx.lineTo(16 * S, -18 * S); ctx.stroke();

      ctx.fillStyle = "#ffffff";
      ctx.font = `800 ${Math.round(18 * S)}px "Segoe UI", sans-serif`;
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(r.label, 0, 18 * S);
      ctx.fillStyle = "#94a3b8";
      ctx.font = `600 ${Math.round(15 * S)}px "Segoe UI", sans-serif`;
      ctx.fillText(r.sub, 0, 46 * S);
      ctx.restore();
    });

    // Protagonist lounging/stretching smugly on white floor!
    const charX = W * 0.5 + Math.sin(t * 1.1) * 35 * S;
    const charY = room.floorLine + (IS_PORTRAIT ? 60 : 38) * S;
    drawModernStickman({
      x: charX,
      y: charY,
      scale: S * 1.06,
      facing: 1,
      action: "stretch_relax",
      t,
      speech,
      speaking: true,
      emotion: "confident",
    });
  }

  function renderScene3(t, dur, speech) {
    // Subtle clinical fluorescent flicker
    const flicker = 0.90 + 0.10 * Math.sin(t * 28) * Math.sin(t * 5.3);
    const u = clamp(t / Math.max(0.5, dur));
    const room = drawWhiteChamber({ doorOpenRatio: null, flicker, stressTint: lerp(0.05, 0.28, u), t });

    // Split Wall Panel: PERCEIVED TIME (3 DAYS!) vs REAL TIME (ONLY 24H!)
    const panelY = room.by + 135 * S;
    const leftX = W * 0.31;
    const rightX = W * 0.69;
    const boxW = 335 * S, boxH = 225 * S;

    // Left Card: Mind's warped fast-spinning clock
    ctx.save();
    roundRect(leftX - boxW / 2, panelY - boxH / 2, boxW, boxH, 18 * S);
    ctx.fillStyle = "rgba(15,23,42,0.92)";
    ctx.fill();
    ctx.strokeStyle = "#f97316";
    ctx.lineWidth = 3 * S;
    ctx.stroke();
    ctx.fillStyle = "#fb923c";
    ctx.font = `800 ${Math.round(20 * S)}px "Segoe UI", sans-serif`;
    ctx.textAlign = "center";
    ctx.fillText("CẢM NHẬN TRONG NÃO", leftX, panelY - 82 * S);
    drawAnalogClock(leftX, panelY - 6 * S, 52 * S, t * 2.2, t * 14.0, "#f97316");
    ctx.fillStyle = "#ffffff";
    ctx.font = `900 ${Math.round(24 * S)}px "Segoe UI", sans-serif`;
    ctx.fillText("72 GIỜ (3 NGÀY?!)", leftX, panelY + 80 * S);
    ctx.restore();

    // Right Card: Cold external real clock ticking painfully slow
    ctx.save();
    roundRect(rightX - boxW / 2, panelY - boxH / 2, boxW, boxH, 18 * S);
    ctx.fillStyle = "rgba(15,23,42,0.92)";
    ctx.fill();
    ctx.strokeStyle = "#38bdf8";
    ctx.lineWidth = 3 * S;
    ctx.stroke();
    ctx.fillStyle = "#7dd3fc";
    ctx.font = `800 ${Math.round(20 * S)}px "Segoe UI", sans-serif`;
    ctx.textAlign = "center";
    ctx.fillText("THỜI GIAN THỰC TẾ", rightX, panelY - 82 * S);
    drawAnalogClock(rightX, panelY - 6 * S, 52 * S, -Math.PI / 2 + t * 0.04, -Math.PI / 2 + t * 0.22, "#38bdf8");
    ctx.fillStyle = "#ffffff";
    ctx.font = `900 ${Math.round(24 * S)}px "Segoe UI", sans-serif`;
    ctx.fillText("24 GIỜ (1 NGÀY)", rightX, panelY + 80 * S);
    ctx.restore();

    // Draining Amber Sanity Bar below the clocks
    drawSanityBar(W * 0.5, panelY + 150 * S, lerp(78, 52, u), 440 * S);

    // Protagonist pacing anxiously left-right then sitting curled hugging knees!
    const charY = room.floorLine + (IS_PORTRAIT ? 60 : 38) * S;
    const pacing = t < dur * 0.55;
    const pacePhase = Math.sin(t * 2.1);
    const charX = pacing ? W * 0.5 + pacePhase * 150 * S : W * 0.5;
    const facing = pacing ? (Math.cos(t * 2.1) >= 0 ? 1 : -1) : 1;

    const rig = drawModernStickman({
      x: charX,
      y: charY,
      scale: S * 1.04,
      facing,
      action: pacing ? "pace_anxious" : "hug_knees",
      t,
      speech,
      speaking: true,
      emotion: "anxious",
    });

    // Floating translucent "?" thought bubbles drifting above head
    for (let i = 0; i < 4; i++) {
      const age = (t * 0.55 + i * 0.25) % 1.0;
      const qx = rig.head.x + Math.sin(t * 3 + i * 2) * 44 * S;
      const qy = rig.head.y - 36 * S - age * 82 * S;
      ctx.fillStyle = `rgba(234,88,12,${(1 - age) * 0.8})`;
      ctx.font = `900 ${Math.round((24 + (i % 2) * 10) * S)}px "Segoe UI", sans-serif`;
      ctx.textAlign = "center";
      ctx.fillText("?", qx, qy);
    }
  }

  function renderScene4(t, dur, speech) {
    const u = clamp(t / Math.max(0.5, dur));
    const room = drawWhiteChamber({
      doorOpenRatio: null,
      flicker: 0.85 + 0.15 * Math.sin(t * 19),
      stressTint: lerp(0.32, 0.72, u),
      warpAmp: 0.85,
      t,
    });

    // Live Scrolling 60 FPS Red ECG Heartbeat Monitor (132 BPM!) on top of back wall
    const ecgX = W * 0.5 - 320 * S;
    const ecgY = room.by + 36 * S;
    const ecgW = 640 * S;
    const ecgH = 128 * S;
    ctx.save();
    roundRect(ecgX, ecgY, ecgW, ecgH, 16 * S);
    ctx.fillStyle = "rgba(15,23,42,0.94)";
    ctx.fill();
    ctx.strokeStyle = "#ef4444";
    ctx.lineWidth = 3 * S;
    ctx.stroke();

    // Live BPM text right side
    ctx.fillStyle = "#ef4444";
    ctx.font = `900 ${Math.round(38 * S)}px "Consolas", monospace`;
    ctx.textAlign = "right";
    ctx.textBaseline = "middle";
    const bpm = Math.round(lerp(116, 134, u) + Math.sin(t * 6) * 2);
    ctx.fillText(`${bpm} BPM`, ecgX + ecgW - 22 * S, ecgY + ecgH * 0.42);
    ctx.fillStyle = "#fca5a5";
    ctx.font = `700 ${Math.round(16 * S)}px "Segoe UI", sans-serif`;
    ctx.fillText("NHỊP TIM BÁO ĐỘNG", ecgX + ecgW - 22 * S, ecgY + ecgH * 0.76);

    // Smooth scrolling ECG trace on left 68% of monitor
    const traceW = ecgW * 0.65;
    const midY = ecgY + ecgH * 0.54;
    ctx.save();
    ctx.beginPath();
    ctx.rect(ecgX + 16 * S, ecgY + 12 * S, traceW, ecgH - 24 * S);
    ctx.clip();
    ctx.strokeStyle = "#ef4444";
    ctx.shadowColor = "#ef4444";
    ctx.shadowBlur = 10 * S;
    ctx.lineWidth = 3.2 * S;
    ctx.beginPath();
    for (let px = 0; px <= traceW; px += 4 * S) {
      const ph = ((px / (135 * S)) - t * 2.2) % 1.0;
      const pNorm = ph < 0 ? ph + 1 : ph;
      let yOff = 0;
      if (pNorm > 0.10 && pNorm < 0.16) yOff = -8 * S * Math.sin(((pNorm - 0.10) / 0.06) * Math.PI);
      else if (pNorm > 0.22 && pNorm < 0.26) yOff = 12 * S;
      else if (pNorm >= 0.26 && pNorm < 0.31) yOff = -44 * S * Math.sin(((pNorm - 0.26) / 0.05) * Math.PI);
      else if (pNorm >= 0.31 && pNorm < 0.35) yOff = 16 * S;
      else if (pNorm > 0.44 && pNorm < 0.56) yOff = -12 * S * Math.sin(((pNorm - 0.44) / 0.12) * Math.PI);
      const vx = ecgX + 16 * S + px;
      const vy = midY + yOff;
      if (px === 0) ctx.moveTo(vx, vy);
      else ctx.lineTo(vx, vy);
    }
    ctx.stroke();
    ctx.restore();
    ctx.restore();

    // Critical Red Sanity Bar
    drawSanityBar(W * 0.5, ecgY + ecgH + 42 * S, lerp(48, 21, u), 440 * S);

    // Expanding Heartbeat Ripples on the white back wall
    for (let r = 0; r < 3; r++) {
      const age = (t * 1.1 + r * 0.33) % 1.0;
      ctx.strokeStyle = `rgba(239,68,68,${(1 - age) * 0.35})`;
      ctx.lineWidth = 3 * S;
      ctx.beginPath();
      ctx.arc(W * 0.5, room.floorLine - 110 * S, (60 + age * 360) * S, 0, Math.PI * 2);
      ctx.stroke();
    }

    const charY = room.floorLine + (IS_PORTRAIT ? 60 : 38) * S;

    // DETACHED TALKING SHADOW on the right back wall leaning in & whispering!
    const shadX = lerp(W * 0.50, W * 0.68, easeOutCubic(clamp(t / 1.8)));
    const shadRig = drawModernStickman({
      x: shadX,
      y: room.floorLine - 8 * S,
      scale: S * 1.16,
      facing: -1,
      action: "shadow_whisper",
      t,
      shadowOnly: true,
    });

    // Wavy translucent whisper sound arcs traveling from shadow mouth to protagonist!
    for (let w = 0; w < 3; w++) {
      const age = (t * 1.3 + w * 0.33) % 1.0;
      const wx = lerp(shadRig.head.x - 32 * S, W * 0.36 + 34 * S, age);
      const wy = shadRig.head.y + 10 * S + Math.sin(age * 10) * 10 * S;
      ctx.strokeStyle = `rgba(15,23,42,${(1 - age) * 0.55})`;
      ctx.lineWidth = 3 * S;
      ctx.beginPath();
      ctx.arc(wx, wy, (14 + age * 26) * S, Math.PI * 0.72, Math.PI * 1.28);
      ctx.stroke();
    }

    // Protagonist recoiling on left covering his ears in shock!
    drawModernStickman({
      x: lerp(W * 0.45, W * 0.34, easeOutCubic(clamp(t / 1.5))),
      y: charY,
      scale: S * 1.04,
      facing: 1,
      action: "cover_ears",
      t,
      speech,
      speaking: true,
      emotion: "shocked",
      lookDx: 260,
      lookDy: -30,
    });
  }

  function renderScene5(t, dur, speech, silenceLead) {
    const inSilence = silenceLead >= 0.15 && t < silenceLead;
    const tPost = Math.max(0, t - silenceLead);
    const uPost = easeOutCubic(clamp(tPost / Math.max(0.5, dur - silenceLead)));

    // --- 0.42s DEAD SILENCE BLACKOUT SPOTLIGHT TENSION ---
    if (inSilence) {
      ctx.fillStyle = "#04070f";
      ctx.fillRect(0, 0, W, H);
      const spot = ctx.createRadialGradient(W * 0.5, H * 0.56, 20 * S, W * 0.5, H * 0.56, 360 * S);
      spot.addColorStop(0, "rgba(226,232,240,0.34)");
      spot.addColorStop(0.55, "rgba(148,163,184,0.10)");
      spot.addColorStop(1, "rgba(4,7,15,0)");
      ctx.fillStyle = spot;
      ctx.fillRect(0, 0, W, H);

      drawModernStickman({
        x: W * 0.5,
        y: H * (IS_PORTRAIT ? 0.655 : 0.77),
        scale: S * 1.08,
        facing: 1,
        action: "cover_ears",
        t,
        emotion: "shocked",
        darkMode: true,
      });
      return;
    }

    // --- PAYOFF HIT: Damped camera shock + Kurzgesagt Neural X-Ray Cutaway! ---
    let sx = 0, sy = 0;
    if (tPost < 0.72) {
      const dec = 1 - tPost / 0.72;
      sx = Math.sin(tPost * 56) * 13 * dec * S;
      sy = Math.cos(tPost * 46) * 9 * dec * S;
    }

    ctx.save();
    const zoom = lerp(1.0, 1.07, easeOutCubic(clamp(tPost / 2.2)));
    ctx.translate(W * 0.5 + sx, H * 0.5 + sy);
    ctx.scale(zoom, zoom);
    ctx.translate(-W * 0.5, -H * 0.5);

    // Deep scientific midnight-navy backdrop with subtle grid
    const gBg = ctx.createRadialGradient(W * 0.5, H * 0.42, 30 * S, W * 0.5, H * 0.46, W * 0.85);
    gBg.addColorStop(0, "#112240");
    gBg.addColorStop(0.6, "#091326");
    gBg.addColorStop(1, "#04070f");
    ctx.fillStyle = gBg;
    ctx.fillRect(-100, -100, W + 200, H + 200);

    ctx.strokeStyle = "rgba(56,189,248,0.08)";
    ctx.lineWidth = 1.2 * S;
    for (let gx = 0; gx < W; gx += 48 * S) {
      ctx.beginPath(); ctx.moveTo(gx, 0); ctx.lineTo(gx, H); ctx.stroke();
    }
    for (let gy = 0; gy < H; gy += 48 * S) {
      ctx.beginPath(); ctx.moveTo(0, gy); ctx.lineTo(W, gy); ctx.stroke();
    }

    // Giant Glowing Translucent Brain Neural Network Cutaway (y = 480..860)
    const bx = W * 0.5;
    const by = H * (IS_PORTRAIT ? 0.375 : 0.42);
    const br = (IS_PORTRAIT ? 175 : 132) * S;

    // Outer translucent X-ray head ring
    ctx.save();
    ctx.shadowColor = "rgba(56,189,248,0.55)";
    ctx.shadowBlur = 28 * S;
    ctx.strokeStyle = "rgba(56,189,248,0.75)";
    ctx.lineWidth = 4 * S;
    ctx.fillStyle = "rgba(14,165,233,0.10)";
    ctx.beginPath();
    ctx.arc(bx, by, br, 0, Math.PI * 2);
    ctx.fill(); ctx.stroke();
    ctx.restore();

    // 12 Neural Nodes + Synaptic Axons with traveling glowing electric impulses!
    const nodes = [
      [-0.55, -0.25], [-0.20, -0.58], [0.22, -0.55], [0.58, -0.22],
      [-0.62, 0.18], [-0.24, -0.08], [0.24, -0.06], [0.60, 0.22],
      [-0.36, 0.50], [0.02, 0.32], [0.38, 0.48], [0.0, -0.28],
    ].map(([nx, ny]) => ({ x: bx + nx * br, y: by + ny * br }));

    const edges = [
      [0, 1], [1, 2], [2, 3], [0, 4], [0, 5], [1, 11], [2, 11], [3, 6], [3, 7],
      [4, 5], [5, 6], [6, 7], [4, 8], [5, 9], [6, 9], [7, 10], [8, 9], [9, 10], [11, 5], [11, 6],
    ];

    edges.forEach(([a, b], idx) => {
      const na = nodes[a], nb = nodes[b];
      ctx.strokeStyle = "rgba(56,189,248,0.34)";
      ctx.lineWidth = 2.4 * S;
      ctx.beginPath(); ctx.moveTo(na.x, na.y); ctx.lineTo(nb.x, nb.y); ctx.stroke();

      // Traveling bright gold-cyan electric signal spark along every axon!
      const p = (tPost * 1.45 + idx * 0.19) % 1.0;
      const px = lerp(na.x, nb.x, p);
      const py = lerp(na.y, nb.y, p);
      ctx.fillStyle = idx % 2 === 0 ? "#fde047" : "#38bdf8";
      ctx.beginPath(); ctx.arc(px, py, 5 * S, 0, Math.PI * 2); ctx.fill();
    });

    nodes.forEach((nd, idx) => {
      const glowR = (7 + Math.sin(tPost * 8 + idx) * 2.5) * S;
      ctx.fillStyle = idx % 3 === 0 ? "#f97316" : "#7dd3fc";
      ctx.beginPath(); ctx.arc(nd.x, nd.y, glowR, 0, Math.PI * 2); ctx.fill();
    });

    // Live "NÃO TỰ KHUẾCH ĐẠI TÍN HIỆU: 100% -> 400%" Gain Bar right beneath X-ray!
    const gainPct = Math.round(lerp(100, 400, easeOutCubic(clamp(tPost / 3.0))));
    const gBarW = 540 * S, gBarH = 44 * S;
    const gBarY = by + br + 36 * S;
    roundRect(bx - gBarW / 2, gBarY, gBarW, gBarH, 12 * S);
    ctx.fillStyle = "rgba(15,23,42,0.92)";
    ctx.fill();
    ctx.strokeStyle = "#f97316";
    ctx.lineWidth = 2.5 * S;
    ctx.stroke();

    const fillRatio = clamp((gainPct - 80) / 320);
    const gFill = ctx.createLinearGradient(bx - gBarW / 2, gBarY, bx + gBarW / 2, gBarY);
    gFill.addColorStop(0, "#38bdf8");
    gFill.addColorStop(0.5, "#f59e0b");
    gFill.addColorStop(1, "#ef4444");
    roundRect(bx - gBarW / 2 + 5 * S, gBarY + 5 * S, (gBarW - 10 * S) * fillRatio, gBarH - 10 * S, 8 * S);
    ctx.fillStyle = gFill;
    ctx.fill();

    ctx.fillStyle = "#ffffff";
    ctx.font = `800 ${Math.round(20 * S)}px "Segoe UI", sans-serif`;
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(`KHUẾCH ĐẠI THẦN KINH: ${gainPct}% (ẢO GIÁC)`, bx, gBarY + gBarH / 2 + 1 * S);

    // Protagonist in foreground having sudden realization/shock!
    drawModernStickman({
      x: W * 0.5,
      y: H * (IS_PORTRAIT ? 0.665 : 0.78),
      scale: S * 1.0,
      facing: 1,
      action: "shock_epiphany",
      t: tPost,
      speech,
      speaking: true,
      emotion: "shocked",
      darkMode: true,
    });

    ctx.restore();

    // Bright cyan-white shock flash at tPost = 0
    if (tPost < 0.30) {
      ctx.fillStyle = `rgba(186,230,253,${(1 - tPost / 0.30) * 0.58})`;
      ctx.fillRect(0, 0, W, H);
    }
  }

  function renderScene6(t, dur, speech) {
    // Heavy blast door slides gracefully OPEN revealing warm golden daylight!
    const doorOpen = easeOutCubic(clamp(t / 1.8));
    const room = drawWhiteChamber({ doorOpenRatio: doorOpen, t });

    // 2 Interactive Poll Option Badges bobbing smoothly on left & right of open doorway!
    const bob1 = Math.sin(t * 3.0) * 6 * S;
    const bob2 = Math.sin(t * 3.0 + Math.PI) * 6 * S;
    const sp1 = springStep(t - 0.5, 180, 16);
    const sp2 = springStep(t - 0.9, 180, 16);

    function drawPollCard(cx, cy, sp, num, title, sub, borderCol, badgeCol) {
      if (sp <= 0.01) return;
      const cw = 325 * S, ch = 122 * S;
      ctx.save();
      ctx.translate(cx, cy);
      ctx.scale(sp, sp);
      ctx.shadowColor = "rgba(15,23,42,0.22)";
      ctx.shadowBlur = 18 * S;
      roundRect(-cw / 2, -ch / 2, cw, ch, 18 * S);
      ctx.fillStyle = "rgba(15,23,42,0.92)";
      ctx.fill();
      ctx.shadowBlur = 0;
      ctx.strokeStyle = borderCol;
      ctx.lineWidth = 3.2 * S;
      ctx.stroke();

      // Number circle
      ctx.fillStyle = badgeCol;
      ctx.beginPath(); ctx.arc(-cw / 2 + 44 * S, 0, 26 * S, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = "#0f172a";
      ctx.font = `900 ${Math.round(30 * S)}px "Segoe UI", sans-serif`;
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(num, -cw / 2 + 44 * S, 2 * S);

      ctx.textAlign = "left";
      ctx.fillStyle = "#ffffff";
      ctx.font = `800 ${Math.round(23 * S)}px "Segoe UI", sans-serif`;
      ctx.fillText(title, -cw / 2 + 86 * S, -14 * S);
      ctx.fillStyle = borderCol;
      ctx.font = `700 ${Math.round(18 * S)}px "Segoe UI", sans-serif`;
      ctx.fillText(sub, -cw / 2 + 86 * S, 20 * S);
      ctx.restore();
    }

    const cardY = room.by + 88 * S;
    drawPollCard(W * 0.30, cardY + bob1, sp1, "1", "TRỤ ĐỦ 72 GIỜ", "Tự tin lấy 1 tỷ!", "#facc15", "#facc15");
    drawPollCard(W * 0.70, cardY + bob2, sp2, "2", "BỎ TRƯỚC 12 GIỜ", "Quá áp lực tâm lý!", "#38bdf8", "#38bdf8");

    // Floating warm golden sunlight dust particles
    for (let i = 0; i < 24; i++) {
      const dx = W * 0.25 + ((i * 89 + Math.sin(t * 1.4 + i) * 32) % (W * 0.5));
      const dy = H - ((i * 103 + t * (44 + (i % 3) * 16)) % H);
      ctx.fillStyle = `rgba(253,224,71,${0.48 * doorOpen})`;
      ctx.beginPath(); ctx.arc(dx, dy, (2 + (i % 3)) * S, 0, Math.PI * 2); ctx.fill();
    }

    // Protagonist stepping forward shielding eyes from warm sunlight & smiling relieved!
    const charX = lerp(W * 0.44, W * 0.50, easeOutCubic(clamp(t / 1.5)));
    const charY = room.floorLine + (IS_PORTRAIT ? 60 : 38) * S;
    drawModernStickman({
      x: charX,
      y: charY,
      scale: S * 1.08,
      facing: 1,
      action: "shield_sunlight",
      t,
      speech,
      speaking: true,
      emotion: "relieved",
      handProp: "briefcase",
    });
  }

  // --- Safe-Zone Editorial HUD & WordBoundary Karaoke Captions ---
  function drawHUD(scene, tLocal, tGlobal, speech, silenceLead) {
    const isDark = scene.background === "neural_xray_dark";
    const textCx = W * (IS_PORTRAIT ? 0.48 : 0.50);
    const maxTextW = W * (IS_PORTRAIT ? 0.78 : 0.86);
    const inSilence = silenceLead >= 0.15 && tLocal < silenceLead;
    const tPost = Math.max(0, tLocal - silenceLead);

    // Top Progress Bar
    const py = H * (IS_PORTRAIT ? 0.086 : 0.042);
    const bl = W * 0.08, br = W * (IS_PORTRAIT ? 0.82 : 0.92);
    roundRect(bl, py, br - bl, 7 * S, 4 * S);
    ctx.fillStyle = isDark ? "rgba(255,255,255,0.20)" : "rgba(15,23,42,0.16)";
    ctx.fill();
    roundRect(bl, py, (br - bl) * clamp(tGlobal / Math.max(0.1, DATA.totalDuration)), 7 * S, 4 * S);
    ctx.fillStyle = isDark ? "#38bdf8" : "#ea580c";
    ctx.fill();

    // Era / Scene Pill
    const badge = (scene.year_tag || DATA.eraBadge || "").toUpperCase();
    if (badge) {
      ctx.font = `800 ${Math.round(23 * S)}px "Segoe UI", system-ui, sans-serif`;
      const bw = ctx.measureText(badge).width + 42 * S;
      const bh = 42 * S;
      const by = H * (IS_PORTRAIT ? 0.112 : 0.068);
      roundRect(textCx - bw / 2, by, bw, bh, bh / 2);
      ctx.fillStyle = isDark ? "rgba(14,165,233,0.92)" : "#0f172a";
      ctx.strokeStyle = isDark ? "#7dd3fc" : "#f97316";
      ctx.lineWidth = 2.4 * S;
      ctx.fill(); ctx.stroke();
      ctx.fillStyle = "#ffffff";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(badge, textCx, by + bh / 2 + 1 * S);
    }

    // Spring-Settled Punchy Headline (Crisp Obsidian/Red on White Room, Neon Cyan/Gold on Neural X-Ray!)
    if (scene.headline) {
      const hText = scene.headline.toUpperCase();
      const sp = springStep(tPost, 210, 19);
      const hy = H * (IS_PORTRAIT ? 0.180 : 0.152) + (1 - Math.min(1.04, sp)) * 18 * S;
      let fSize = Math.round((IS_PORTRAIT ? 60 : 46) * S);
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
      ctx.strokeStyle = isDark ? "rgba(4,7,15,0.94)" : "rgba(255,255,255,0.96)";
      ctx.strokeText(hText, textCx, hy);
      ctx.fillStyle = isDark ? "#38bdf8" : "#dc2626";
      ctx.fillText(hText, textCx, hy);
    }

    // Bottom Frosted Obsidian Karaoke Caption Box inside TikTok Safe Zone (y = 70%..78%)
    const lines = (scene.caption || "").split("\n").map((l) => l.trim()).filter(Boolean).slice(0, 2);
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
      ctx.shadowColor = "rgba(0,0,0,0.36)";
      ctx.shadowBlur = 18 * S;
      roundRect(textCx - boxW / 2, boxY, boxW, boxH, 16 * S);
      ctx.fillStyle = "rgba(15,23,42,0.90)";
      ctx.fill();
      ctx.shadowBlur = 0;
      ctx.strokeStyle = isDark ? "rgba(56,189,248,0.65)" : "rgba(249,115,22,0.65)";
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

  function renderCover() {
    renderScene1(1.8, 8.0, { energy: 0, viseme: "closed" }, true);
    // Clean dark top scrim so cover poster pops hard on TikTok profile grid
    const topScrim = ctx.createLinearGradient(0, 0, 0, H * 0.34);
    topScrim.addColorStop(0, "rgba(15,23,42,0.88)");
    topScrim.addColorStop(0.75, "rgba(15,23,42,0.62)");
    topScrim.addColorStop(1, "rgba(15,23,42,0)");
    ctx.fillStyle = topScrim;
    ctx.fillRect(0, 0, W, H * 0.34);

    // Top-left Category Pill
    const tag = (DATA.eraBadge || "SINH TỒN TÂM LÝ").toUpperCase();
    ctx.font = `800 ${Math.round(26 * S)}px "Segoe UI", system-ui, sans-serif`;
    const bw = ctx.measureText(tag).width + 44 * S;
    roundRect(52 * S, 54 * S, bw, 48 * S, 14 * S);
    ctx.fillStyle = "#ea580c";
    ctx.strokeStyle = "#facc15";
    ctx.lineWidth = 2.8 * S;
    ctx.fill(); ctx.stroke();
    ctx.fillStyle = "#ffffff";
    ctx.textAlign = "left";
    ctx.textBaseline = "middle";
    ctx.fillText(tag, 74 * S, 79 * S);

    // Auto-fitted Giant Cover Headline + Subline Pill
    const maxCoverW = W * 0.88;
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.lineJoin = "round";
    const head = (DATA.thumbnailHeadline || "72 GIỜ · 1 TỶ?").toUpperCase();
    let fHead = Math.round((IS_PORTRAIT ? 108 : 86) * S);
    ctx.font = `900 ${fHead}px "Segoe UI", system-ui, sans-serif`;
    const headW = ctx.measureText(head).width;
    if (headW > maxCoverW) {
      fHead = Math.max(36, Math.floor(fHead * (maxCoverW / headW)));
      ctx.font = `900 ${fHead}px "Segoe UI", system-ui, sans-serif`;
    }
    ctx.lineWidth = Math.max(8, fHead * 0.15);
    ctx.strokeStyle = "#090d16";
    ctx.strokeText(head, W * 0.5, H * (IS_PORTRAIT ? 0.168 : 0.18));
    ctx.fillStyle = "#facc15";
    ctx.fillText(head, W * 0.5, H * (IS_PORTRAIT ? 0.168 : 0.18));

    if (DATA.thumbnailSubline) {
      const sub = DATA.thumbnailSubline.toUpperCase();
      let fSub = Math.round((IS_PORTRAIT ? 40 : 34) * S);
      ctx.font = `800 ${fSub}px "Segoe UI", system-ui, sans-serif`;
      const subW = ctx.measureText(sub).width;
      if (subW > maxCoverW - 44 * S) {
        fSub = Math.max(20, Math.floor(fSub * ((maxCoverW - 44 * S) / subW)));
        ctx.font = `800 ${fSub}px "Segoe UI", system-ui, sans-serif`;
      }
      const pillW = Math.min(maxCoverW, ctx.measureText(sub).width + 44 * S);
      const pillH = fSub + 24 * S;
      const subY = H * (IS_PORTRAIT ? 0.242 : 0.285);
      roundRect(W * 0.5 - pillW / 2, subY - pillH / 2, pillW, pillH, pillH / 2);
      ctx.fillStyle = "rgba(15,23,42,0.88)";
      ctx.strokeStyle = "rgba(250,204,21,0.8)";
      ctx.lineWidth = 2.6 * S;
      ctx.fill(); ctx.stroke();
      ctx.fillStyle = "#ffffff";
      ctx.fillText(sub, W * 0.5, subY + 1 * S);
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

    if (sc.scene_id === 1) renderScene1(tLocal, dur, speech, false);
    else if (sc.scene_id === 2) renderScene2(tLocal, dur, speech);
    else if (sc.scene_id === 3) renderScene3(tLocal, dur, speech);
    else if (sc.scene_id === 4) renderScene4(tLocal, dur, speech);
    else if (sc.scene_id === 5) renderScene5(tLocal, dur, speech, silenceLead);
    else renderScene6(tLocal, dur, speech);

    drawHUD(sc, tLocal, tGlobal, speech, silenceLead);

    // Smooth cinematic 0.24s fade-in transition between scenes
    if (tLocal < 0.24) {
      ctx.fillStyle = `rgba(15,23,42,${(1 - tLocal / 0.24) * 0.65})`;
      ctx.fillRect(0, 0, W, H);
    }
    return true;
  };
})();
