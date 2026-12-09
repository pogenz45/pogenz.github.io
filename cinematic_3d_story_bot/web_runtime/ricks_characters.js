// 2D Ricks-Style Code-Drawn Characters, Hand-Coupled Props, Foreground Desks,
// Chapter Title Cards, 5 Animated Infographics, Natural Punctuated Clause Subtitles,
// Smooth Transitions & High-CTR A/B Thumbnails (v2.0)

const INK = '#161822';

function springPop(t) {
  if (t <= 0) return 0;
  if (t >= 1) return 1;
  return 1 - Math.exp(-8 * t) * Math.cos(11 * t);
}

function easeOutCubic(t) {
  const u = Math.max(0, Math.min(1, t));
  return 1 - Math.pow(1 - u, 3);
}

function drawFittedText(ctx, text, x, y, maxW, maxPx, minPx, weight = '900', family = '"Segoe UI", Arial, sans-serif') {
  let px = Math.round(maxPx);
  const floorPx = Math.max(8, Math.round(minPx));
  while (px > floorPx) {
    ctx.font = `${weight} ${px}px ${family}`;
    if (ctx.measureText(text).width <= maxW) break;
    px -= 1;
  }
  ctx.font = `${weight} ${px}px ${family}`;
  ctx.fillText(text, x, y);
  return px;
}

function isWordActiveAt(timing, globalT) {
  const words = timing && timing.words ? timing.words : [];
  for (let i = 0; i < words.length; i++) {
    if (globalT >= words[i].start - 0.02 && globalT <= words[i].end + 0.03) {
      return { speaking: true, wordIndex: i, word: words[i].word };
    }
  }
  return { speaking: false, wordIndex: -1, word: '' };
}

