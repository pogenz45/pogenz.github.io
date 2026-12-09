// 2D Ricks-Style Code-Drawn Characters, In-World Props, Top-Left Pill & WordBoundary Subtitles
// Crisp foreground composite layer over slightly blurred Three.js 3D world

const INK = '#161822';

function springPop(t) {
  if (t <= 0) return 0;
  if (t >= 1) return 1;
  return 1 - Math.exp(-8 * t) * Math.cos(11 * t);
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

function drawInWorldProp(ctx, propKind, title, subtitle, x, y, s, localT) {
  ctx.save();
  ctx.translate(x, y);

  if (propKind === 'newspaper') {
    const tilt = Math.sin(localT * 2.4) * 0.035;
    ctx.rotate(tilt);
    const pw = 112 * s;
    const ph = 132 * s;
    ctx.fillStyle = '#F7F1E1';
    ctx.strokeStyle = INK;
    ctx.lineWidth = 4 * s;
    ctx.beginPath();
    ctx.roundRect(-pw / 2, -ph / 2, pw, ph, 5 * s);
    ctx.fill();
    ctx.stroke();

    // Masthead banner
    ctx.fillStyle = '#1E2433';
    ctx.fillRect(-pw / 2 + 8 * s, -ph / 2 + 10 * s, pw - 16 * s, 22 * s);
    ctx.fillStyle = '#FFFDF7';
    ctx.font = `900 ${Math.round(14 * s)}px Georgia, serif`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(title || 'LE MATIN', 0, -ph / 2 + 21 * s);

    // Red urgent subhead
    ctx.fillStyle = '#B91C1C';
    ctx.font = `800 ${Math.round(11 * s)}px "Segoe UI", Arial, sans-serif`;
    ctx.fillText(subtitle || 'BÁN THÁP EIFFEL?', 0, -ph / 2 + 44 * s);

    // Subtle animated page-flip corner fold!
    const fold = (Math.sin(localT * 3.8) * 0.5 + 0.5) * 14 * s;
    ctx.fillStyle = '#E5D8BA';
    ctx.beginPath();
    ctx.moveTo(pw / 2 - fold, ph / 2);
    ctx.lineTo(pw / 2, ph / 2 - fold);
    ctx.lineTo(pw / 2, ph / 2);
    ctx.closePath();
    ctx.fill();

    // Faux newsprint columns
    ctx.strokeStyle = '#6B7280';
    ctx.lineWidth = 2.4 * s;
    for (let row = 0; row < 6; row++) {
      const ly = -ph / 2 + (58 + row * 11) * s;
      ctx.beginPath();
      ctx.moveTo(-pw / 2 + 12 * s, ly);
      ctx.lineTo(pw / 2 - 12 * s, ly);
      ctx.stroke();
    }
  } else if (propKind === 'cash_stack') {
    // Animated fluttering Franc banknotes fanning out (center bill drawn last on top!)
    const fanOrder = [-2, 2, -1, 1, 0];
    for (const b of fanOrder) {
      ctx.save();
      const flutter = Math.sin(localT * 5.2 + b) * 0.05;
      ctx.rotate(b * 0.15 + flutter);
      ctx.translate(b * 11 * s, -Math.abs(b) * 3 * s);
      ctx.fillStyle = b === 0 ? '#ECFCCB' : '#D9F99D';
      ctx.strokeStyle = '#14532D';
      ctx.lineWidth = 3.2 * s;
      ctx.beginPath();
      ctx.roundRect(-58 * s, -28 * s, 116 * s, 56 * s, 7 * s);
      ctx.fill();
      ctx.stroke();
      if (b === 0) {
        ctx.fillStyle = '#15803D';
        ctx.font = `900 ${Math.round(14 * s)}px "Segoe UI", Arial, sans-serif`;
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(title || '1000 F', 0, -4 * s);
      }
      ctx.restore();
    }
  } else if (propKind === 'wanted_poster') {
    const pw = 118 * s;
    const ph = 144 * s;
    ctx.fillStyle = '#FEF3C7';
    ctx.strokeStyle = INK;
    ctx.lineWidth = 4 * s;
    ctx.beginPath();
    ctx.roundRect(-pw / 2, -ph / 2, pw, ph, 6 * s);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = '#DC2626';
    ctx.fillRect(-pw / 2 + 8 * s, -ph / 2 + 8 * s, pw - 16 * s, 24 * s);
    ctx.fillStyle = '#FFFFFF';
    ctx.font = `900 ${Math.round(14 * s)}px "Segoe UI", Arial, sans-serif`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(title || 'TRUY NÃ', 0, -ph / 2 + 20 * s);
    ctx.fillStyle = '#FFFFFF';
    ctx.strokeStyle = INK;
    ctx.lineWidth = 2.8 * s;
    ctx.beginPath();
    ctx.arc(0, 6 * s, 24 * s, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = '#161822';
    ctx.font = `800 ${Math.round(11 * s)}px "Segoe UI", Arial, sans-serif`;
    ctx.fillText(subtitle || 'VICTOR LUSTIG', 0, ph / 2 - 22 * s);
  } else if (propKind === 'magnifying_glass') {
    const sway = Math.sin(localT * 3.5) * 0.22;
    ctx.rotate(sway);
    ctx.strokeStyle = '#78350F';
    ctx.lineWidth = 10 * s;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(18 * s, 18 * s);
    ctx.lineTo(52 * s, 52 * s);
    ctx.stroke();
    ctx.fillStyle = 'rgba(186, 230, 253, 0.45)';
    ctx.strokeStyle = '#D97706';
    ctx.lineWidth = 7 * s;
    ctx.beginPath();
    ctx.arc(0, 0, 32 * s, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
  } else if (propKind === 'decree') {
    const pw = 108 * s;
    const ph = 128 * s;
    ctx.fillStyle = '#FBF2DC';
    ctx.strokeStyle = INK;
    ctx.lineWidth = 4 * s;
    ctx.beginPath();
    ctx.roundRect(-pw / 2, -ph / 2, pw, ph, 6 * s);
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle = '#1F2937';
    ctx.font = `800 ${Math.round(12 * s)}px Georgia, serif`;
    ctx.textAlign = 'center';
    ctx.fillText(title || 'HỒ SƠ MẬT', 0, -ph / 2 + 26 * s);

    ctx.strokeStyle = '#9CA3AF';
    ctx.lineWidth = 2.5 * s;
    for (let i = 0; i < 4; i++) {
      const ly = -ph / 2 + (44 + i * 12) * s;
      ctx.beginPath();
      ctx.moveTo(-pw * 0.36, ly);
      ctx.lineTo(pw * 0.36, ly);
      ctx.stroke();
    }

    // Red wax seal
    ctx.fillStyle = '#DC2626';
    ctx.beginPath();
    ctx.arc(0, ph * 0.25, 16 * s, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#7F1D1D';
    ctx.lineWidth = 3 * s;
    ctx.stroke();
  } else if (propKind === 'briefcase') {
    const bw = 124 * s;
    const bh = 88 * s;
    // Handle
    ctx.strokeStyle = INK;
    ctx.lineWidth = 6 * s;
    ctx.beginPath();
    ctx.arc(0, -bh / 2, 18 * s, Math.PI, 0);
    ctx.stroke();

    ctx.fillStyle = '#6B381B';
    ctx.strokeStyle = INK;
    ctx.lineWidth = 4.5 * s;
    ctx.beginPath();
    ctx.roundRect(-bw / 2, -bh / 2, bw, bh, 10 * s);
    ctx.fill();
    ctx.stroke();

    // Gold clasps + amount badge
    ctx.fillStyle = '#FACC15';
    ctx.fillRect(-bw * 0.32, -bh / 2 + 12 * s, 14 * s, 16 * s);
    ctx.fillRect(bw * 0.32 - 14 * s, -bh / 2 + 12 * s, 14 * s, 16 * s);

    ctx.fillStyle = '#FEF08A';
    ctx.font = `900 ${Math.round(14 * s)}px "Segoe UI", Arial, sans-serif`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(title || '70.000 F', 0, 8 * s);
  } else if (propKind === 'stamp') {
    const pop = springPop(Math.min(1, Math.max(0, (localT - 0.5) * 2.2)));
    const sc = (2.1 - 1.1 * pop) * s;
    ctx.scale(sc, sc);
    ctx.rotate(-0.22);
    ctx.fillStyle = 'rgba(220, 38, 38, 0.92)';
    ctx.strokeStyle = '#FCA5A5';
    ctx.lineWidth = 5;
    ctx.beginPath();
    ctx.roundRect(-130, -36, 260, 72, 12);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = '#FFFFFF';
    ctx.font = '900 30px "Segoe UI", Arial, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(title || 'BÁN LẦN 2!', 0, 2);
  }

  ctx.restore();
}

function drawRicksCharacter(ctx, ch, W, H, localT, globalT, speechState) {
  const s = (ch.scale || 1.0) * (H / 1080);
  let cx = ch.screen_x * W;
  let isWalking = false;

  // Smooth walking arrival cycle if walk_from_x is set!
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

  const walkBob = isWalking ? Math.abs(Math.sin(globalT * 9.0)) * 9 * s : 0;
  const footY = ch.screen_y * H - walkBob;
  const breathe = Math.sin(globalT * 2.6 + cx * 0.01) * 3.5 * s;
  const dir = ch.facing === 'left' ? -1 : 1;

  // Proportions following Ricks Clips Rule #4:
  // Total height ~390s; Head radius ~66s (diameter 132s = 1/3 total height!)
  const legLen = 88 * s;
  const torsoH = 148 * s;
  const torsoW = 104 * s;
  const headR = 66 * s;

  const hipY = footY - legLen;
  const shoulderY = hipY - torsoH + breathe;
  const headY = shoulderY - headR * 0.72;

  ctx.save();

  // 1. Colored cast shadow ellipse beneath feet (never pure black!)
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

  // 3. Tailored Coat + Gold Waistcoat + Collar + Tie (rich 2D cartoon polish)
  ctx.fillStyle = ch.coat_color || '#1E3A5F';
  ctx.strokeStyle = INK;
  ctx.lineWidth = 5.5 * s;
  ctx.beginPath();
  ctx.roundRect(cx - torsoW / 2, shoulderY, torsoW, torsoH + 14 * s, [38 * s, 38 * s, 14 * s, 14 * s]);
  ctx.fill();
  ctx.stroke();

  // Inner waistcoat V-panel
  ctx.fillStyle = ch.vest_color || '#D9A441';
  ctx.beginPath();
  ctx.moveTo(cx - 24 * s, shoulderY + 12 * s);
  ctx.lineTo(cx + 24 * s, shoulderY + 12 * s);
  ctx.lineTo(cx + 18 * s, hipY + 8 * s);
  ctx.lineTo(cx - 18 * s, hipY + 8 * s);
  ctx.closePath();
  ctx.fill();
  ctx.stroke();

  // Crisp white shirt triangle + necktie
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

  // Gold buttons
  ctx.fillStyle = '#FDE047';
  for (const by of [shoulderY + 84 * s, shoulderY + 114 * s]) {
    ctx.beginPath();
    ctx.arc(cx, by, 4.5 * s, 0, Math.PI * 2);
    ctx.fill();
  }

  // 4. Articulated thin stick arms (back arm + front arm)
  const armWave = Math.sin(globalT * 3.4) * 10 * s;
  const shL = { x: cx - torsoW * 0.48, y: shoulderY + 34 * s };
  const shR = { x: cx + torsoW * 0.48, y: shoulderY + 34 * s };

  let handL = { x: shL.x - 24 * s, y: shL.y + 82 * s + armWave * 0.4 };
  let handR = { x: shR.x + 24 * s, y: shR.y + 82 * s - armWave * 0.4 };

  if (ch.gesture === 'hold_prop') {
    handL = { x: cx - 44 * s, y: shoulderY + 86 * s };
    handR = { x: cx + 44 * s, y: shoulderY + 86 * s };
  } else if (ch.gesture === 'point_up') {
    handR = { x: shR.x + 56 * s * dir, y: shoulderY - 38 * s + armWave * 0.6 };
    handL = { x: shL.x - 18 * s, y: shL.y + 74 * s };
  } else if (ch.gesture === 'open_hands') {
    handL = { x: shL.x - 62 * s, y: shoulderY + 32 * s + armWave * 0.5 };
    handR = { x: shR.x + 62 * s, y: shoulderY + 26 * s - armWave * 0.5 };
  } else if (ch.gesture === 'shock_raise') {
    handL = { x: shL.x - 42 * s, y: headY + 12 * s + armWave * 0.6 };
    handR = { x: shR.x + 42 * s, y: headY + 12 * s - armWave * 0.6 };
  } else if (ch.gesture === 'thinking') {
    handR = { x: cx + 16 * s * dir, y: headY + headR * 0.72 };
    handL = { x: shL.x - 20 * s, y: shL.y + 78 * s };
  }

  ctx.strokeStyle = INK;
  ctx.lineWidth = 6 * s;
  ctx.lineCap = 'round';
  // Left arm
  ctx.beginPath();
  ctx.moveTo(shL.x, shL.y);
  ctx.quadraticCurveTo((shL.x + handL.x) / 2 - 14 * s, (shL.y + handL.y) / 2 + 12 * s, handL.x, handL.y);
  ctx.stroke();
  // Right arm
  ctx.beginPath();
  ctx.moveTo(shR.x, shR.y);
  ctx.quadraticCurveTo((shR.x + handR.x) / 2 + 14 * s, (shR.y + handR.y) / 2 + 12 * s, handR.x, handR.y);
  ctx.stroke();

  // 5. Pure White Round Head (Ricks Clips signature!)
  ctx.fillStyle = '#FFFDF9';
  ctx.strokeStyle = INK;
  ctx.lineWidth = 5.5 * s;
  ctx.beginPath();
  ctx.ellipse(cx, headY, headR * 1.08, headR, 0, 0, Math.PI * 2);
  ctx.fill();

  // Subtle lower crescent shading for tactile 3D polish
  ctx.save();
  ctx.clip();
  ctx.fillStyle = 'rgba(180, 190, 220, 0.25)';
  ctx.beginPath();
  ctx.ellipse(cx - 8 * s, headY + headR * 0.72, headR * 1.2, headR * 0.55, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();

  ctx.strokeStyle = INK;
  ctx.lineWidth = 5.5 * s;
  ctx.beginPath();
  ctx.ellipse(cx, headY, headR * 1.08, headR, 0, 0, Math.PI * 2);
  ctx.stroke();

  // Soft blush cheeks
  ctx.fillStyle = 'rgba(244, 114, 114, 0.22)';
  ctx.beginPath();
  ctx.ellipse(cx - 34 * s, headY + 12 * s, 11 * s, 6.5 * s, 0, 0, Math.PI * 2);
  ctx.ellipse(cx + 34 * s, headY + 12 * s, 11 * s, 6.5 * s, 0, 0, Math.PI * 2);
  ctx.fill();

  // Eyes (with periodic natural blink)
  const blink = (globalT % 3.8) > 3.66;
  const eyeOffsetX = dir * 6 * s;
  const eyeY = headY - 4 * s;
  ctx.fillStyle = INK;
  ctx.strokeStyle = INK;
  ctx.lineWidth = 4 * s;

  for (const ex of [cx - 21 * s + eyeOffsetX, cx + 21 * s + eyeOffsetX]) {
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
      // Tiny sparkle glint
      ctx.fillStyle = '#FFFFFF';
      ctx.beginPath();
      ctx.arc(ex - 2 * s, eyeY - 2 * s, 2 * s, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = INK;
    }
  }

  // Spectacles if enabled (e.g. André Poisson)
  if (ch.glasses) {
    ctx.strokeStyle = '#B45309';
    ctx.lineWidth = 3.2 * s;
    for (const ex of [cx - 21 * s + eyeOffsetX, cx + 21 * s + eyeOffsetX]) {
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

  // Handlebar Mustache (Victor Lustig!)
  const mouthY = headY + 26 * s;
  if (ch.mustache) {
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

  // WordBoundary Lip-Sync Mouth!
  const isSpeakingNow = ch.speaking && speechState.speaking;
  ctx.fillStyle = '#7F1D1D';
  ctx.strokeStyle = INK;
  ctx.lineWidth = 3.5 * s;
  if (isSpeakingNow) {
    const openAmt = 6 * s + Math.abs(Math.sin(globalT * 24)) * 9 * s;
    ctx.beginPath();
    ctx.ellipse(cx + eyeOffsetX, mouthY + 5 * s, 11 * s, openAmt, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
  } else if (ch.expression === 'suspicious') {
    ctx.beginPath();
    ctx.moveTo(cx - 13 * s + eyeOffsetX, mouthY + 6 * s);
    ctx.lineTo(cx + 13 * s + eyeOffsetX, mouthY + 1 * s);
    ctx.stroke();
  } else if (ch.expression === 'shocked') {
    ctx.beginPath();
    ctx.ellipse(cx + eyeOffsetX, mouthY + 6 * s, 10 * s, 13 * s, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
  } else if (ch.expression === 'smug') {
    ctx.beginPath();
    ctx.moveTo(cx - 12 * s + eyeOffsetX, mouthY + 4 * s);
    ctx.quadraticCurveTo(cx + 4 * s + eyeOffsetX, mouthY + 12 * s, cx + 17 * s + eyeOffsetX, mouthY + 1 * s);
    ctx.stroke();
  } else {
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
    // Brim
    ctx.beginPath();
    ctx.roundRect(cx - 72 * s, hatBaseY - 6 * s, 144 * s, 16 * s, 8 * s);
    ctx.fill();
    ctx.stroke();
    // Tall crown
    ctx.beginPath();
    ctx.roundRect(cx - 46 * s, hatBaseY - 76 * s, 92 * s, 72 * s, [10 * s, 10 * s, 2 * s, 2 * s]);
    ctx.fill();
    ctx.stroke();
    // Ribbon band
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
    ctx.ellipse(cx, hatBaseY + 2 * s, 84 * s, 16 * s, -0.05, 0, Math.PI * 2);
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

  // 7. In-World Held Prop + Round Hands on top
  if (ch.prop && ch.prop !== 'none') {
    const px = ch.prop === 'stamp' ? cx + dir * 240 * s : cx + dir * 2 * s;
    const py = ch.prop === 'stamp' ? shoulderY - 20 * s : shoulderY + 84 * s;
    drawInWorldProp(ctx, ch.prop, ch.prop_title, ch.prop_subtitle, px, py, s, localT);
  }

  // Round hands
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

function drawTopLeftPill(ctx, W, H, text) {
  if (!text) return;
  const s = H / 1080;
  ctx.save();
  ctx.font = `700 ${Math.round(30 * s)}px "Segoe UI", Arial, sans-serif`;
  const padX = 30 * s;
  const tw = ctx.measureText(text).width;
  const boxW = tw + padX * 2;
  const boxH = 62 * s;
  const x = 52 * s;
  const y = 44 * s;

  ctx.fillStyle = 'rgba(10, 14, 28, 0.86)';
  ctx.strokeStyle = '#E5B94C';
  ctx.lineWidth = 2.6 * s;
  ctx.beginPath();
  ctx.roundRect(x, y, boxW, boxH, boxH / 2);
  ctx.fill();
  ctx.stroke();

  ctx.fillStyle = '#FFFDF7';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, x + padX, y + boxH / 2 + 1 * s);
  ctx.restore();
}

function drawHeroCallout(ctx, W, H, text, accent, localT) {
  if (!text) return;
  const s = H / 1080;
  const pop = springPop(Math.min(1, Math.max(0, (localT - 0.35) * 2.2)));
  if (pop <= 0.01) return;

  ctx.save();
  ctx.translate(W - 56 * s, 76 * s);
  ctx.scale(pop, pop);
  ctx.font = `900 ${Math.round(34 * s)}px "Segoe UI", Arial, sans-serif`;
  const tw = ctx.measureText(text).width;
  const boxW = tw + 46 * s;
  const boxH = 66 * s;

  ctx.fillStyle = 'rgba(15, 23, 42, 0.90)';
  ctx.strokeStyle = accent || '#FACC15';
  ctx.lineWidth = 3.5 * s;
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

function drawSyncedSubtitle(ctx, W, H, scene, timing, globalT) {
  const words = timing && timing.words ? timing.words : [];
  if (!words.length) return;
  if (globalT < timing.speech_start - 0.05 || globalT > timing.speech_end + 0.15) return;

  // Group words into crisp 8-word subtitle chunks
  const chunkSize = 8;
  let activeIdx = 0;
  for (let i = 0; i < words.length; i++) {
    if (globalT >= words[i].start - 0.03) activeIdx = i;
  }
  const chunkStart = Math.floor(activeIdx / chunkSize) * chunkSize;
  const chunk = words.slice(chunkStart, chunkStart + chunkSize);

  const s = H / 1080;
  const fontSize = Math.round(40 * s);
  ctx.save();
  ctx.font = `800 ${fontSize}px "Segoe UI", Arial, sans-serif`;

  const spaceW = ctx.measureText(' ').width;
  const widths = chunk.map((w) => ctx.measureText(w.word).width);
  const totalW = widths.reduce((a, b) => a + b, 0) + spaceW * Math.max(0, chunk.length - 1);

  const padX = 36 * s;
  const boxW = Math.min(W * 0.90, totalW + padX * 2);
  const boxH = 82 * s;
  const bx = (W - boxW) / 2;
  const by = H - 114 * s;

  ctx.fillStyle = 'rgba(7, 10, 22, 0.80)';
  ctx.strokeStyle = 'rgba(255, 255, 255, 0.16)';
  ctx.lineWidth = 2 * s;
  ctx.beginPath();
  ctx.roundRect(bx, by, boxW, boxH, 18 * s);
  ctx.fill();
  ctx.stroke();

  let curX = (W - totalW) / 2;
  const textY = by + boxH / 2 + 2 * s;
  ctx.textBaseline = 'middle';
  ctx.textAlign = 'left';

  for (let i = 0; i < chunk.length; i++) {
    const globalWordIdx = chunkStart + i;
    const isCurrent = globalWordIdx === activeIdx;
    ctx.fillStyle = isCurrent ? '#FACC15' : '#FFFFFF';
    ctx.fillText(chunk[i].word, curX, textY);
    curX += widths[i] + spaceW;
  }
  ctx.restore();
}

export function drawRicksCompositeLayer(ctx, W, H, data, scene, timing, sceneIdx, localT, progress, globalT) {
  // Subtle cinematic edge vignette
  const vig = ctx.createRadialGradient(W / 2, H / 2, H * 0.32, W / 2, H / 2, W * 0.72);
  vig.addColorStop(0, 'rgba(0,0,0,0)');
  vig.addColorStop(1, 'rgba(5,8,20,0.46)');
  ctx.fillStyle = vig;
  ctx.fillRect(0, 0, W, H);

  const speechState = isWordActiveAt(timing, globalT);

  // Draw foreground 2D Ricks-Style Characters
  const chars = scene.characters || [];
  for (const ch of chars) {
    drawRicksCharacter(ctx, ch, W, H, localT, globalT, speechState);
  }

  // Top-left dark pill with gold border (exact Ricks Clips / @chuyenlanhanloai aesthetic)
  drawTopLeftPill(ctx, W, H, scene.pill_badge);

  // Top-right hero callout if present
  if (scene.hero_callout) {
    drawHeroCallout(ctx, W, H, scene.hero_callout, scene.hero_callout_accent, localT);
  }

  // Clean WordBoundary synchronized subtitle bar
  drawSyncedSubtitle(ctx, W, H, scene, timing, globalT);

  // Subtle thin chapter progress bar along the bottom edge
  const totalP = Math.max(0, Math.min(1, globalT / Math.max(0.01, data.totalDuration)));
  ctx.fillStyle = 'rgba(255,255,255,0.14)';
  ctx.fillRect(0, H - 6, W, 6);
  ctx.fillStyle = '#FACC15';
  ctx.fillRect(0, H - 6, W * totalP, 6);

  // Smooth fade-in/fade-out at scene boundaries
  if (localT < 0.18) {
    ctx.fillStyle = `rgba(8, 11, 24, ${(1 - localT / 0.18) * 0.65})`;
    ctx.fillRect(0, 0, W, H);
  }
}

export function drawCoverPosterLayer(ctx, W, H, data, coverScene, variant) {
  const s = H / 1080;
  const v = variant || {};
  const kicker = v.kicker || data.thumbnailKicker || 'PARIS · 1925';
  const line1 = v.headline || data.thumbnailHeadline || 'BÁN THÁP EIFFEL';
  const line2 = v.subline || data.thumbnailSubline || 'VÀ BÁN LẦN HAI!';
  const ribbonText = v.ribbon || '7.300 TẤN SẮT · CÓ THẬT 100%';
  const ribbonBg = v.ribbonBg || '#DC2626';

  const grad = ctx.createLinearGradient(0, 0, W * 0.72, 0);
  grad.addColorStop(0, 'rgba(8, 12, 28, 0.92)');
  grad.addColorStop(0.65, 'rgba(8, 12, 28, 0.58)');
  grad.addColorStop(1, 'rgba(8, 12, 28, 0.08)');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, W, H);

  if (coverScene.characters && coverScene.characters.length > 0) {
    const hero = {
      ...coverScene.characters[0],
      screen_x: 0.78,
      screen_y: 0.94,
      scale: 1.52,
      walk_from_x: null,
      expression: v.expression || 'smug',
      gesture: 'hold_prop',
      enter_from: 'none',
    };
    drawRicksCharacter(ctx, hero, W, H, 2.0, 2.0, { speaking: false, wordIndex: -1, word: '' });
  }

  drawTopLeftPill(ctx, W, H, kicker);

  ctx.save();
  ctx.textAlign = 'left';
  ctx.textBaseline = 'top';

  const hx = 68 * s;
  const maxTextW = W * 0.60;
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
  const rBoxW = rtw + 64 * s;
  ctx.fillStyle = ribbonBg;
  ctx.beginPath();
  ctx.roundRect(hx, 558 * s, rBoxW, 88 * s, 16 * s);
  ctx.fill();
  ctx.strokeStyle = '#FCA5A5';
  ctx.lineWidth = 4 * s;
  ctx.stroke();

  ctx.fillStyle = '#FFFFFF';
  ctx.textBaseline = 'middle';
  ctx.fillText(ribbonText, hx + 32 * s, 602 * s);

  ctx.restore();
}