function drawInWorldProp(ctx, propKind, title, subtitle, x, y, s, localT, opts = {}) {
  ctx.save();
  ctx.translate(x, y);
  if (opts.tilt) ctx.rotate(opts.tilt);
  const ps = (opts.propScale || 1.0) * s;

  if (propKind === 'newspaper') {
    const tilt = Math.sin(localT * 2.4) * 0.03;
    ctx.rotate(tilt);
    const pw = 118 * ps;
    const ph = 136 * ps;
    ctx.fillStyle = '#F7F1E1';
    ctx.strokeStyle = INK;
    ctx.lineWidth = 4 * ps;
    ctx.beginPath();
    ctx.roundRect(-pw / 2, -ph / 2, pw, ph, 5 * ps);
    ctx.fill();
    ctx.stroke();

    // Masthead banner with guaranteed auto-fit text!
    ctx.fillStyle = '#1E2433';
    ctx.fillRect(-pw / 2 + 8 * ps, -ph / 2 + 10 * ps, pw - 16 * ps, 24 * ps);
    ctx.fillStyle = '#FFFDF7';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    drawFittedText(ctx, title || 'LE MATIN', 0, -ph / 2 + 22 * ps, pw - 22 * ps, 14 * ps, 8 * ps, '900', 'Georgia, serif');

    // Red urgent subhead with guaranteed auto-fit!
    ctx.fillStyle = '#B91C1C';
    drawFittedText(ctx, subtitle || 'BÁN THÁP EIFFEL?', 0, -ph / 2 + 46 * ps, pw - 18 * ps, 11 * ps, 7.5 * ps, '800');

    // Animated page-flip corner fold
    const fold = (Math.sin(localT * 3.8) * 0.5 + 0.5) * 14 * ps;
    ctx.fillStyle = '#E5D8BA';
    ctx.beginPath();
    ctx.moveTo(pw / 2 - fold, ph / 2);
    ctx.lineTo(pw / 2, ph / 2 - fold);
    ctx.lineTo(pw / 2, ph / 2);
    ctx.closePath();
    ctx.fill();

    ctx.strokeStyle = '#6B7280';
    ctx.lineWidth = 2.3 * ps;
    for (let row = 0; row < 6; row++) {
      const ly = -ph / 2 + (60 + row * 11) * ps;
      ctx.beginPath();
      ctx.moveTo(-pw / 2 + 12 * ps, ly);
      ctx.lineTo(pw / 2 - 12 * ps, ly);
      ctx.stroke();
    }
  } else if (propKind === 'cash_stack') {
    const fanOrder = [-2, 2, -1, 1, 0];
    for (const b of fanOrder) {
      ctx.save();
      const flutter = Math.sin(localT * 5.2 + b) * 0.045;
      ctx.rotate(b * 0.14 + flutter);
      ctx.translate(b * 10 * ps, -Math.abs(b) * 3 * ps);
      ctx.fillStyle = b === 0 ? '#ECFCCB' : '#D9F99D';
      ctx.strokeStyle = '#14532D';
      ctx.lineWidth = 3.2 * ps;
      ctx.beginPath();
      ctx.roundRect(-58 * ps, -28 * ps, 116 * ps, 56 * ps, 7 * ps);
      ctx.fill();
      ctx.stroke();
      if (b === 0) {
        ctx.fillStyle = '#15803D';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        drawFittedText(ctx, title || '1000 F', 0, -2 * ps, 98 * ps, 15 * ps, 9 * ps, '900');
      }
      ctx.restore();
    }
  } else if (propKind === 'wanted_poster') {
    const pw = 122 * ps;
    const ph = 148 * ps;
    ctx.fillStyle = '#FEF3C7';
    ctx.strokeStyle = INK;
    ctx.lineWidth = 4 * ps;
    ctx.beginPath();
    ctx.roundRect(-pw / 2, -ph / 2, pw, ph, 6 * ps);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = '#DC2626';
    ctx.fillRect(-pw / 2 + 8 * ps, -ph / 2 + 8 * ps, pw - 16 * ps, 24 * ps);
    ctx.fillStyle = '#FFFFFF';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    drawFittedText(ctx, title || 'TRUY NÃ', 0, -ph / 2 + 20 * ps, pw - 22 * ps, 14 * ps, 9 * ps, '900');
    // Mini top-hat suspect silhouette inside poster
    ctx.fillStyle = '#1E2233';
    ctx.fillRect(-16 * ps, -24 * ps, 32 * ps, 18 * ps);
    ctx.fillRect(-24 * ps, -8 * ps, 48 * ps, 5 * ps);
    ctx.fillStyle = '#FFFFFF';
    ctx.strokeStyle = INK;
    ctx.lineWidth = 2.6 * ps;
    ctx.beginPath();
    ctx.arc(0, 14 * ps, 21 * ps, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = '#161822';
    drawFittedText(ctx, subtitle || 'VICTOR LUSTIG', 0, ph / 2 - 20 * ps, pw - 16 * ps, 11 * ps, 7.5 * ps, '800');
  } else if (propKind === 'magnifying_glass') {
    const sway = Math.sin(localT * 3.2) * 0.16;
    ctx.rotate(sway);
    // Drawn with origin at the GRIP POINT of the handle so it sits right inside the hand!
    ctx.strokeStyle = '#78350F';
    ctx.lineWidth = 10 * ps;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.lineTo(-26 * ps, -30 * ps);
    ctx.stroke();
    ctx.fillStyle = 'rgba(186, 230, 253, 0.45)';
    ctx.strokeStyle = '#D97706';
    ctx.lineWidth = 7 * ps;
    ctx.beginPath();
    ctx.arc(-44 * ps, -50 * ps, 30 * ps, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    // Glass glint
    ctx.strokeStyle = 'rgba(255,255,255,0.75)';
    ctx.lineWidth = 3.5 * ps;
    ctx.beginPath();
    ctx.arc(-44 * ps, -50 * ps, 20 * ps, Math.PI * 1.1, Math.PI * 1.48);
    ctx.stroke();
  } else if (propKind === 'decree') {
    const pw = 114 * ps;
    const ph = 132 * ps;
    ctx.fillStyle = '#FBF2DC';
    ctx.strokeStyle = INK;
    ctx.lineWidth = 4 * ps;
    ctx.beginPath();
    ctx.roundRect(-pw / 2, -ph / 2, pw, ph, 6 * ps);
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle = '#1F2937';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    drawFittedText(ctx, title || 'HỒ SƠ MẬT', 0, -ph / 2 + 24 * ps, pw - 18 * ps, 12.5 * ps, 8 * ps, '800', 'Georgia, serif');
    if (subtitle) {
      ctx.fillStyle = '#B91C1C';
      drawFittedText(ctx, subtitle, 0, -ph / 2 + 40 * ps, pw - 18 * ps, 10 * ps, 7.5 * ps, '800');
    }

    ctx.strokeStyle = '#9CA3AF';
    ctx.lineWidth = 2.4 * ps;
    for (let i = 0; i < 4; i++) {
      const ly = -ph / 2 + (54 + i * 10) * ps;
      ctx.beginPath();
      ctx.moveTo(-pw * 0.36, ly);
      ctx.lineTo(pw * 0.36, ly);
      ctx.stroke();
    }

    ctx.fillStyle = '#DC2626';
    ctx.beginPath();
    ctx.arc(0, ph * 0.28, 15 * ps, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#7F1D1D';
    ctx.lineWidth = 3 * ps;
    ctx.stroke();
  } else if (propKind === 'briefcase') {
    const bw = 126 * ps;
    const bh = 88 * ps;
    ctx.strokeStyle = INK;
    ctx.lineWidth = 6 * ps;
    ctx.beginPath();
    ctx.arc(0, -bh / 2, 18 * ps, Math.PI, 0);
    ctx.stroke();

    ctx.fillStyle = '#6B381B';
    ctx.strokeStyle = INK;
    ctx.lineWidth = 4.5 * ps;
    ctx.beginPath();
    ctx.roundRect(-bw / 2, -bh / 2, bw, bh, 10 * ps);
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle = '#FACC15';
    ctx.fillRect(-bw * 0.32, -bh / 2 + 12 * ps, 14 * ps, 16 * ps);
    ctx.fillRect(bw * 0.32 - 14 * ps, -bh / 2 + 12 * ps, 14 * ps, 16 * ps);

    ctx.fillStyle = '#FEF08A';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    drawFittedText(ctx, title || '70.000 F', 0, 8 * ps, bw - 22 * ps, 15 * ps, 9 * ps, '900');
  } else if (propKind === 'stamp') {
    const pop = springPop(Math.min(1, Math.max(0, (localT - 0.45) * 2.2)));
    const sc = (2.05 - 1.05 * pop) * ps;
    ctx.scale(sc, sc);
    ctx.rotate(-0.20);
    ctx.fillStyle = 'rgba(220, 38, 38, 0.94)';
    ctx.strokeStyle = '#FCA5A5';
    ctx.lineWidth = 5;
    ctx.beginPath();
    ctx.roundRect(-142, -38, 284, 76, 12);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = '#FFFFFF';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    drawFittedText(ctx, title || 'BÁN LẦN 2!', 0, 2, 256, 30, 16, '900');
  }

  ctx.restore();
}

function drawSpeakingMouth(ctx, cx, eyeOffsetX, mouthY, s, globalT, speechWord) {
  const w = (speechWord || '').toLowerCase();
  const phase = (Math.sin(globalT * 22) + 1) * 0.5;
  ctx.fillStyle = '#7F1D1D';
  ctx.strokeStyle = INK;
  ctx.lineWidth = 3.5 * s;

  if (/[oôơuư]/.test(w)) {
    // Rounded O/U viseme
    const r = (7 + phase * 4.5) * s;
    ctx.beginPath();
    ctx.ellipse(cx + eyeOffsetX, mouthY + 5 * s, r * 0.85, r, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
  } else if (/[eêiy]/.test(w) && !/[aăâ]/.test(w)) {
    // Wide smile-talk E/I viseme
    const openH = (4.5 + phase * 5.5) * s;
    ctx.beginPath();
    ctx.ellipse(cx + eyeOffsetX, mouthY + 4 * s, 14 * s, openH, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
  } else {
    // Open A/general viseme with subtle tongue arc
    const openAmt = (6 + phase * 9.5) * s;
    ctx.beginPath();
    ctx.ellipse(cx + eyeOffsetX, mouthY + 5 * s, 11.5 * s, openAmt, 0, 0, Math.PI * 2);
    ctx.fill();
    if (openAmt > 10 * s) {
      ctx.fillStyle = '#F87171';
      ctx.beginPath();
      ctx.ellipse(cx + eyeOffsetX, mouthY + 5 * s + openAmt * 0.48, 7 * s, openAmt * 0.34, 0, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.stroke();
  }
}

function drawRicksCharacter(ctx, ch, charIdx, W, H, localT, globalT, speechState) {
  const s = (ch.scale || 1.0) * (H / 1080);
  let cx = ch.screen_x * W;
  let isWalking = false;

  if (typeof ch.walk_from_x === 'number') {
    const walkDur = 2.2;
    const u = Math.max(0, Math.min(1, localT / walkDur));
    const eased = u < 0.5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2;
    cx = (ch.walk_from_x + (ch.screen_x - ch.walk_from_x) * eased) * W;
    isWalking = u < 0.96;
  } else if (ch.enter_from && ch.enter_from !== 'none') {
    const p = springPop(Math.min(1, localT * 1.9));
    if (ch.enter_from === 'left') cx -= (1 - p) * 240 * s;
    if (ch.enter_from === 'right') cx += (1 - p) * 240 * s;
  }
  if (ch.gesture === 'walk') isWalking = true;

  const isSpeakingNow = Boolean(ch.speaking && speechState.speaking);
  const walkBob = isWalking ? Math.abs(Math.sin(globalT * 9.0)) * 9 * s : 0;
  const footY = ch.screen_y * H - walkBob;
  const breathe = Math.sin(globalT * 2.6 + charIdx * 1.7) * 3.2 * s;
  const talkNod = isSpeakingNow ? Math.sin(globalT * 7.5) * 2.6 * s : 0;
  const dir = ch.facing === 'left' ? -1 : 1;

  const legLen = 88 * s;
  const torsoH = 148 * s;
  const torsoW = 104 * s;
  const headR = 66 * s;

  const hipY = footY - legLen;
  const shoulderY = hipY - torsoH + breathe;
  const headY = shoulderY - headR * 0.72 + talkNod;

  ctx.save();

  // 1. Colored cast shadow ellipse beneath feet
  ctx.fillStyle = 'rgba(22, 28, 66, 0.48)';
  ctx.beginPath();
  ctx.ellipse(cx, ch.screen_y * H + 4 * s, 68 * s, 16 * s, 0, 0, Math.PI * 2);
  ctx.fill();

  // 2. Thin stick legs with animated walking stride + tiny shoes
  ctx.strokeStyle = INK;
  ctx.lineWidth = 6.5 * s;
  ctx.lineCap = 'round';
  const legSpread = 22 * s;
  const stride = isWalking ? Math.sin(globalT * 9.0) * 26 * s : 0;
  const legTargets = [
    { startX: cx - legSpread * 0.75, endX: cx - legSpread + stride, liftY: isWalking ? Math.max(0, Math.sin(globalT * 9.0)) * 12 * s : 0 },
    { startX: cx + legSpread * 0.75, endX: cx + legSpread - stride, liftY: isWalking ? Math.max(0, -Math.sin(globalT * 9.0)) * 12 * s : 0 },
  ];
  for (const lg of legTargets) {
    ctx.beginPath();
    ctx.moveTo(lg.startX, hipY + 4 * s);
    ctx.lineTo(lg.endX, footY - lg.liftY);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(lg.endX, footY - lg.liftY);
    ctx.lineTo(lg.endX + dir * 16 * s, footY - lg.liftY);
    ctx.stroke();
  }

  // 3. Wardrobe: Authentic 1920s Lady Coat-Dress if is_female, else Tailored Men's Suit!
  if (ch.is_female) {
    const dressCol = ch.coat_color || '#7F1D1D';
    const accentCol = ch.vest_color || '#FDE68A';
    // Flared A-line 1920s dress silhouette
    ctx.fillStyle = dressCol;
    ctx.strokeStyle = INK;
    ctx.lineWidth = 5.5 * s;
    ctx.beginPath();
    ctx.moveTo(cx - 42 * s, shoulderY + 12 * s);
    ctx.quadraticCurveTo(cx, shoulderY - 4 * s, cx + 42 * s, shoulderY + 12 * s);
    ctx.lineTo(cx + 68 * s, hipY + 26 * s);
    ctx.quadraticCurveTo(cx, hipY + 34 * s, cx - 68 * s, hipY + 26 * s);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    // Cream ruffled collar
    ctx.fillStyle = '#FFFDF7';
    ctx.beginPath();
    ctx.ellipse(cx - 17 * s, shoulderY + 14 * s, 20 * s, 10 * s, 0.25, 0, Math.PI * 2);
    ctx.ellipse(cx + 17 * s, shoulderY + 14 * s, 20 * s, 10 * s, -0.25, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();

    // Delicate pearl necklace
    ctx.fillStyle = '#FEF9C3';
    for (let p = -3; p <= 3; p++) {
      const px = cx + p * 7.5 * s;
      const py = shoulderY + 26 * s + (9 - p * p) * 1.15 * s;
      ctx.beginPath();
      ctx.arc(px, py, 3.8 * s, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = INK;
      ctx.lineWidth = 1.6 * s;
      ctx.stroke();
    }

    // Silk belted waist sash + gold brooch
    ctx.fillStyle = accentCol;
    ctx.strokeStyle = INK;
    ctx.lineWidth = 3.5 * s;
    ctx.beginPath();
    ctx.roundRect(cx - 50 * s, shoulderY + 86 * s, 100 * s, 16 * s, 6 * s);
    ctx.fill();
    ctx.stroke();
  } else {
    // Tailored Men's Coat + Gold Waistcoat + Collar + Tie
    ctx.fillStyle = ch.coat_color || '#1E3A5F';
    ctx.strokeStyle = INK;
    ctx.lineWidth = 5.5 * s;
    ctx.beginPath();
    ctx.roundRect(cx - torsoW / 2, shoulderY, torsoW, torsoH + 14 * s, [38 * s, 38 * s, 14 * s, 14 * s]);
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle = ch.vest_color || '#D9A441';
    ctx.beginPath();
    ctx.moveTo(cx - 24 * s, shoulderY + 12 * s);
    ctx.lineTo(cx + 24 * s, shoulderY + 12 * s);
    ctx.lineTo(cx + 18 * s, hipY + 8 * s);
    ctx.lineTo(cx - 18 * s, hipY + 8 * s);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle = '#FFFFFF';
    ctx.beginPath();
    ctx.moveTo(cx - 16 * s, shoulderY + 10 * s);
    ctx.lineTo(cx + 16 * s, shoulderY + 10 * s);
    ctx.lineTo(cx, shoulderY + 48 * s);
    ctx.closePath();
    ctx.fill();

    ctx.fillStyle = ch.tie_color || '#B91C1C';
    ctx.beginPath();
    ctx.moveTo(cx - 5 * s, shoulderY + 16 * s);
    ctx.lineTo(cx + 5 * s, shoulderY + 16 * s);
    ctx.lineTo(cx + 7 * s, shoulderY + 56 * s);
    ctx.lineTo(cx, shoulderY + 66 * s);
    ctx.lineTo(cx - 7 * s, shoulderY + 56 * s);
    ctx.closePath();
    ctx.fill();

    ctx.fillStyle = '#FDE047';
    for (const by of [shoulderY + 84 * s, shoulderY + 114 * s]) {
      ctx.beginPath();
      ctx.arc(cx, by, 4.5 * s, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  // 4. Articulated thin stick arms + SMART PROP-HAND COUPLING (ZERO floating props!)
  const hasHeldProp = Boolean(ch.prop && ch.prop !== 'none' && ch.prop !== 'stamp');
  const armWave = Math.sin(globalT * (isSpeakingNow ? 4.8 : 3.0) + charIdx) * (isSpeakingNow ? 13 : 8) * s;
  const shL = { x: cx - torsoW * 0.48, y: shoulderY + 34 * s };
  const shR = { x: cx + torsoW * 0.48, y: shoulderY + 34 * s };

  let handL = { x: shL.x - 24 * s, y: shL.y + 82 * s + armWave * 0.4 };
  let handR = { x: shR.x + 24 * s, y: shR.y + 82 * s - armWave * 0.4 };

  // Compute hand positions by gesture
  if (ch.gesture === 'hold_prop') {
    handL = { x: cx - 48 * s, y: shoulderY + 86 * s };
    handR = { x: cx + 48 * s, y: shoulderY + 86 * s };
  } else if (ch.gesture === 'point_up') {
    handR = { x: shR.x + 56 * s * dir, y: shoulderY - 38 * s + armWave * 0.6 };
    handL = { x: shL.x - 22 * s, y: shL.y + 74 * s };
  } else if (ch.gesture === 'open_hands') {
    handL = { x: shL.x - 62 * s, y: shoulderY + 34 * s + armWave * 0.5 };
    handR = { x: shR.x + 62 * s, y: shoulderY + 28 * s - armWave * 0.5 };
  } else if (ch.gesture === 'shock_raise') {
    handL = { x: shL.x - 42 * s, y: headY + 12 * s + armWave * 0.6 };
    handR = { x: shR.x + 42 * s, y: headY + 12 * s - armWave * 0.6 };
  } else if (ch.gesture === 'thinking') {
    handR = { x: cx + 16 * s * dir, y: headY + headR * 0.72 };
    handL = { x: shL.x - 24 * s, y: shL.y + 76 * s };
  }

  // If holding magnifying_glass, lift the secondary hand up to hold its handle cleanly!
  let propDrawPos = null;
  if (ch.prop === 'magnifying_glass') {
    const magHand = ch.gesture === 'thinking'
      ? { x: cx - 54 * s * dir, y: shoulderY + 42 * s + armWave * 0.35 }
      : { x: cx + 52 * s * dir, y: shoulderY + 34 * s + armWave * 0.35 };
    if (ch.gesture === 'thinking') {
      handL = magHand;
    } else {
      handR = magHand;
    }
    propDrawPos = { x: magHand.x, y: magHand.y, propScale: 0.95, tilt: dir < 0 ? 0.35 : -0.35 };
  } else if (hasHeldProp) {
    if (ch.gesture === 'hold_prop') {
      // Both hands hold prop cleanly at chest
      propDrawPos = { x: cx, y: shoulderY + 84 * s, propScale: 1.0, tilt: 0 };
      if (ch.prop === 'briefcase') {
        handL = { x: cx - 56 * s, y: shoulderY + 86 * s };
        handR = { x: cx + 56 * s, y: shoulderY + 86 * s };
      }
    } else {
      // One-hand hold! Attach prop directly to the free hand (handL when facing right, handR when facing left)
      const freeIsLeft = !(ch.gesture === 'thinking' && dir < 0);
      const anchorHand = freeIsLeft ? handL : handR;
      if (ch.prop === 'briefcase') {
        // Carry briefcase hanging naturally by its handle from anchorHand!
        anchorHand.y = Math.max(anchorHand.y, shoulderY + 72 * s);
        propDrawPos = { x: anchorHand.x, y: anchorHand.y + 44 * s, propScale: 0.84, tilt: freeIsLeft ? -0.06 : 0.06 };
      } else {
        // Hold cash_stack / newspaper / decree / wanted_poster cleanly in anchorHand!
        propDrawPos = { x: anchorHand.x, y: anchorHand.y - 4 * s, propScale: 0.86, tilt: freeIsLeft ? -0.14 : 0.14 };
      }
    }
  }

  ctx.strokeStyle = INK;
  ctx.lineWidth = 6 * s;
  ctx.lineCap = 'round';
  ctx.beginPath();
  ctx.moveTo(shL.x, shL.y);
  ctx.quadraticCurveTo((shL.x + handL.x) / 2 - 14 * s, (shL.y + handL.y) / 2 + 12 * s, handL.x, handL.y);
  ctx.stroke();
  ctx.beginPath();
  ctx.moveTo(shR.x, shR.y);
  ctx.quadraticCurveTo((shR.x + handR.x) / 2 + 14 * s, (shR.y + handR.y) / 2 + 12 * s, handR.x, handR.y);
  ctx.stroke();

  // 4b. Female 1920s bob hair BACK layer (drawn behind white head!)
  if (ch.is_female) {
    ctx.fillStyle = ch.hair_color || '#3B2314';
    ctx.strokeStyle = INK;
    ctx.lineWidth = 5 * s;
    ctx.beginPath();
    ctx.ellipse(cx, headY + 8 * s, headR * 1.24, headR * 1.12, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    // Side bob curls framing jaw
    ctx.beginPath();
    ctx.arc(cx - headR * 0.96, headY + 46 * s, 22 * s, 0, Math.PI * 2);
    ctx.arc(cx + headR * 0.96, headY + 46 * s, 22 * s, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
  }

  // 5. Pure White Round Head
  ctx.fillStyle = '#FFFDF9';
  ctx.strokeStyle = INK;
  ctx.lineWidth = 5.5 * s;
  ctx.beginPath();
  ctx.ellipse(cx, headY, headR * 1.08, headR, 0, 0, Math.PI * 2);
  ctx.fill();

  ctx.save();
  ctx.clip();
  ctx.fillStyle = 'rgba(180, 190, 220, 0.25)';
  ctx.beginPath();
  ctx.ellipse(cx - 8 * s, headY + headR * 0.72, headR * 1.2, headR * 0.55, 0, 0, Math.PI * 2);
  ctx.fill();
  // Female bangs clipped cleanly to forehead!
  if (ch.is_female) {
    ctx.fillStyle = ch.hair_color || '#3B2314';
    ctx.beginPath();
    ctx.ellipse(cx - 28 * s, headY - headR * 0.68, 48 * s, 26 * s, -0.22, 0, Math.PI * 2);
    ctx.ellipse(cx + 34 * s, headY - headR * 0.65, 44 * s, 24 * s, 0.25, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.restore();

  ctx.strokeStyle = INK;
  ctx.lineWidth = 5.5 * s;
  ctx.beginPath();
  ctx.ellipse(cx, headY, headR * 1.08, headR, 0, 0, Math.PI * 2);
  ctx.stroke();

  // Soft blush cheeks
  ctx.fillStyle = ch.is_female ? 'rgba(244, 114, 140, 0.30)' : 'rgba(244, 114, 114, 0.22)';
  ctx.beginPath();
  ctx.ellipse(cx - 34 * s, headY + 12 * s, 11 * s, 6.5 * s, 0, 0, Math.PI * 2);
  ctx.ellipse(cx + 34 * s, headY + 12 * s, 11 * s, 6.5 * s, 0, 0, Math.PI * 2);
  ctx.fill();

  // Eyes (independent blink phase per character!)
  const blink = ((globalT + charIdx * 1.43) % 3.9) > 3.76;
  const eyeOffsetX = dir * 6 * s;
  const eyeY = headY - 4 * s;
  ctx.fillStyle = INK;
  ctx.strokeStyle = INK;
  ctx.lineWidth = 4 * s;

  const eyeXs = [cx - 21 * s + eyeOffsetX, cx + 21 * s + eyeOffsetX];
  eyeXs.forEach((ex, idx) => {
    if (blink) {
      ctx.beginPath();
      ctx.moveTo(ex - 7 * s, eyeY);
      ctx.lineTo(ex + 7 * s, eyeY);
      ctx.stroke();
    } else {
      const rEye = ch.expression === 'shocked' ? 8 * s : 6 * s;
      ctx.beginPath();
      ctx.arc(ex, eyeY, rEye, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = '#FFFFFF';
      ctx.beginPath();
      ctx.arc(ex - 2 * s, eyeY - 2 * s, 2 * s, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = INK;
      // Subtle eyelashes for female characters
      if (ch.is_female) {
        const lashSide = idx === 0 ? -1 : 1;
        ctx.lineWidth = 2.6 * s;
        ctx.beginPath();
        ctx.moveTo(ex + lashSide * rEye, eyeY - 3 * s);
        ctx.lineTo(ex + lashSide * (rEye + 6 * s), eyeY - 7 * s);
        ctx.moveTo(ex + lashSide * rEye, eyeY);
        ctx.lineTo(ex + lashSide * (rEye + 5 * s), eyeY - 1 * s);
        ctx.stroke();
        ctx.lineWidth = 4 * s;
      }
    }
  });

  if (ch.glasses) {
    ctx.strokeStyle = '#B45309';
    ctx.lineWidth = 3.2 * s;
    for (const ex of eyeXs) {
      ctx.beginPath();
      ctx.arc(ex, eyeY, 15 * s, 0, Math.PI * 2);
      ctx.stroke();
    }
    ctx.beginPath();
    ctx.moveTo(cx - 6 * s + eyeOffsetX, eyeY);
    ctx.lineTo(cx + 6 * s + eyeOffsetX, eyeY);
    ctx.stroke();
  }

  // Eyebrows by expression
  ctx.strokeStyle = INK;
  ctx.lineWidth = 4.2 * s;
  const browY = eyeY - 18 * s;
  if (ch.expression === 'smug') {
    ctx.beginPath();
    ctx.moveTo(cx - 32 * s + eyeOffsetX, browY + 3 * s);
    ctx.lineTo(cx - 10 * s + eyeOffsetX, browY - 2 * s);
    ctx.moveTo(cx + 10 * s + eyeOffsetX, browY - 7 * s);
    ctx.lineTo(cx + 32 * s + eyeOffsetX, browY - 2 * s);
    ctx.stroke();
  } else if (ch.expression === 'worried') {
    ctx.beginPath();
    ctx.moveTo(cx - 32 * s + eyeOffsetX, browY + 4 * s);
    ctx.lineTo(cx - 10 * s + eyeOffsetX, browY - 5 * s);
    ctx.moveTo(cx + 10 * s + eyeOffsetX, browY - 5 * s);
    ctx.lineTo(cx + 32 * s + eyeOffsetX, browY + 4 * s);
    ctx.stroke();
  } else if (ch.expression === 'determined') {
    ctx.beginPath();
    ctx.moveTo(cx - 32 * s + eyeOffsetX, browY - 4 * s);
    ctx.lineTo(cx - 10 * s + eyeOffsetX, browY + 4 * s);
    ctx.moveTo(cx + 10 * s + eyeOffsetX, browY + 4 * s);
    ctx.lineTo(cx + 32 * s + eyeOffsetX, browY - 4 * s);
    ctx.stroke();
  } else if (ch.expression === 'suspicious') {
    ctx.beginPath();
    ctx.moveTo(cx - 32 * s + eyeOffsetX, browY + 3 * s);
    ctx.lineTo(cx - 10 * s + eyeOffsetX, browY + 3 * s);
    ctx.moveTo(cx + 10 * s + eyeOffsetX, browY - 6 * s);
    ctx.lineTo(cx + 32 * s + eyeOffsetX, browY + 1 * s);
    ctx.stroke();
  } else if (ch.expression === 'shocked') {
    ctx.beginPath();
    ctx.arc(cx - 21 * s + eyeOffsetX, browY - 2 * s, 12 * s, Math.PI * 1.15, Math.PI * 1.85);
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(cx + 21 * s + eyeOffsetX, browY - 2 * s, 12 * s, Math.PI * 1.15, Math.PI * 1.85);
    ctx.stroke();
  }

  const mouthY = headY + 26 * s;
  if (ch.mustache && !ch.is_female) {
    ctx.fillStyle = '#4A2C20';
    ctx.strokeStyle = INK;
    ctx.lineWidth = 2.8 * s;
    ctx.beginPath();
    ctx.moveTo(cx + eyeOffsetX, mouthY - 12 * s);
    ctx.bezierCurveTo(cx - 18 * s + eyeOffsetX, mouthY - 18 * s, cx - 34 * s + eyeOffsetX, mouthY - 4 * s, cx - 26 * s + eyeOffsetX, mouthY - 1 * s);
    ctx.bezierCurveTo(cx - 14 * s + eyeOffsetX, mouthY + 2 * s, cx - 4 * s + eyeOffsetX, mouthY - 5 * s, cx + eyeOffsetX, mouthY - 5 * s);
    ctx.bezierCurveTo(cx + 4 * s + eyeOffsetX, mouthY - 5 * s, cx + 14 * s + eyeOffsetX, mouthY + 2 * s, cx + 26 * s + eyeOffsetX, mouthY - 1 * s);
    ctx.bezierCurveTo(cx + 34 * s + eyeOffsetX, mouthY - 4 * s, cx + 18 * s + eyeOffsetX, mouthY - 18 * s, cx + eyeOffsetX, mouthY - 12 * s);
    ctx.fill();
    ctx.stroke();
  }

  // Multi-viseme WordBoundary Lip-Sync Mouth!
  if (isSpeakingNow) {
    drawSpeakingMouth(ctx, cx, eyeOffsetX, mouthY, s, globalT, speechState.word);
  } else if (ch.expression === 'suspicious') {
    ctx.strokeStyle = INK;
    ctx.lineWidth = 3.5 * s;
    ctx.beginPath();
    ctx.moveTo(cx - 13 * s + eyeOffsetX, mouthY + 6 * s);
    ctx.lineTo(cx + 13 * s + eyeOffsetX, mouthY + 1 * s);
    ctx.stroke();
  } else if (ch.expression === 'shocked') {
    ctx.fillStyle = '#7F1D1D';
    ctx.strokeStyle = INK;
    ctx.lineWidth = 3.5 * s;
    ctx.beginPath();
    ctx.ellipse(cx + eyeOffsetX, mouthY + 6 * s, 10 * s, 13 * s, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
  } else if (ch.expression === 'smug') {
    ctx.strokeStyle = INK;
    ctx.lineWidth = 3.5 * s;
    ctx.beginPath();
    ctx.moveTo(cx - 12 * s + eyeOffsetX, mouthY + 4 * s);
    ctx.quadraticCurveTo(cx + 4 * s + eyeOffsetX, mouthY + 12 * s, cx + 17 * s + eyeOffsetX, mouthY + 1 * s);
    ctx.stroke();
  } else {
    ctx.strokeStyle = INK;
    ctx.lineWidth = 3.5 * s;
    ctx.beginPath();
    ctx.moveTo(cx - 12 * s + eyeOffsetX, mouthY + 5 * s);
    ctx.lineTo(cx + 12 * s + eyeOffsetX, mouthY + 5 * s);
    ctx.stroke();
  }

  // 6. Period Hat
  const hatBaseY = headY - headR * 0.78;
  if (ch.hat === 'top_hat') {
    ctx.fillStyle = '#1E2233';
    ctx.strokeStyle = INK;
    ctx.lineWidth = 5 * s;
    ctx.beginPath();
    ctx.roundRect(cx - 72 * s, hatBaseY - 6 * s, 144 * s, 16 * s, 8 * s);
    ctx.fill();
    ctx.stroke();
    ctx.beginPath();
    ctx.roundRect(cx - 46 * s, hatBaseY - 76 * s, 92 * s, 72 * s, [10 * s, 10 * s, 2 * s, 2 * s]);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = '#B91C1C';
    ctx.fillRect(cx - 43 * s, hatBaseY - 22 * s, 86 * s, 15 * s);
  } else if (ch.hat === 'bowler') {
    ctx.fillStyle = '#2B2420';
    ctx.strokeStyle = INK;
    ctx.lineWidth = 5 * s;
    ctx.beginPath();
    ctx.arc(cx, hatBaseY + 2 * s, 52 * s, Math.PI, 0);
    ctx.fill();
    ctx.stroke();
    ctx.beginPath();
    ctx.roundRect(cx - 68 * s, hatBaseY - 4 * s, 136 * s, 15 * s, 8 * s);
    ctx.fill();
    ctx.stroke();
  } else if (ch.hat === 'beret') {
    ctx.fillStyle = '#374151';
    ctx.strokeStyle = INK;
    ctx.lineWidth = 5 * s;
    ctx.beginPath();
    ctx.ellipse(cx - 6 * s, hatBaseY - 12 * s, 62 * s, 22 * s, -0.12, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
  } else if (ch.hat === 'kepi') {
    ctx.fillStyle = '#1E3A8A';
    ctx.strokeStyle = INK;
    ctx.lineWidth = 5 * s;
    ctx.beginPath();
    ctx.roundRect(cx - 52 * s, hatBaseY - 46 * s, 104 * s, 44 * s, [10 * s, 10 * s, 4 * s, 4 * s]);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = '#0F172A';
    ctx.beginPath();
    ctx.roundRect(cx - 56 * s, hatBaseY - 6 * s, 120 * s, 14 * s, 6 * s);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = '#FACC15';
    ctx.beginPath();
    ctx.arc(cx, hatBaseY - 24 * s, 9 * s, 0, Math.PI * 2);
    ctx.fill();
  } else if (ch.hat === 'lady_hat') {
    ctx.fillStyle = '#881337';
    ctx.strokeStyle = INK;
    ctx.lineWidth = 5 * s;
    ctx.beginPath();
    ctx.ellipse(cx, hatBaseY + 2 * s, 86 * s, 17 * s, -0.05, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(cx, hatBaseY + 2 * s, 48 * s, Math.PI, 0);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = '#FDE047';
    ctx.beginPath();
    ctx.arc(cx + 38 * s, hatBaseY - 10 * s, 10 * s, 0, Math.PI * 2);
    ctx.fill();
  } else if (ch.hat === 'fedora') {
    ctx.fillStyle = '#334155';
    ctx.strokeStyle = INK;
    ctx.lineWidth = 5 * s;
    ctx.beginPath();
    ctx.roundRect(cx - 76 * s, hatBaseY - 4 * s, 152 * s, 15 * s, 8 * s);
    ctx.fill();
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(cx - 48 * s, hatBaseY - 4 * s);
    ctx.lineTo(cx - 38 * s, hatBaseY - 52 * s);
    ctx.lineTo(cx, hatBaseY - 44 * s);
    ctx.lineTo(cx + 38 * s, hatBaseY - 52 * s);
    ctx.lineTo(cx + 48 * s, hatBaseY - 4 * s);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = '#0F172A';
    ctx.fillRect(cx - 45 * s, hatBaseY - 18 * s, 90 * s, 12 * s);
  }

  // 7. Hand-Coupled Prop + Round Hands on top
  if (ch.prop === 'stamp') {
    drawInWorldProp(ctx, 'stamp', ch.prop_title, ch.prop_subtitle, cx + dir * 235 * s, shoulderY - 18 * s, s, localT);
  } else if (propDrawPos) {
    drawInWorldProp(ctx, ch.prop, ch.prop_title, ch.prop_subtitle, propDrawPos.x, propDrawPos.y, s, localT, {
      propScale: propDrawPos.propScale,
      tilt: propDrawPos.tilt,
    });
  }

  // Round hands drawn neatly gripping the prop!
  ctx.fillStyle = '#FFFDF9';
  ctx.strokeStyle = INK;
  ctx.lineWidth = 4.5 * s;
  for (const h of [handL, handR]) {
    ctx.beginPath();
    ctx.arc(h.x, h.y, 11 * s, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
  }

  ctx.restore();
}

// Foreground Desk Layer so characters in Crillon & Police Office sit/stand convincingly BEHIND the desk!
function drawForegroundDesk(ctx, W, H, theme = 'mahogany') {
  const s = H / 1080;
  const topY = H * 0.785;
  ctx.save();

  // Soft depth shadow behind desk lip
  const sh = ctx.createLinearGradient(0, topY - 26 * s, 0, topY);
  sh.addColorStop(0, 'rgba(0,0,0,0)');
  sh.addColorStop(1, 'rgba(6,8,18,0.45)');
  ctx.fillStyle = sh;
  ctx.fillRect(0, topY - 26 * s, W, 26 * s);

  const isPolice = theme === 'police';
  const topGrad = ctx.createLinearGradient(0, topY, 0, topY + 46 * s);
  topGrad.addColorStop(0, isPolice ? '#4B3626' : '#5F321D');
  topGrad.addColorStop(1, isPolice ? '#2E2016' : '#3E1E11');
  ctx.fillStyle = topGrad;
  ctx.fillRect(0, topY, W, 44 * s);

  // Brass or slate desk front bevel
  ctx.fillStyle = isPolice ? '#1F1712' : '#2A140B';
  ctx.fillRect(0, topY + 44 * s, W, H - (topY + 44 * s));

  ctx.strokeStyle = isPolice ? '#94A3B8' : '#D9A441';
  ctx.lineWidth = 3 * s;
  ctx.beginPath();
  ctx.moveTo(0, topY + 2 * s);
  ctx.lineTo(W, topY + 2 * s);
  ctx.stroke();

  // Foreground desk props near left & right corners (stay well clear of bottom center subtitles!)
  if (isPolice) {
    // Stacked police case folders on left corner
    ctx.fillStyle = '#E5D3B3';
    ctx.strokeStyle = INK;
    ctx.lineWidth = 3 * s;
    ctx.beginPath();
    ctx.roundRect(70 * s, topY - 12 * s, 165 * s, 32 * s, 5 * s);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = '#DC2626';
    ctx.fillRect(102 * s, topY - 4 * s, 84 * s, 14 * s);
    // Red ink stamp pad on right corner
    ctx.fillStyle = '#991B1B';
    ctx.beginPath();
    ctx.roundRect(W - 220 * s, topY - 8 * s, 94 * s, 26 * s, 6 * s);
    ctx.fill();
    ctx.stroke();
  } else {
    // Cream parchment & inkwell on left corner + warm brass candlestick highlight on right
    ctx.fillStyle = '#F7EFE0';
    ctx.strokeStyle = INK;
    ctx.lineWidth = 2.8 * s;
    ctx.beginPath();
    ctx.roundRect(76 * s, topY - 8 * s, 150 * s, 26 * s, 4 * s);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = '#1E293B';
    ctx.beginPath();
    ctx.roundRect(248 * s, topY - 16 * s, 32 * s, 32 * s, 6 * s);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = '#D9A441';
    ctx.beginPath();
    ctx.arc(264 * s, topY - 18 * s, 10 * s, 0, Math.PI * 2);
    ctx.fill();
  }

  ctx.restore();
}

function drawTopLeftPill(ctx, W, H, text) {
  if (!text) return;
  const s = H / 1080;
  ctx.save();
  const maxBoxW = W * 0.44;
  ctx.font = `700 ${Math.round(30 * s)}px "Segoe UI", Arial, sans-serif`;
  let px = Math.round(30 * s);
  while (px > Math.round(18 * s)) {
    ctx.font = `700 ${px}px "Segoe UI", Arial, sans-serif`;
    if (ctx.measureText(text).width + 60 * s <= maxBoxW) break;
    px -= 1;
  }
  const padX = 28 * s;
  const tw = ctx.measureText(text).width;
  const boxW = tw + padX * 2;
  const boxH = 60 * s;
  const x = 50 * s;
  const y = 42 * s;

  ctx.fillStyle = 'rgba(10, 14, 28, 0.88)';
  ctx.strokeStyle = '#E5B94C';
  ctx.lineWidth = 2.6 * s;
  ctx.beginPath();
  ctx.roundRect(x, y, boxW, boxH, boxH / 2);
  ctx.fill();
  ctx.stroke();

  ctx.fillStyle = '#FFFDF7';
  ctx.textBaseline = 'middle';
  ctx.textAlign = 'left';
  ctx.fillText(text, x + padX, y + boxH / 2 + 1 * s);
  ctx.restore();
}

function drawHeroCallout(ctx, W, H, text, accent, localT) {
  if (!text) return;
  const s = H / 1080;
  const pop = springPop(Math.min(1, Math.max(0, (localT - 0.35) * 2.2)));
  if (pop <= 0.01) return;

  ctx.save();
  ctx.translate(W - 50 * s, 72 * s);
  ctx.scale(pop, pop);
  const maxBoxW = W * 0.44;
  let px = Math.round(32 * s);
  while (px > Math.round(18 * s)) {
    ctx.font = `900 ${px}px "Segoe UI", Arial, sans-serif`;
    if (ctx.measureText(text).width + 44 * s <= maxBoxW) break;
    px -= 1;
  }
  const tw = ctx.measureText(text).width;
  const boxW = tw + 44 * s;
  const boxH = 62 * s;

  ctx.fillStyle = 'rgba(15, 23, 42, 0.90)';
  ctx.strokeStyle = accent || '#FACC15';
  ctx.lineWidth = 3.2 * s;
  ctx.beginPath();
  ctx.roundRect(-boxW, -boxH / 2, boxW, boxH, 16 * s);
  ctx.fill();
  ctx.stroke();

  ctx.fillStyle = accent || '#FACC15';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, -boxW / 2, 2 * s);
  ctx.restore();
}

// Cinematic Chapter Title Card (plays during scene.chapter_intro_sec at start of each new Chapter!)
function drawChapterIntroCard(ctx, W, H, scene, localT) {
  const dur = scene.chapter_intro_sec || 0;
  if (dur <= 0.05 || localT >= dur) return;
  const s = H / 1080;

  const fadeIn = Math.min(1, localT / 0.32);
  const fadeOut = Math.min(1, Math.max(0, (dur - localT) / 0.36));
  const alpha = easeOutCubic(Math.min(fadeIn, fadeOut));
  const lineGrow = easeOutCubic(Math.min(1, localT / 0.72));

  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.fillStyle = 'rgba(7, 11, 24, 0.86)';
  ctx.fillRect(0, 0, W, H);

  // Subtle golden radial glow behind title
  const rg = ctx.createRadialGradient(W / 2, H * 0.48, 30 * s, W / 2, H * 0.48, W * 0.42);
  rg.addColorStop(0, 'rgba(250, 204, 21, 0.14)');
  rg.addColorStop(1, 'rgba(7, 11, 24, 0)');
  ctx.fillStyle = rg;
  ctx.fillRect(0, 0, W, H);

  // Chapter Number Pill
  const badge = `CHƯƠNG ${String(scene.chapter_index || 1).padStart(2, '0')}`;
  ctx.font = `900 ${Math.round(34 * s)}px "Segoe UI", Arial, sans-serif`;
  const bw = ctx.measureText(badge).width + 64 * s;
  const bh = 62 * s;
  ctx.fillStyle = 'rgba(250, 204, 21, 0.14)';
  ctx.strokeStyle = '#FACC15';
  ctx.lineWidth = 3 * s;
  ctx.beginPath();
  ctx.roundRect((W - bw) / 2, H * 0.33, bw, bh, bh / 2);
  ctx.fill();
  ctx.stroke();

  ctx.fillStyle = '#FDE047';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(badge, W / 2, H * 0.33 + bh / 2 + 1 * s);

  // Main Chapter Headline
  const title = scene.chapter_intro_title || scene.chapter_label || '';
  ctx.fillStyle = '#FFFFFF';
  drawFittedText(ctx, title.toUpperCase(), W / 2, H * 0.49, W * 0.84, 72 * s, 38 * s, '900');

  // Animated expanding golden rule
  const ruleW = 460 * s * lineGrow;
  ctx.fillStyle = '#FACC15';
  ctx.fillRect((W - ruleW) / 2, H * 0.575, ruleW, 5 * s);

  // Subtitle
  if (scene.chapter_intro_subtitle) {
    ctx.fillStyle = '#CBD5E1';
    drawFittedText(ctx, scene.chapter_intro_subtitle, W / 2, H * 0.645, W * 0.78, 34 * s, 22 * s, '600');
  }

  ctx.restore();
}

// 5 Animated Ricks-Style Motion Graphics Infographics + YouTube End Screen!
function drawInfographicOverlay(ctx, W, H, info, localT, progress) {
  if (!info || !info.kind) return;
  const s = H / 1080;
  const pop = springPop(Math.min(1, Math.max(0, (localT - 0.35) * 1.8)));
  if (pop <= 0.02) return;

  ctx.save();

  if (info.kind === 'timeline') {
    // Compact dark glass timeline card positioned cleanly on upper-right (clear of left character!)
    const x = W * 0.47;
    const y = H * 0.20;
    const cw = W * 0.48;
    const ch = 260 * s;
    ctx.globalAlpha = Math.min(1, pop);
    ctx.fillStyle = 'rgba(10, 15, 30, 0.88)';
    ctx.strokeStyle = 'rgba(250, 204, 21, 0.65)';
    ctx.lineWidth = 3 * s;
    ctx.beginPath();
    ctx.roundRect(x, y, cw, ch, 22 * s);
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle = '#FDE047';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    drawFittedText(ctx, info.title || 'DÒNG THỜI GIAN THÁP EIFFEL', x + 32 * s, y + 44 * s, cw - 64 * s, 26 * s, 16 * s, '900');

    const nodes = info.nodes || [];
    const lineY = y + 126 * s;
    const padX = 74 * s;
    const spanW = cw - padX * 2;
    const progLine = easeOutCubic(Math.min(1, progress * 1.35));

    ctx.strokeStyle = 'rgba(148, 163, 184, 0.35)';
    ctx.lineWidth = 6 * s;
    ctx.beginPath();
    ctx.moveTo(x + padX, lineY);
    ctx.lineTo(x + padX + spanW, lineY);
    ctx.stroke();

    ctx.strokeStyle = '#FACC15';
    ctx.beginPath();
    ctx.moveTo(x + padX, lineY);
    ctx.lineTo(x + padX + spanW * progLine, lineY);
    ctx.stroke();

    nodes.forEach((nd, i) => {
      const frac = nodes.length > 1 ? i / (nodes.length - 1) : 0.5;
      const nx = x + padX + spanW * frac;
      const lit = progress >= frac * 0.68;
      ctx.fillStyle = lit ? (nd.accent || '#FACC15') : '#334155';
      ctx.strokeStyle = '#0F172A';
      ctx.lineWidth = 4 * s;
      ctx.beginPath();
      ctx.arc(nx, lineY, (lit ? 18 : 13) * s, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      ctx.textAlign = 'center';
      ctx.fillStyle = lit ? '#FFFFFF' : '#94A3B8';
      drawFittedText(ctx, nd.year || '', nx, lineY - 34 * s, 150 * s, 26 * s, 16 * s, '900');
      ctx.fillStyle = lit ? '#E2E8F0' : '#64748B';
      drawFittedText(ctx, nd.label || '', nx, lineY + 42 * s, 180 * s, 20 * s, 13 * s, '700');
      if (nd.sub) {
        ctx.fillStyle = nd.accent || '#FACC15';
        drawFittedText(ctx, nd.sub, nx, lineY + 70 * s, 180 * s, 17 * s, 12 * s, '700');
      }
    });
  } else if (info.kind === 'stat_card') {
    // Sleek right-side visual equation / stat card (positioned clear of center painting frame!)
    const x = W * 0.585;
    const y = H * 0.21;
    const cw = W * 0.375;
    const ch = 330 * s;
    ctx.globalAlpha = Math.min(1, pop);
    ctx.fillStyle = 'rgba(10, 15, 30, 0.94)';
    ctx.strokeStyle = info.accent || '#38BDF8';
    ctx.lineWidth = 3 * s;
    ctx.beginPath();
    ctx.roundRect(x, y, cw, ch, 22 * s);
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle = info.accent || '#38BDF8';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    drawFittedText(ctx, info.title || 'CƠ CHẾ LỪA ĐẢO', x + cw / 2, y + 48 * s, cw - 48 * s, 26 * s, 16 * s, '900');

    const steps = info.steps || [];
    steps.forEach((st, idx) => {
      const sy = y + (108 + idx * 72) * s;
      const lit = progress >= idx * 0.28;
      ctx.fillStyle = lit ? 'rgba(30, 41, 59, 0.95)' : 'rgba(15, 23, 42, 0.55)';
      ctx.strokeStyle = lit ? (st.accent || '#FACC15') : 'rgba(148,163,184,0.22)';
      ctx.lineWidth = 2.5 * s;
      ctx.beginPath();
      ctx.roundRect(x + 28 * s, sy - 26 * s, cw - 56 * s, 54 * s, 12 * s);
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = lit ? (st.accent || '#FFFFFF') : '#64748B';
      drawFittedText(ctx, st.text || '', x + cw / 2, sy + 1 * s, cw - 84 * s, 24 * s, 15 * s, '800');
    });
  } else if (info.kind === 'checklist') {
    // Animated numbered rules card on right (e.g. 10 Điều Răn của Lustig!)
    const x = W * 0.55;
    const y = H * 0.20;
    const cw = W * 0.40;
    const items = info.items || [];
    const ch = (96 + items.length * 76) * s;
    ctx.globalAlpha = Math.min(1, pop);
    ctx.fillStyle = 'rgba(10, 15, 30, 0.90)';
    ctx.strokeStyle = '#38BDF8';
    ctx.lineWidth = 3 * s;
    ctx.beginPath();
    ctx.roundRect(x, y, cw, ch, 22 * s);
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle = '#7DD3FC';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    drawFittedText(ctx, info.title || 'QUY TẮC VÀNG', x + 30 * s, y + 46 * s, cw - 60 * s, 26 * s, 16 * s, '900');

    items.forEach((item, idx) => {
      const iy = y + (108 + idx * 74) * s;
      const active = progress >= idx * 0.26;
      ctx.fillStyle = active ? '#22C55E' : '#334155';
      ctx.beginPath();
      ctx.arc(x + 48 * s, iy, 18 * s, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = '#FFFFFF';
      ctx.textAlign = 'center';
      ctx.font = `900 ${Math.round(20 * s)}px "Segoe UI", Arial, sans-serif`;
      ctx.fillText(active ? '✓' : String(idx + 1), x + 48 * s, iy + 1 * s);

      ctx.textAlign = 'left';
      ctx.fillStyle = active ? '#FFFFFF' : '#64748B';
      drawFittedText(ctx, item, x + 80 * s, iy + 1 * s, cw - 108 * s, 23 * s, 14 * s, '700');
    });
  } else if (info.kind === 'elimination_grid') {
    // 5 Tycoons compact upper-center bar: 4 crossed out in crimson, 1 glowing gold target!
    const items = info.items || [];
    const n = items.length || 5;
    const cardW = 208 * s;
    const gap = 18 * s;
    const totalW = n * cardW + (n - 1) * gap;
    const startX = (W - totalW) / 2;
    const y = 122 * s;
    const cardH = 132 * s;
    ctx.globalAlpha = Math.min(1, pop);

    items.forEach((it, idx) => {
      const cx = startX + idx * (cardW + gap);
      const isWinner = Boolean(it.winner);
      const revealed = progress >= 0.12 + idx * 0.13;
      ctx.fillStyle = isWinner && revealed ? 'rgba(113, 63, 18, 0.94)' : 'rgba(15, 23, 42, 0.90)';
      ctx.strokeStyle = isWinner && revealed ? '#FACC15' : (revealed ? '#EF4444' : 'rgba(148,163,184,0.4)');
      ctx.lineWidth = (isWinner && revealed ? 4 : 2.5) * s;
      ctx.beginPath();
      ctx.roundRect(cx, y, cardW, cardH, 14 * s);
      ctx.fill();
      ctx.stroke();

      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillStyle = isWinner && revealed ? '#FEF08A' : (revealed ? '#94A3B8' : '#E2E8F0');
      drawFittedText(ctx, it.name || `#${idx + 1}`, cx + cardW / 2, y + 48 * s, cardW - 22 * s, 23 * s, 14 * s, '900');

      ctx.fillStyle = isWinner && revealed ? '#4ADE80' : (revealed ? '#F87171' : '#94A3B8');
      drawFittedText(ctx, it.status || '', cx + cardW / 2, y + 92 * s, cardW - 22 * s, 19 * s, 13 * s, '700');

      // Animated red cross-out X for eliminated tycoons!
      if (!isWinner && revealed) {
        ctx.strokeStyle = 'rgba(239, 68, 68, 0.78)';
        ctx.lineWidth = 4.5 * s;
        ctx.beginPath();
        ctx.moveTo(cx + 16 * s, y + 16 * s);
        ctx.lineTo(cx + cardW - 16 * s, y + cardH - 16 * s);
        ctx.stroke();
      }
    });
  } else if (info.kind === 'three_pillars') {
    // Full-stage centered 3-pillar psychology synthesis board (S28 over blurred Paris map!)
    const pillars = info.pillars || [];
    const cw = 460 * s;
    const ch = 470 * s;
    const gap = 36 * s;
    const totalW = pillars.length * cw + Math.max(0, pillars.length - 1) * gap;
    const startX = (W - totalW) / 2;
    const y = H * 0.24;

    // Subtle dark scrim so 3 pillars stand out ultra-crisply over the blurred Paris map
    ctx.fillStyle = 'rgba(7, 11, 24, 0.56)';
    ctx.fillRect(0, 0, W, H);

    pillars.forEach((pl, idx) => {
      const px = startX + idx * (cw + gap);
      const threshold = idx === 0 ? 0.14 : (idx === 1 ? 0.42 : 0.68);
      const active = progress >= threshold;
      const pPop = springPop(Math.min(1, Math.max(0, (progress - threshold + 0.12) * 5.0)));
      const liftY = active ? -12 * s : 0;

      ctx.save();
      ctx.globalAlpha = active ? 1.0 : 0.48;
      ctx.translate(px + cw / 2, y + ch / 2 + liftY);
      ctx.scale(0.94 + 0.06 * pPop, 0.94 + 0.06 * pPop);

      ctx.fillStyle = 'rgba(13, 20, 38, 0.94)';
      ctx.strokeStyle = active ? (pl.accent || '#FACC15') : 'rgba(148,163,184,0.28)';
      ctx.lineWidth = (active ? 4.5 : 2.5) * s;
      ctx.beginPath();
      ctx.roundRect(-cw / 2, -ch / 2, cw, ch, 26 * s);
      ctx.fill();
      ctx.stroke();

      // Number circle
      ctx.fillStyle = active ? (pl.accent || '#FACC15') : '#334155';
      ctx.beginPath();
      ctx.arc(0, -ch / 2 + 78 * s, 42 * s, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = active ? '#0F172A' : '#CBD5E1';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.font = `900 ${Math.round(36 * s)}px "Segoe UI", Arial, sans-serif`;
      ctx.fillText(`0${idx + 1}`, 0, -ch / 2 + 80 * s);

      // Pillar Title
      ctx.fillStyle = active ? '#FFFFFF' : '#94A3B8';
      drawFittedText(ctx, pl.title || '', 0, -ch / 2 + 168 * s, cw - 54 * s, 36 * s, 22 * s, '900');

      // Accent divider
      ctx.fillStyle = pl.accent || '#FACC15';
      ctx.fillRect(-56 * s, -ch / 2 + 206 * s, 112 * s, 5 * s);

      // Description lines (up to 3 wrapped lines)
      const descLines = pl.lines || [];
      ctx.fillStyle = active ? '#E2E8F0' : '#64748B';
      descLines.forEach((ln, li) => {
        drawFittedText(ctx, ln, 0, -ch / 2 + (258 + li * 42) * s, cw - 54 * s, 26 * s, 17 * s, '600');
      });

      // Bottom tag
      if (pl.tag) {
        ctx.fillStyle = 'rgba(255,255,255,0.08)';
        ctx.beginPath();
        ctx.roundRect(-cw * 0.40, ch / 2 - 74 * s, cw * 0.80, 44 * s, 22 * s);
        ctx.fill();
        ctx.fillStyle = pl.accent || '#FDE047';
        drawFittedText(ctx, pl.tag, 0, ch / 2 - 51 * s, cw * 0.74, 21 * s, 14 * s, '800');
      }

      ctx.restore();
    });
  } else if (info.kind === 'end_screen') {
    // Dedicated YouTube End Screen Layout (last 14s — leaves 2 exact 16:9 YouTube Card safe zones!)
    ctx.fillStyle = 'rgba(6, 10, 22, 0.72)';
    ctx.fillRect(0, 0, W, H);

    // Top banner header
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillStyle = '#FACC15';
    drawFittedText(ctx, info.kicker || 'XEM TIẾP PHẦN ĐẤU TRÍ TIẾP THEO', W / 2, 116 * s, W * 0.82, 32 * s, 20 * s, '800');
    ctx.fillStyle = '#FFFFFF';
    drawFittedText(ctx, info.title || 'VICTOR LUSTIG VS TRÙM MAFIA AL CAPONE', W / 2, 182 * s, W * 0.86, 56 * s, 30 * s, '900');

    // Left & Right YouTube End Screen Video Card Safe Zones (matches YouTube Studio grid!)
    const slotW = 540 * s;
    const slotH = 304 * s;
    const slotY = 300 * s;
    const slots = [
      { x: 110 * s, label: info.left_slot || 'XEM TẬP TIẾP THEO', accent: '#EF4444' },
      { x: W - 110 * s - slotW, label: info.right_slot || 'DANH SÁCH PHÁT LỊCH SỬ 3D', accent: '#38BDF8' },
    ];
    for (const sl of slots) {
      ctx.fillStyle = 'rgba(15, 23, 42, 0.78)';
      ctx.strokeStyle = sl.accent;
      ctx.lineWidth = 4 * s;
      ctx.setLineDash([16 * s, 10 * s]);
      ctx.beginPath();
      ctx.roundRect(sl.x, slotY, slotW, slotH, 20 * s);
      ctx.fill();
      ctx.stroke();
      ctx.setLineDash([]);

      ctx.fillStyle = '#E2E8F0';
      drawFittedText(ctx, sl.label, sl.x + slotW / 2, slotY - 28 * s, slotW, 24 * s, 16 * s, '800');
    }

    // Center Subscribe Circle Ring Safe Zone
    const pulse = 1 + Math.sin(localT * 4.2) * 0.04;
    ctx.save();
    ctx.translate(W / 2, slotY + slotH / 2);
    ctx.scale(pulse, pulse);
    ctx.fillStyle = 'rgba(220, 38, 38, 0.18)';
    ctx.strokeStyle = '#FACC15';
    ctx.lineWidth = 5 * s;
    ctx.beginPath();
    ctx.arc(0, 0, 104 * s, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = '#FFFFFF';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    drawFittedText(ctx, 'ĐĂNG KÝ', 0, -14 * s, 170 * s, 30 * s, 18 * s, '900');
    ctx.fillStyle = '#FDE047';
    drawFittedText(ctx, 'KÊNH 3D', 0, 22 * s, 170 * s, 24 * s, 15 * s, '800');
    ctx.restore();

    // Bottom comment discussion prompt bar
    const ctaW = W * 0.74;
    const ctaH = 86 * s;
    const ctaX = (W - ctaW) / 2;
    const ctaY = H - 180 * s;
    ctx.fillStyle = 'rgba(15, 23, 42, 0.92)';
    ctx.strokeStyle = '#FACC15';
    ctx.lineWidth = 3 * s;
    ctx.beginPath();
    ctx.roundRect(ctaX, ctaY, ctaW, ctaH, 20 * s);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = '#FEF08A';
    drawFittedText(ctx, info.cta || 'Bình luận đoán thử: Lustig đã dùng chiêu gì để lấy $50.000 của Al Capone?', W / 2, ctaY + ctaH / 2 + 2 * s, ctaW - 54 * s, 28 * s, 17 * s, '800');
  }

  ctx.restore();
}

// Pre-build natural punctuated clause chunks per scene (NEVER splits mid-sentence awkwardly!)
const _chunkCache = new WeakMap();
function getNaturalSubtitleChunks(ctx, words, maxLinePx) {
  if (_chunkCache.has(words)) return _chunkCache.get(words);
  const chunks = [];
  let cur = [];
  let curW = 0;
  const spaceW = ctx.measureText(' ').width;

  const flush = () => {
    if (cur.length) {
      chunks.push(cur);
      cur = [];
      curW = 0;
    }
  };

  for (let i = 0; i < words.length; i++) {
    const wObj = words[i];
    const token = wObj.word || '';
    const tw = ctx.measureText(token).width;
    const nextW = cur.length ? curW + spaceW + tw : tw;

    if (cur.length >= 8 || (cur.length >= 4 && nextW > maxLinePx)) {
      flush();
    }
    cur.push({ ...wObj, globalIdx: i });
    curW = cur.length === 1 ? tw : curW + spaceW + tw;

    const endsSentence = /[.?!…:;]$/.test(token);
    const endsClause = /[,—–]$/.test(token);
    if (endsSentence || (endsClause && cur.length >= 4)) {
      flush();
    }
  }
  flush();

  // Merge tiny 1-2 word orphan chunk into previous chunk if previous didn't end a sentence and fits cleanly
  const merged = [];
  for (const ch of chunks) {
    if (merged.length > 0 && ch.length <= 2) {
      const prev = merged[merged.length - 1];
      const prevLast = prev[prev.length - 1].word || '';
      if (!/[.?!…]$/.test(prevLast) && prev.length + ch.length <= 9) {
        const joinedText = [...prev, ...ch].map((x) => x.word).join(' ');
        if (ctx.measureText(joinedText).width <= maxLinePx * 1.06) {
          merged[merged.length - 1] = [...prev, ...ch];
          continue;
        }
      }
    }
    merged.push(ch);
  }

  _chunkCache.set(words, merged);
  return merged;
}

function drawSyncedSubtitle(ctx, W, H, data, scene, timing, globalT) {
  if (data.burnSubtitles === false) return;
  if (scene.infographic && scene.infographic.kind === 'end_screen') return;
  const words = timing && timing.words ? timing.words : [];
  if (!words.length) return;
  if (globalT < timing.speech_start - 0.05 || globalT > timing.speech_end + 0.15) return;

  const s = H / 1080;
  const fontSize = Math.round(40 * s);
  ctx.save();
  ctx.font = `800 ${fontSize}px "Segoe UI", Arial, sans-serif`;

  const chunks = getNaturalSubtitleChunks(ctx, words, W * 0.72);
  let activeWordIdx = 0;
  for (let i = 0; i < words.length; i++) {
    if (globalT >= words[i].start - 0.03) activeWordIdx = i;
  }

  let activeChunk = chunks[0];
  for (const ch of chunks) {
    if (activeWordIdx >= ch[0].globalIdx && activeWordIdx <= ch[ch.length - 1].globalIdx) {
      activeChunk = ch;
      break;
    }
  }
  if (!activeChunk || !activeChunk.length) {
    ctx.restore();
    return;
  }

  const spaceW = ctx.measureText(' ').width;
  const widths = activeChunk.map((w) => ctx.measureText(w.word).width);
  const totalW = widths.reduce((a, b) => a + b, 0) + spaceW * Math.max(0, activeChunk.length - 1);

  const padX = 36 * s;
  const boxW = Math.min(W * 0.90, totalW + padX * 2);
  const boxH = 82 * s;
  const bx = (W - boxW) / 2;
  const by = H - 114 * s;

  ctx.fillStyle = 'rgba(7, 10, 22, 0.84)';
  ctx.strokeStyle = 'rgba(255, 255, 255, 0.18)';
  ctx.lineWidth = 2 * s;
  ctx.beginPath();
  ctx.roundRect(bx, by, boxW, boxH, 18 * s);
  ctx.fill();
  ctx.stroke();

  let curX = (W - totalW) / 2;
  const textY = by + boxH / 2 + 2 * s;
  ctx.textBaseline = 'middle';
  ctx.textAlign = 'left';

  for (let i = 0; i < activeChunk.length; i++) {
    const isCurrent = activeChunk[i].globalIdx === activeWordIdx;
    ctx.fillStyle = isCurrent ? '#FACC15' : '#FFFFFF';
    ctx.fillText(activeChunk[i].word, curX, textY);
    curX += widths[i] + spaceW;
  }
  ctx.restore();
}

function drawSceneTransition(ctx, W, H, scene, localT, duration) {
  const tIn = scene.transition_in || 'fade';
  const tOut = scene.transition_out || 'fade';
  const inDur = 0.24;
  const outDur = 0.22;

  ctx.save();
  // Opening transition
  if (tIn !== 'none' && localT < inDur) {
    const u = Math.max(0, Math.min(1, localT / inDur));
    if (tIn === 'fade') {
      ctx.fillStyle = `rgba(8, 11, 24, ${(1 - u) * 0.88})`;
      ctx.fillRect(0, 0, W, H);
    } else if (tIn === 'whip_left' || tIn === 'whip_right') {
      const dir = tIn === 'whip_left' ? -1 : 1;
      const offset = dir * u * W;
      ctx.fillStyle = '#090D1B';
      ctx.fillRect(offset, 0, W, H);
      ctx.fillStyle = '#FACC15';
      ctx.fillRect(dir < 0 ? offset + W - 8 : offset, 0, 8, H);
    } else if (tIn === 'iris') {
      const r = Math.max(10, Math.hypot(W, H) * 0.65 * easeOutCubic(u));
      ctx.fillStyle = '#080B18';
      ctx.beginPath();
      ctx.rect(0, 0, W, H);
      ctx.arc(W / 2, H / 2, r, 0, Math.PI * 2, true);
      ctx.fill('evenodd');
    }
  }

  // Closing transition
  const rem = duration - localT;
  if (tOut !== 'none' && rem < outDur && rem >= 0) {
    const u = Math.max(0, Math.min(1, 1 - rem / outDur));
    if (tOut === 'fade') {
      ctx.fillStyle = `rgba(8, 11, 24, ${u * 0.82})`;
      ctx.fillRect(0, 0, W, H);
    } else if (tOut === 'whip_left' || tOut === 'whip_right') {
      const dir = tOut === 'whip_left' ? -1 : 1;
      const startX = dir < 0 ? W * (1 - u) : -W * (1 - u);
      ctx.fillStyle = '#090D1B';
      ctx.fillRect(startX, 0, W, H);
    } else if (tOut === 'iris') {
      const r = Math.max(10, Math.hypot(W, H) * 0.65 * (1 - u));
      ctx.fillStyle = '#080B18';
      ctx.beginPath();
      ctx.rect(0, 0, W, H);
      ctx.arc(W / 2, H / 2, r, 0, Math.PI * 2, true);
      ctx.fill('evenodd');
    }
  }
  ctx.restore();
}

export function drawRicksWorldLayer(ctx, W, H, data, scene, timing, sceneIdx, localT, progress, globalT, beat) {
  const speechState = isWordActiveAt(timing, globalT);
  const overrides = (beat && beat.char_overrides) || {};
  const chars = scene.characters || [];

  chars.forEach((origCh, cIdx) => {
    const ov = overrides[origCh.char_id] || null;
    const ch = ov ? { ...origCh, ...ov } : origCh;
    drawRicksCharacter(ctx, ch, cIdx, W, H, localT, globalT, speechState);
  });

  if (scene.foreground_desk) {
    drawForegroundDesk(ctx, W, H, scene.foreground_desk_theme || 'mahogany');
  }
}

export function drawRicksHudLayer(ctx, W, H, data, scene, timing, sceneIdx, localT, duration, progress, globalT, inIntro) {
  // Subtle cinematic edge vignette
  const vig = ctx.createRadialGradient(W / 2, H / 2, H * 0.34, W / 2, H / 2, W * 0.74);
  vig.addColorStop(0, 'rgba(0,0,0,0)');
  vig.addColorStop(1, 'rgba(5,8,20,0.46)');
  ctx.fillStyle = vig;
  ctx.fillRect(0, 0, W, H);

  if (inIntro) {
    drawChapterIntroCard(ctx, W, H, scene, localT);
  } else {
    if (scene.infographic && scene.infographic.kind) {
      drawInfographicOverlay(ctx, W, H, scene.infographic, localT, progress);
    }
    if (!scene.infographic || scene.infographic.kind !== 'end_screen') {
      drawTopLeftPill(ctx, W, H, scene.pill_badge);
      if (scene.hero_callout) {
        drawHeroCallout(ctx, W, H, scene.hero_callout, scene.hero_callout_accent, localT);
      }
      drawSyncedSubtitle(ctx, W, H, data, scene, timing, globalT);
    }
  }

  // Subtle thin chapter progress bar along the bottom edge
  const totalP = Math.max(0, Math.min(1, globalT / Math.max(0.01, data.totalDuration)));
  ctx.fillStyle = 'rgba(255,255,255,0.14)';
  ctx.fillRect(0, H - 6, W, 6);
  ctx.fillStyle = '#FACC15';
  ctx.fillRect(0, H - 6, W * totalP, 6);

  drawSceneTransition(ctx, W, H, scene, localT, duration);
}

// Backward-compatible wrapper
export function drawRicksCompositeLayer(ctx, W, H, data, scene, timing, sceneIdx, localT, progress, globalT) {
  const duration = Math.max(0.001, timing.duration || 1);
  drawRicksWorldLayer(ctx, W, H, data, scene, timing, sceneIdx, localT, progress, globalT, null);
  drawRicksHudLayer(ctx, W, H, data, scene, timing, sceneIdx, localT, duration, progress, globalT, false);
}

export function drawCoverPosterLayer(ctx, W, H, data, coverScene, variant) {
  const s = H / 1080;
  const v = variant || {};
  const kicker = v.kicker || data.thumbnailKicker || 'PARIS · 1925';
  const line1 = v.headline || data.thumbnailHeadline || 'BÁN THÁP EIFFEL';
  const line2 = v.subline || data.thumbnailSubline || 'VÀ BÁN LẦN HAI!';
  const ribbonText = v.ribbon || '7.300 TẤN SẮT · CÓ THẬT 100%';
  const ribbonBg = v.ribbonBg || '#DC2626';

  // Left dark readability gradient (keeps right side + center landmark luminous!)
  const grad = ctx.createLinearGradient(0, 0, W * 0.72, 0);
  grad.addColorStop(0, 'rgba(6, 10, 24, 0.94)');
  grad.addColorStop(0.58, 'rgba(6, 10, 24, 0.62)');
  grad.addColorStop(1, 'rgba(6, 10, 24, 0.08)');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, W, H);

  // Warm rim backlight behind hero character on right so character pops strongly!
  const heroGlow = ctx.createRadialGradient(W * 0.78, H * 0.64, 30 * s, W * 0.78, H * 0.64, 340 * s);
  heroGlow.addColorStop(0, v.heroGlow || 'rgba(250, 204, 21, 0.34)');
  heroGlow.addColorStop(1, 'rgba(250, 204, 21, 0)');
  ctx.fillStyle = heroGlow;
  ctx.fillRect(W * 0.45, 0, W * 0.55, H);

  const baseChar = v.hero_char_override
    ? v.hero_char_override
    : (coverScene.characters && coverScene.characters.length > 0 ? coverScene.characters[0] : null);

  if (baseChar) {
    const hero = {
      ...baseChar,
      screen_x: 0.79,
      screen_y: 0.94,
      scale: 1.54,
      walk_from_x: null,
      facing: 'left',
      expression: v.expression || baseChar.expression || 'smug',
      gesture: 'hold_prop',
      enter_from: 'none',
    };
    drawRicksCharacter(ctx, hero, 0, W, H, 2.0, 2.0, { speaking: false, wordIndex: -1, word: '' });
  }

  drawTopLeftPill(ctx, W, H, kicker);

  ctx.save();
  ctx.textAlign = 'left';
  ctx.textBaseline = 'top';

  const hx = 68 * s;
  const maxTextW = W * 0.59;
  let f1 = Math.round(124 * s);
  while (f1 > 64 * s) {
    ctx.font = `900 ${f1}px "Segoe UI", Arial, sans-serif`;
    if (ctx.measureText(line1).width <= maxTextW) break;
    f1 -= Math.round(4 * s);
  }
  ctx.lineWidth = 14 * s;
  ctx.strokeStyle = '#090D1B';
  ctx.lineJoin = 'round';

  ctx.strokeText(line1, hx, 248 * s);
  ctx.fillStyle = '#FFFFFF';
  ctx.fillText(line1, hx, 248 * s);

  let f2 = Math.round(86 * s);
  while (f2 > 48 * s) {
    ctx.font = `900 ${f2}px "Segoe UI", Arial, sans-serif`;
    if (ctx.measureText(line2).width <= maxTextW) break;
    f2 -= Math.round(3 * s);
  }
  ctx.strokeText(line2, hx, 412 * s);
  ctx.fillStyle = '#FACC15';
  ctx.fillText(line2, hx, 412 * s);

  ctx.font = `900 ${Math.round(42 * s)}px "Segoe UI", Arial, sans-serif`;
  const rtw = ctx.measureText(ribbonText).width;
  const rBoxW = Math.min(maxTextW, rtw + 64 * s);
  ctx.fillStyle = ribbonBg;
  ctx.beginPath();
  ctx.roundRect(hx, 558 * s, rBoxW, 88 * s, 16 * s);
  ctx.fill();
  ctx.strokeStyle = '#FCA5A5';
  ctx.lineWidth = 4 * s;
  ctx.stroke();

  ctx.fillStyle = '#FFFFFF';
  ctx.textBaseline = 'middle';
  drawFittedText(ctx, ribbonText, hx + 32 * s, 602 * s, rBoxW - 64 * s, 42 * s, 24 * s, '900');

  ctx.restore();
}
