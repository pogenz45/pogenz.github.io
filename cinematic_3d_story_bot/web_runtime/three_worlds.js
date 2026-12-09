// Three.js 3D Stylized World Kits (Ricks Clips Aesthetic — Upgraded v2.0)
// 7 3D Worlds: street_paris_1925, table_map_paris_1925, interior_crillon_1925,
// eiffel_plaza_1925, train_europe_1925, police_office_paris_1925, chicago_1920s_night
// Supports dynamic world_extra props/text, thumbnail clean-mode, and camera_beat_cuts.

function easeInOutCubic(x) {
  const t = Math.max(0, Math.min(1, x));
  return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
}

function springOut(x) {
  const t = Math.max(0, Math.min(1, x));
  if (t <= 0) return 0;
  if (t >= 1) return 1;
  return 1 - Math.exp(-7 * t) * Math.cos(10 * t);
}

function makeBrickTexture(THREE, baseColor = '#7F3627', mortarColor = '#2F1D2B') {
  const c = document.createElement('canvas');
  c.width = 256;
  c.height = 256;
  const ctx = c.getContext('2d');
  ctx.fillStyle = mortarColor;
  ctx.fillRect(0, 0, 256, 256);

  const rows = 12;
  const cols = 6;
  const bh = 256 / rows;
  const bw = 256 / cols;

  for (let r = 0; r < rows; r++) {
    const offset = (r % 2) * (bw * 0.5);
    for (let col = -1; col <= cols; col++) {
      const shade = ((r * 17 + col * 31) % 7) - 3;
      ctx.fillStyle = baseColor;
      ctx.fillRect(col * bw + offset + 2, r * bh + 2, bw - 4, bh - 4);
      ctx.fillStyle = shade > 0 ? `rgba(255,210,160,${shade * 0.035})` : `rgba(20,18,45,${-shade * 0.05})`;
      ctx.fillRect(col * bw + offset + 2, r * bh + 2, bw - 4, bh - 4);
    }
  }
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function makeCobblestoneTexture(THREE, isDay = false) {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 512;
  const ctx = c.getContext('2d');
  ctx.fillStyle = isDay ? '#6B7EA3' : '#29325C';
  ctx.fillRect(0, 0, 512, 512);

  for (let r = 0; r < 18; r++) {
    const off = (r % 2) * 18;
    for (let col = -1; col < 16; col++) {
      const x = col * 34 + off;
      const y = r * 29;
      const v = (r * 23 + col * 41) % 5;
      if (isDay) {
        ctx.fillStyle = v > 2 ? '#9FB1D1' : '#8598BC';
      } else {
        ctx.fillStyle = v > 2 ? '#6E7DB0' : '#4C5A8F';
      }
      ctx.beginPath();
      ctx.roundRect(x + 2, y + 2, 30, 24, 5);
      ctx.fill();
    }
  }
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(8, 5);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function makeWetAsphaltTexture(THREE) {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 512;
  const ctx = c.getContext('2d');
  ctx.fillStyle = '#141926';
  ctx.fillRect(0, 0, 512, 512);
  // Subtle wet road sheen streaks
  for (let i = 0; i < 65; i++) {
    const x = (i * 89) % 512;
    const y = (i * 53) % 512;
    const w = 24 + (i % 4) * 18;
    ctx.fillStyle = i % 3 === 0 ? 'rgba(250, 204, 21, 0.05)' : 'rgba(148, 163, 184, 0.06)';
    ctx.fillRect(x, y, w, 6);
  }
  // Center double dashed yellow lane line
  ctx.fillStyle = 'rgba(250, 204, 21, 0.52)';
  for (let x = 20; x < 512; x += 64) {
    ctx.fillRect(x, 246, 36, 6);
    ctx.fillRect(x, 260, 36, 6);
  }
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(6, 4);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function makeWoodTexture(THREE) {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 512;
  const ctx = c.getContext('2d');
  ctx.fillStyle = '#4E311F';
  ctx.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 90; i++) {
    const y = (i / 90) * 512;
    ctx.strokeStyle = i % 3 === 0 ? 'rgba(25,12,6,0.28)' : 'rgba(138,88,52,0.18)';
    ctx.lineWidth = 2 + (i % 4);
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.bezierCurveTo(170, y + Math.sin(i) * 8, 340, y - Math.cos(i) * 8, 512, y);
    ctx.stroke();
  }
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function makeParisMapTexture(THREE) {
  const c = document.createElement('canvas');
  c.width = 1024;
  c.height = 700;
  const ctx = c.getContext('2d');

  const grd = ctx.createRadialGradient(512, 350, 80, 512, 350, 560);
  grd.addColorStop(0, '#F5E9CB');
  grd.addColorStop(1, '#D9C196');
  ctx.fillStyle = grd;
  ctx.fillRect(0, 0, 1024, 700);

  ctx.strokeStyle = 'rgba(110, 84, 52, 0.25)';
  ctx.lineWidth = 2;
  for (let x = 60; x < 980; x += 58) {
    ctx.beginPath();
    ctx.moveTo(x, 40);
    ctx.lineTo(x + ((x % 116) - 58) * 0.15, 660);
    ctx.stroke();
  }
  for (let y = 60; y < 650; y += 54) {
    ctx.beginPath();
    ctx.moveTo(40, y);
    ctx.lineTo(984, y);
    ctx.stroke();
  }

  ctx.strokeStyle = '#3C8AA6';
  ctx.lineWidth = 44;
  ctx.lineCap = 'round';
  ctx.beginPath();
  ctx.moveTo(30, 540);
  ctx.bezierCurveTo(240, 420, 420, 260, 620, 320);
  ctx.bezierCurveTo(780, 370, 900, 430, 1000, 390);
  ctx.stroke();

  ctx.strokeStyle = '#6BC0D6';
  ctx.lineWidth = 26;
  ctx.stroke();

  ctx.strokeStyle = '#533B22';
  ctx.lineWidth = 8;
  ctx.strokeRect(20, 20, 984, 660);
  ctx.lineWidth = 2;
  ctx.strokeRect(32, 32, 960, 636);

  // Move header cleanly to lower-right corner so top markers/labels never obscure it
  ctx.fillStyle = '#3B2613';
  ctx.font = 'bold 48px Georgia, serif';
  ctx.fillText('PARIS · 1925', 56, 94);
  ctx.font = 'italic 22px Georgia, serif';
  ctx.fillStyle = '#6B4D2E';
  ctx.fillText('Sông Seine · Champ de Mars · Place de la Concorde', 58, 126);

  ctx.fillStyle = 'rgba(59, 38, 19, 0.72)';
  ctx.font = 'bold 22px Georgia, serif';
  ctx.fillText('CHAMP DE MARS', 170, 575);
  ctx.fillText('HÔTEL DE CRILLON', 465, 215);
  ctx.fillText('SÔNG SEINE', 690, 405);

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

const _billboardCache = new Map();
function makeBillboardSignTexture(THREE, text, bgColor = '#111827', borderColor = '#EAB308', textColor = '#FFFFFF') {
  const key = `${text}|${bgColor}|${borderColor}|${textColor}`;
  if (_billboardCache.has(key)) return _billboardCache.get(key);
  const c = document.createElement('canvas');
  c.width = 768;
  c.height = 140;
  const ctx = c.getContext('2d');
  ctx.clearRect(0, 0, c.width, c.height);
  ctx.fillStyle = bgColor;
  ctx.beginPath();
  ctx.roundRect(14, 14, c.width - 28, c.height - 28, 26);
  ctx.fill();
  ctx.strokeStyle = borderColor;
  ctx.lineWidth = 7;
  ctx.stroke();
  ctx.fillStyle = textColor;
  let fontPx = 40;
  while (fontPx > 20) {
    ctx.font = `bold ${fontPx}px "Segoe UI", Arial, sans-serif`;
    if (ctx.measureText(text).width <= c.width - 86) break;
    fontPx -= 2;
  }
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, c.width / 2, c.height / 2 + 2);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  _billboardCache.set(key, tex);
  return tex;
}

function makePaintingTexture(THREE, mode = 'eiffel_blueprint') {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 340;
  const ctx = c.getContext('2d');

  if (mode === 'money_box_1920') {
    // Vintage mahogany Rumanian Money Box blueprint (for S09!)
    ctx.fillStyle = '#1E1B2E';
    ctx.fillRect(0, 0, 512, 340);
    ctx.strokeStyle = 'rgba(250, 204, 21, 0.16)';
    ctx.lineWidth = 1;
    for (let x = 0; x < 512; x += 24) {
      ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, 340); ctx.stroke();
    }
    for (let y = 0; y < 340; y += 24) {
      ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(512, y); ctx.stroke();
    }
    // Stylized mahogany box schematic
    ctx.fillStyle = '#5C3317';
    ctx.strokeStyle = '#FACC15';
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.roundRect(126, 98, 260, 152, 12);
    ctx.fill();
    ctx.stroke();
    // Brass dials & bill slot
    ctx.fillStyle = '#111827';
    ctx.fillRect(160, 130, 192, 22);
    ctx.fillStyle = '#86EFAC';
    ctx.fillRect(184, 134, 144, 14);
    for (const dx of [175, 256, 337]) {
      ctx.fillStyle = '#F59E0B';
      ctx.beginPath();
      ctx.arc(dx, 202, 18, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#FEF3C7';
      ctx.lineWidth = 2.5;
      ctx.stroke();
    }
    ctx.fillStyle = '#FEF08A';
    ctx.font = '900 24px "Segoe UI", Arial, sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('HỘP IN TIỀN RUMANI', 256, 56);
    ctx.fillStyle = '#86EFAC';
    ctx.font = '800 22px "Segoe UI", Arial, sans-serif';
    ctx.fillText('$100  ➔  $200 (6 GIỜ)', 256, 294);
  } else if (mode === 'crillon_crest') {
    // Regal Parisian gold crest tapestry (spoiler-free luxury hotel decor)
    const grd = ctx.createRadialGradient(256, 170, 20, 256, 170, 270);
    grd.addColorStop(0, '#2B2340');
    grd.addColorStop(1, '#12101F');
    ctx.fillStyle = grd;
    ctx.fillRect(0, 0, 512, 340);
    ctx.strokeStyle = '#D9A441';
    ctx.lineWidth = 5;
    ctx.strokeRect(20, 20, 472, 300);
    ctx.lineWidth = 2;
    ctx.strokeRect(32, 32, 448, 276);
    ctx.fillStyle = '#FDE68A';
    ctx.font = 'bold 34px Georgia, serif';
    ctx.textAlign = 'center';
    ctx.fillText('HÔTEL DE CRILLON', 256, 150);
    ctx.fillStyle = '#CBD5E1';
    ctx.font = 'italic 22px Georgia, serif';
    ctx.fillText('Place de la Concorde · Paris', 256, 198);
    ctx.fillStyle = '#D9A441';
    ctx.font = 'bold 18px Georgia, serif';
    ctx.fillText('★  ★  ★  ★  ★', 256, 245);
  } else {
    // Classic Eiffel blueprint
    ctx.fillStyle = '#152544';
    ctx.fillRect(0, 0, 512, 340);
    ctx.strokeStyle = 'rgba(147, 197, 253, 0.22)';
    ctx.lineWidth = 1;
    for (let x = 0; x < 512; x += 24) {
      ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, 340); ctx.stroke();
    }
    for (let y = 0; y < 340; y += 24) {
      ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(512, y); ctx.stroke();
    }
    ctx.strokeStyle = '#FDE68A';
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.moveTo(150, 295); ctx.quadraticCurveTo(235, 220, 250, 48);
    ctx.lineTo(262, 48); ctx.quadraticCurveTo(277, 220, 362, 295);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(185, 232); ctx.lineTo(327, 232);
    ctx.moveTo(212, 168); ctx.lineTo(300, 168);
    ctx.stroke();

    if (mode !== 'eiffel_blueprint_clean') {
      ctx.save();
      ctx.translate(355, 115);
      ctx.rotate(-0.18);
      ctx.fillStyle = 'rgba(220, 38, 38, 0.9)';
      ctx.fillRect(-115, -26, 230, 52);
      ctx.strokeStyle = '#FCA5A5';
      ctx.lineWidth = 3;
      ctx.strokeRect(-115, -26, 230, 52);
      ctx.fillStyle = '#FFFFFF';
      ctx.font = 'bold 26px "Segoe UI", Arial, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText('7.300 TẤN SẮT', 0, 0);
      ctx.restore();
    }
  }

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function addInkEdges(THREE, mesh, color = 0x151724, thresholdAngle = 22) {
  const edges = new THREE.EdgesGeometry(mesh.geometry, thresholdAngle);
  const line = new THREE.LineSegments(
    edges,
    new THREE.LineBasicMaterial({ color, transparent: true, opacity: 0.78 })
  );
  mesh.add(line);
}

// Upgraded Lattice-Work Stylized 3D Eiffel Tower (open arches, cross-bracing, warm illuminated decks!)
function buildStylizedEiffelTower(THREE, scale = 1.0, glowColor = 0xf5c25b) {
  const group = new THREE.Group();
  const matIron = new THREE.MeshStandardMaterial({
    color: 0x453b52,
    roughness: 0.62,
    metalness: 0.42,
  });
  const matLattice = new THREE.MeshStandardMaterial({
    color: 0x5a4c69,
    roughness: 0.58,
    metalness: 0.45,
  });
  const matGold = new THREE.MeshStandardMaterial({
    color: glowColor,
    emissive: glowColor,
    emissiveIntensity: 0.65,
    roughness: 0.35,
  });

  // 4 slanted outer corner legs converging from base (±1.55) to tier 1 (±0.92, y=3.25)
  const corners = [
    [-1, -1],
    [1, -1],
    [-1, 1],
    [1, 1],
  ];
  for (const [sx, sz] of corners) {
    // Foot pedestal
    const foot = new THREE.Mesh(new THREE.BoxGeometry(0.68, 0.32, 0.68), matIron);
    foot.position.set(sx * 1.52, 0.16, sz * 1.52);
    addInkEdges(THREE, foot);
    group.add(foot);

    // Main inclined pier
    const leg = new THREE.Mesh(new THREE.BoxGeometry(0.42, 3.65, 0.42), matIron);
    leg.position.set(sx * 1.2, 1.72, sz * 1.2);
    leg.rotation.z = sx * 0.23;
    leg.rotation.x = -sz * 0.23;
    addInkEdges(THREE, leg);
    group.add(leg);

    // Inner truss strut for lattice silhouette
    const strut = new THREE.Mesh(new THREE.BoxGeometry(0.16, 3.55, 0.16), matLattice);
    strut.position.set(sx * 0.96, 1.72, sz * 0.96);
    strut.rotation.z = sx * 0.16;
    strut.rotation.x = -sz * 0.16;
    group.add(strut);
  }

  // Iconic Decorative Bottom Arches on all 4 faces!
  for (let side = 0; side < 4; side++) {
    const arch = new THREE.Mesh(new THREE.TorusGeometry(1.12, 0.12, 6, 16, Math.PI), matLattice);
    arch.position.set(
      side === 0 ? 0 : side === 1 ? 0 : side === 2 ? -1.12 : 1.12,
      1.35,
      side === 0 ? 1.12 : side === 1 ? -1.12 : 0
    );
    if (side >= 2) arch.rotation.y = Math.PI / 2;
    group.add(arch);
  }

  // Tier 1 observation deck + glowing golden cornice light strip
  const deck1 = new THREE.Mesh(new THREE.BoxGeometry(2.65, 0.34, 2.65), matIron);
  deck1.position.y = 3.25;
  addInkEdges(THREE, deck1);
  group.add(deck1);

  const deck1Glow = new THREE.Mesh(new THREE.BoxGeometry(2.74, 0.11, 2.74), matGold);
  deck1Glow.position.y = 3.45;
  group.add(deck1Glow);

  // Mid section: 4 converging corner girders (open center!) + X cross-braces
  for (const [sx, sz] of corners) {
    const girder = new THREE.Mesh(new THREE.BoxGeometry(0.24, 3.65, 0.24), matIron);
    girder.position.set(sx * 0.72, 5.1, sz * 0.72);
    girder.rotation.z = sx * 0.13;
    girder.rotation.x = -sz * 0.13;
    addInkEdges(THREE, girder);
    group.add(girder);
  }
  // Horizontal & diagonal lattice bands across mid-tier
  for (const by of [4.15, 5.05, 5.95]) {
    const bw = 1.85 - (by - 3.5) * 0.22;
    const ring = new THREE.Mesh(new THREE.BoxGeometry(bw, 0.12, bw), matLattice);
    ring.position.y = by;
    group.add(ring);
  }

  // Tier 2 observation deck + golden light strip
  const deck2 = new THREE.Mesh(new THREE.BoxGeometry(1.52, 0.28, 1.52), matIron);
  deck2.position.y = 6.9;
  addInkEdges(THREE, deck2);
  group.add(deck2);

  const deck2Glow = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.09, 1.6), matGold);
  deck2Glow.position.y = 7.06;
  group.add(deck2Glow);

  // Upper slender lattice spire (4 thin tapered ribs + internal warm core glow)
  for (const [sx, sz] of corners) {
    const rib = new THREE.Mesh(new THREE.BoxGeometry(0.13, 5.2, 0.13), matIron);
    rib.position.set(sx * 0.34, 9.5, sz * 0.34);
    rib.rotation.z = sx * 0.068;
    rib.rotation.x = -sz * 0.068;
    group.add(rib);
  }
  const spireCore = new THREE.Mesh(
    new THREE.CylinderGeometry(0.10, 0.42, 4.9, 4),
    new THREE.MeshStandardMaterial({
      color: 0x524563,
      emissive: glowColor,
      emissiveIntensity: 0.18,
      roughness: 0.6,
    })
  );
  spireCore.rotation.y = Math.PI / 4;
  spireCore.position.y = 9.45;
  group.add(spireCore);

  // Top observation lantern & antenna needle
  const lantern = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.26, 0.42, 8), matGold);
  lantern.position.y = 12.15;
  group.add(lantern);
  const antenna = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.06, 1.1, 6), matGold);
  antenna.position.y = 12.85;
  group.add(antenna);

  group.scale.setScalar(scale);
  group.userData.setGlowBoost = (boost) => {
    matGold.emissiveIntensity = boost ? 1.35 : 0.65;
    spireCore.material.emissiveIntensity = boost ? 0.55 : 0.18;
    matIron.color.setHex(boost ? 0x625478 : 0x453b52);
  };
  return group;
}

function buildVintageCarriage(THREE, facingDir = 1) {
  const g = new THREE.Group();
  const bodyMat = new THREE.MeshStandardMaterial({ color: 0x1e2433, roughness: 0.65 });
  const trimMat = new THREE.MeshStandardMaterial({ color: 0xd9a441, roughness: 0.4, metalness: 0.3 });
  const winMat = new THREE.MeshStandardMaterial({
    color: 0xffe484,
    emissive: 0xf59e0b,
    emissiveIntensity: 0.7,
  });

  const cabin = new THREE.Mesh(new THREE.BoxGeometry(2.3, 1.65, 1.45), bodyMat);
  cabin.position.set(0, 1.55, 0);
  addInkEdges(THREE, cabin, 0x0c0e18);
  g.add(cabin);

  const roof = new THREE.Mesh(new THREE.BoxGeometry(2.55, 0.18, 1.62), trimMat);
  roof.position.set(0, 2.45, 0);
  addInkEdges(THREE, roof, 0x0c0e18);
  g.add(roof);

  for (const zSide of [-0.74, 0.74]) {
    const win = new THREE.Mesh(new THREE.PlaneGeometry(1.15, 0.72), winMat);
    win.position.set(0, 1.72, zSide);
    if (zSide < 0) win.rotation.y = Math.PI;
    g.add(win);
  }

  const seat = new THREE.Mesh(new THREE.BoxGeometry(0.65, 0.65, 1.25), bodyMat);
  seat.position.set(1.38, 1.35, 0);
  addInkEdges(THREE, seat, 0x0c0e18);
  g.add(seat);

  const wheelCoords = [
    [-0.95, 0.68, 0.78, 0.68],
    [-0.95, 0.68, -0.78, 0.68],
    [1.05, 0.54, 0.78, 0.54],
    [1.05, 0.54, -0.78, 0.54],
  ];
  for (const [wx, wy, wz, rad] of wheelCoords) {
    const rim = new THREE.Mesh(new THREE.TorusGeometry(rad, 0.08, 8, 18), bodyMat);
    rim.position.set(wx, wy, wz);
    g.add(rim);
    const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.12, 10), trimMat);
    hub.rotation.x = Math.PI / 2;
    hub.position.set(wx, wy, wz);
    g.add(hub);
    for (let s = 0; s < 4; s++) {
      const spoke = new THREE.Mesh(new THREE.BoxGeometry(rad * 1.85, 0.055, 0.04), trimMat);
      spoke.position.set(wx, wy, wz);
      spoke.rotation.z = (s * Math.PI) / 4;
      g.add(spoke);
    }
  }

  const lamp = new THREE.Mesh(new THREE.SphereGeometry(0.13, 10, 10), winMat);
  lamp.position.set(1.55, 2.0, 0.66);
  g.add(lamp);

  g.scale.x = facingDir;
  return g;
}

// Authentic 1920s Luxury Limousine / Gangster Sedan (used in Eiffel Plaza S14 & Chicago 1920s S30!)
function buildVintageLimousine(THREE, facingDir = 1, bodyHex = 0x141824) {
  const g = new THREE.Group();
  const bodyMat = new THREE.MeshStandardMaterial({ color: bodyHex, roughness: 0.35, metalness: 0.35 });
  const chromeMat = new THREE.MeshStandardMaterial({ color: 0xe2e8f0, roughness: 0.25, metalness: 0.75 });
  const tireMat = new THREE.MeshStandardMaterial({ color: 0x111827, roughness: 0.85 });
  const whitewallMat = new THREE.MeshStandardMaterial({ color: 0xf1f5f9, roughness: 0.6 });
  const winMat = new THREE.MeshStandardMaterial({
    color: 0xfef08a,
    emissive: 0xd97706,
    emissiveIntensity: 0.45,
    roughness: 0.2,
  });

  // Lower running board / chassis
  const chassis = new THREE.Mesh(new THREE.BoxGeometry(4.4, 0.24, 1.72), bodyMat);
  chassis.position.set(0, 0.56, 0);
  addInkEdges(THREE, chassis, 0x090b12);
  g.add(chassis);

  // Rear passenger cabin
  const cabin = new THREE.Mesh(new THREE.BoxGeometry(2.35, 1.38, 1.56), bodyMat);
  cabin.position.set(-0.78, 1.36, 0);
  addInkEdges(THREE, cabin, 0x090b12);
  g.add(cabin);

  // Roof bevel
  const roof = new THREE.Mesh(new THREE.BoxGeometry(2.42, 0.14, 1.62), bodyMat);
  roof.position.set(-0.78, 2.1, 0);
  g.add(roof);

  // Side windows (2 per side)
  for (const zSide of [-0.79, 0.79]) {
    for (const wx of [-1.32, -0.22]) {
      const win = new THREE.Mesh(new THREE.PlaneGeometry(0.86, 0.62), winMat);
      win.position.set(wx, 1.54, zSide);
      if (zSide < 0) win.rotation.y = Math.PI;
      g.add(win);
    }
  }

  // Long sleek 1925 engine hood + chrome radiator grille
  const hood = new THREE.Mesh(new THREE.BoxGeometry(1.72, 0.82, 1.24), bodyMat);
  hood.position.set(1.22, 1.06, 0);
  addInkEdges(THREE, hood, 0x090b12);
  g.add(hood);

  const grille = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.84, 1.12), chromeMat);
  grille.position.set(2.1, 1.06, 0);
  g.add(grille);

  const bumper = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.14, 1.78), chromeMat);
  bumper.position.set(2.26, 0.54, 0);
  g.add(bumper);

  // Twin glowing round headlamps
  for (const hz of [-0.54, 0.54]) {
    const hl = new THREE.Mesh(new THREE.SphereGeometry(0.14, 10, 10), winMat);
    hl.position.set(2.16, 1.04, hz);
    g.add(hl);
  }

  // 4 Whitewall wheels
  for (const [wx, wz] of [
    [-1.42, 0.86],
    [-1.42, -0.86],
    [1.42, 0.86],
    [1.42, -0.86],
  ]) {
    const tire = new THREE.Mesh(new THREE.CylinderGeometry(0.46, 0.46, 0.22, 16), tireMat);
    tire.rotation.x = Math.PI / 2;
    tire.position.set(wx, 0.46, wz);
    g.add(tire);
    const ww = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.32, 0.24, 14), whitewallMat);
    ww.rotation.x = Math.PI / 2;
    ww.position.set(wx, 0.46, wz);
    g.add(ww);
    const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.14, 0.26, 12), chromeMat);
    hub.rotation.x = Math.PI / 2;
    hub.position.set(wx, 0.46, wz);
    g.add(hub);
  }

  g.scale.x = facingDir;
  return g;
}

function buildStreetParis1925(THREE) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x101938);
  scene.fog = new THREE.FogExp2(0x131d40, 0.026);

  const hemi = new THREE.HemisphereLight(0x88a4f2, 0x262958, 1.2);
  scene.add(hemi);
  const moonLight = new THREE.DirectionalLight(0xc2d5ff, 1.0);
  moonLight.position.set(-8, 14, 10);
  scene.add(moonLight);
  const warmFill = new THREE.PointLight(0xffb84d, 34, 24, 1.4);
  warmFill.position.set(0, 4.2, 3.2);
  scene.add(warmFill);

  const roadTexNight = makeCobblestoneTexture(THREE, false);
  const roadTexDay = makeCobblestoneTexture(THREE, true);
  const roadMat = new THREE.MeshStandardMaterial({ map: roadTexNight, roughness: 0.85 });
  const road = new THREE.Mesh(new THREE.PlaneGeometry(46, 26), roadMat);
  road.rotation.x = -Math.PI / 2;
  road.position.set(0, 0, 2);
  scene.add(road);

  const sidewalkMat = new THREE.MeshStandardMaterial({ color: 0x566494, roughness: 0.85 });
  const sidewalk = new THREE.Mesh(new THREE.BoxGeometry(46, 0.24, 4.5), sidewalkMat);
  sidewalk.position.set(0, 0.12, -3.2);
  addInkEdges(THREE, sidewalk);
  scene.add(sidewalk);

  const brickRed = makeBrickTexture(THREE, '#8B3E2F', '#331F2D');
  const brickOchre = makeBrickTexture(THREE, '#9A5B3A', '#3B2830');
  const brickPlum = makeBrickTexture(THREE, '#6D353C', '#291B2C');
  const brickList = [brickRed, brickOchre, brickPlum, brickRed, brickOchre, brickRed];

  const winWarmMat = new THREE.MeshStandardMaterial({
    color: 0xffe68a,
    emissive: 0xffc145,
    emissiveIntensity: 0.9,
  });
  const winBlueMat = new THREE.MeshStandardMaterial({
    color: 0x5c85c9,
    emissive: 0x294b8c,
    emissiveIntensity: 0.5,
  });
  const roofMat = new THREE.MeshStandardMaterial({ color: 0x252c48, roughness: 0.8 });
  const doorMat = new THREE.MeshStandardMaterial({ color: 0x1d2b53, roughness: 0.7 });

  const houseSpecs = [
    { cx: -11.6, bw: 4.1, bh: 6.4 },
    { cx: -7.4, bw: 4.0, bh: 5.9 },
    { cx: -3.4, bw: 3.8, bh: 5.4 },
    { cx: 5.2, bw: 4.0, bh: 5.6 },
    { cx: 9.3, bw: 4.0, bh: 6.3 },
    { cx: 13.4, bw: 4.1, bh: 6.0 },
  ];

  for (let i = 0; i < houseSpecs.length; i++) {
    const { cx, bw, bh } = houseSpecs[i];
    const facade = new THREE.Mesh(
      new THREE.BoxGeometry(bw, bh, 3.6),
      new THREE.MeshStandardMaterial({ map: brickList[i], roughness: 0.82 })
    );
    facade.position.set(cx, bh / 2, -6.5);
    addInkEdges(THREE, facade);
    scene.add(facade);

    const roof = new THREE.Mesh(new THREE.BoxGeometry(bw + 0.16, 0.82, 3.8), roofMat);
    roof.position.set(cx, bh + 0.41, -6.5);
    addInkEdges(THREE, roof);
    scene.add(roof);

    for (let fl = 0; fl < 2; fl++) {
      for (let wc = 0; wc < 3; wc++) {
        const isWarm = (i * 5 + fl * 3 + wc) % 3 !== 1;
        const win = new THREE.Mesh(new THREE.PlaneGeometry(0.74, 1.08), isWarm ? winWarmMat : winBlueMat);
        win.position.set(cx - bw * 0.29 + wc * (bw * 0.29), 2.35 + fl * 1.85, -4.68);
        scene.add(win);
      }
    }

    const door = new THREE.Mesh(new THREE.PlaneGeometry(0.86, 1.68), doorMat);
    door.position.set(cx, 0.88, -4.68);
    scene.add(door);
  }

  const eiffel = buildStylizedEiffelTower(THREE, 1.18, 0xffd166);
  eiffel.position.set(0.85, 0, -13.2);
  scene.add(eiffel);
  const eiffelGlow = new THREE.PointLight(0xffd166, 48, 26, 1.35);
  eiffelGlow.position.set(0.85, 7.2, -9.8);
  scene.add(eiffelGlow);

  const carLeft = buildVintageCarriage(THREE, 1);
  carLeft.position.set(-4.7, 0.05, -0.6);
  carLeft.rotation.y = 0.08;
  scene.add(carLeft);

  const carRight = buildVintageCarriage(THREE, -1);
  carRight.position.set(5.6, 0.05, 0.5);
  carRight.rotation.y = -0.14;
  scene.add(carRight);

  const lampPostMat = new THREE.MeshStandardMaterial({ color: 0x1d2236, roughness: 0.5 });
  for (const lx of [-8.5, -2.0, 2.9, 8.8]) {
    const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.1, 3.6, 8), lampPostMat);
    pole.position.set(lx, 1.8, -3.5);
    scene.add(pole);
    const globe = new THREE.Mesh(new THREE.SphereGeometry(0.24, 12, 12), winWarmMat);
    globe.position.set(lx, 3.7, -3.5);
    scene.add(globe);
    const glow = new THREE.PointLight(0xffbe55, 10, 9, 1.7);
    glow.position.set(lx, 3.6, -3.2);
    scene.add(glow);
  }

  const signMat = new THREE.MeshBasicMaterial({
    map: makeBillboardSignTexture(THREE, 'PARIS · THÁNG 5 / 1925', '#152447', '#FACC15', '#FFFFFF'),
    transparent: true,
  });
  const signMesh = new THREE.Mesh(new THREE.PlaneGeometry(2.8, 0.7), signMat);
  signMesh.position.set(-5.8, 4.4, -4.64);
  scene.add(signMesh);

  const snowCount = 180;
  const basePositions = new Float32Array(snowCount * 3);
  const currPositions = new Float32Array(snowCount * 3);
  for (let i = 0; i < snowCount; i++) {
    const sx = ((i * 73) % 280) / 10 - 14;
    const sy = ((i * 47) % 120) / 10;
    const sz = ((i * 29) % 140) / 10 - 6;
    basePositions[i * 3] = sx;
    basePositions[i * 3 + 1] = sy;
    basePositions[i * 3 + 2] = sz;
    currPositions[i * 3] = sx;
    currPositions[i * 3 + 1] = sy;
    currPositions[i * 3 + 2] = sz;
  }
  const snowGeo = new THREE.BufferGeometry();
  snowGeo.setAttribute('position', new THREE.BufferAttribute(currPositions, 3));
  const snowPoints = new THREE.Points(
    snowGeo,
    new THREE.PointsMaterial({ color: 0xe6efff, size: 0.11, transparent: true, opacity: 0.78 })
  );
  scene.add(snowPoints);

  return {
    scene,
    update(sceneSpec, localT, progress, globalT, opts = {}) {
      const extra = sceneSpec.world_extra || {};
      const isDay = sceneSpec.time_of_day === 'day';
      scene.background.setHex(isDay ? 0x7ab4ec : 0x101938);
      scene.fog.color.setHex(isDay ? 0x8bc0f0 : 0x131d40);
      scene.fog.density = isDay ? 0.015 : 0.024;
      hemi.intensity = isDay ? 2.25 : 1.25;
      moonLight.intensity = isDay ? 1.55 : 1.05;
      roadMat.map = isDay ? roadTexDay : roadTexNight;
      roadMat.needsUpdate = true;
      sidewalkMat.color.setHex(isDay ? 0x94a8cc : 0x566494);
      snowPoints.visible = sceneSpec.weather === 'snow';

      const boostEiffel = Boolean(extra.eiffel_glow_boost || opts.isThumbnailMode);
      eiffel.userData.setGlowBoost(boostEiffel);
      eiffelGlow.intensity = boostEiffel ? 85 : 48;

      const hideSign = Boolean(extra.hide_signs || opts.isThumbnailMode || extra.street_sign === '');
      signMesh.visible = !hideSign;
      if (!hideSign) {
        const sText = extra.street_sign || 'PARIS · THÁNG 5 / 1925';
        signMat.map = makeBillboardSignTexture(THREE, sText, '#152447', '#FACC15', '#FFFFFF');
        signMat.needsUpdate = true;
      }

      const posArr = snowGeo.attributes.position.array;
      for (let i = 0; i < snowCount; i++) {
        const bx = basePositions[i * 3];
        const by = basePositions[i * 3 + 1];
        const bz = basePositions[i * 3 + 2];
        posArr[i * 3] = bx + Math.sin(globalT * 0.9 + i) * 0.35;
        posArr[i * 3 + 1] = ((by - globalT * 0.85) % 12 + 12) % 12;
        posArr[i * 3 + 2] = bz;
      }
      snowGeo.attributes.position.needsUpdate = true;

      carLeft.position.x = -4.7 + Math.sin(globalT * 0.35) * 0.18;
      eiffel.rotation.y = Math.sin(globalT * 0.12) * 0.04;
    },
  };
}

function buildTableMapParis1925(THREE) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x1f140d);

  const hemi = new THREE.HemisphereLight(0xffe9c2, 0x3b2318, 1.35);
  scene.add(hemi);
  const deskLamp = new THREE.DirectionalLight(0xffdda1, 1.25);
  deskLamp.position.set(-5, 11, 5);
  scene.add(deskLamp);

  const woodTex = makeWoodTexture(THREE);
  const table = new THREE.Mesh(
    new THREE.BoxGeometry(22, 0.6, 15),
    new THREE.MeshStandardMaterial({ map: woodTex, roughness: 0.78 })
  );
  table.position.set(0, -0.3, 0);
  scene.add(table);

  const mapTex = makeParisMapTexture(THREE);
  const mapBoard = new THREE.Mesh(
    new THREE.BoxGeometry(12.2, 0.08, 8.2),
    new THREE.MeshStandardMaterial({ map: mapTex, roughness: 0.88 })
  );
  mapBoard.position.set(0, 0.05, 0);
  addInkEdges(THREE, mapBoard, 0x452d17);
  scene.add(mapBoard);

  const miniEiffel = buildStylizedEiffelTower(THREE, 0.22, 0xfacc15);
  miniEiffel.position.set(-2.9, 0.1, 1.45);
  scene.add(miniEiffel);

  const hotelMat = new THREE.MeshStandardMaterial({ color: 0xe6dcc5, roughness: 0.6 });
  const hotelRoofMat = new THREE.MeshStandardMaterial({ color: 0x2f486d, roughness: 0.7 });
  const hotelGroup = new THREE.Group();
  const hBody = new THREE.Mesh(new THREE.BoxGeometry(1.7, 0.85, 1.0), hotelMat);
  hBody.position.y = 0.42;
  addInkEdges(THREE, hBody);
  const hRoof = new THREE.Mesh(new THREE.BoxGeometry(1.82, 0.32, 1.12), hotelRoofMat);
  hRoof.position.y = 0.98;
  addInkEdges(THREE, hRoof);
  hotelGroup.add(hBody, hRoof);
  hotelGroup.position.set(0.45, 0.1, -0.95);
  scene.add(hotelGroup);

  // Cleanly spaced pawns away from map header & floating signs
  const tycoonCoords = [
    [-4.6, 0.3, 0x38bdf8],
    [-1.4, -2.5, 0x34d399],
    [3.8, -2.2, 0xf472b6],
    [4.4, 1.5, 0xfb923c],
    [1.6, 2.5, 0xa78bfa],
  ];
  const pawns = [];
  for (const [px, pz, col] of tycoonCoords) {
    const pg = new THREE.Group();
    const base = new THREE.Mesh(
      new THREE.CylinderGeometry(0.28, 0.36, 0.62, 12),
      new THREE.MeshStandardMaterial({ color: col, roughness: 0.5 })
    );
    base.position.y = 0.31;
    addInkEdges(THREE, base);
    const top = new THREE.Mesh(
      new THREE.SphereGeometry(0.24, 12, 12),
      new THREE.MeshStandardMaterial({ color: 0xfffdf5, roughness: 0.4 })
    );
    top.position.y = 0.78;
    pg.add(base, top);
    pg.position.set(px, 0.1, pz);
    scene.add(pg);
    pawns.push(pg);

    const pts = [];
    for (let s = 0; s <= 16; s++) {
      const u = s / 16;
      const ax = px + (0.45 - px) * u;
      const az = pz + (-0.95 - pz) * u;
      const ay = 0.16 + Math.sin(Math.PI * u) * 0.75;
      pts.push(new THREE.Vector3(ax, ay, az));
    }
    const route = new THREE.Line(
      new THREE.BufferGeometry().setFromPoints(pts),
      new THREE.LineBasicMaterial({ color: 0xfacc15, transparent: true, opacity: 0.85 })
    );
    scene.add(route);
  }

  // Positioned neatly above Eiffel & Crillon without obscuring map title or pawns
  const lbl1 = new THREE.Sprite(
    new THREE.SpriteMaterial({
      map: makeBillboardSignTexture(THREE, 'THÁP EIFFEL · 7.300 TẤN', '#111827', '#FACC15', '#FDE047'),
    })
  );
  lbl1.scale.set(2.8, 0.68, 1);
  lbl1.position.set(-2.9, 3.25, 1.75);
  scene.add(lbl1);

  const lbl2 = new THREE.Sprite(
    new THREE.SpriteMaterial({
      map: makeBillboardSignTexture(THREE, 'HÔTEL DE CRILLON · HỌP MẬT', '#1E293B', '#38BDF8', '#FFFFFF'),
    })
  );
  lbl2.scale.set(3.1, 0.72, 1);
  lbl2.position.set(1.25, 2.25, -1.15);
  scene.add(lbl2);

  return {
    scene,
    update(sceneSpec, localT, progress, globalT, opts = {}) {
      const extra = sceneSpec.world_extra || {};
      const hideLabels = Boolean(extra.hide_labels || opts.isThumbnailMode);
      lbl1.visible = !hideLabels;
      lbl2.visible = !hideLabels;

      const eScale = 0.22 * springOut(Math.min(1, localT * 1.4));
      miniEiffel.scale.setScalar(Math.max(0.01, eScale));
      hotelGroup.scale.setScalar(Math.max(0.01, springOut(Math.min(1, (localT - 0.35) * 1.4))));
      pawns.forEach((p, idx) => {
        const s = springOut(Math.min(1, Math.max(0, (localT - 0.6 - idx * 0.22) * 1.8)));
        p.scale.setScalar(Math.max(0.01, s));
        p.position.y = 0.1 + Math.sin(globalT * 2.5 + idx) * 0.04;
      });
    },
  };
}

function buildInteriorCrillon1925(THREE) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x16121f);
  scene.fog = new THREE.FogExp2(0x1a1524, 0.025);

  const hemi = new THREE.HemisphereLight(0xffd89b, 0x241933, 1.08);
  scene.add(hemi);
  const chandelier = new THREE.PointLight(0xffc971, 42, 22, 1.35);
  chandelier.position.set(0, 5.4, 1.2);
  scene.add(chandelier);

  const floor = new THREE.Mesh(
    new THREE.PlaneGeometry(24, 18),
    new THREE.MeshStandardMaterial({ map: makeWoodTexture(THREE), roughness: 0.72 })
  );
  floor.rotation.x = -Math.PI / 2;
  scene.add(floor);

  const backWall = new THREE.Mesh(
    new THREE.BoxGeometry(22, 9.5, 0.4),
    new THREE.MeshStandardMaterial({ color: 0x222742, roughness: 0.8 })
  );
  backWall.position.set(0, 4.75, -5.0);
  scene.add(backWall);

  const goldMat = new THREE.MeshStandardMaterial({ color: 0xd9a441, roughness: 0.35, metalness: 0.55 });
  const trim = new THREE.Mesh(new THREE.BoxGeometry(22, 0.16, 0.52), goldMat);
  trim.position.set(0, 2.2, -4.92);
  scene.add(trim);

  const frameOuter = new THREE.Mesh(new THREE.BoxGeometry(4.0, 2.65, 0.2), goldMat);
  frameOuter.position.set(0, 3.75, -4.78);
  addInkEdges(THREE, frameOuter);
  scene.add(frameOuter);

  const paintings = {
    eiffel_blueprint: makePaintingTexture(THREE, 'eiffel_blueprint'),
    eiffel_blueprint_clean: makePaintingTexture(THREE, 'eiffel_blueprint_clean'),
    money_box_1920: makePaintingTexture(THREE, 'money_box_1920'),
    crillon_crest: makePaintingTexture(THREE, 'crillon_crest'),
  };
  const paintingMat = new THREE.MeshBasicMaterial({ map: paintings.eiffel_blueprint });
  const painting = new THREE.Mesh(new THREE.PlaneGeometry(3.65, 2.3), paintingMat);
  painting.position.set(0, 3.75, -4.66);
  scene.add(painting);

  const curtainMat = new THREE.MeshStandardMaterial({ color: 0x6b1828, roughness: 0.85 });
  for (const cx of [-6.4, 6.4]) {
    const curt = new THREE.Mesh(new THREE.BoxGeometry(2.6, 9.2, 0.9), curtainMat);
    curt.position.set(cx, 4.6, -4.2);
    addInkEdges(THREE, curt);
    scene.add(curt);
  }

  const desk = new THREE.Mesh(
    new THREE.BoxGeometry(7.2, 1.5, 2.4),
    new THREE.MeshStandardMaterial({ color: 0x452617, roughness: 0.65 })
  );
  desk.position.set(0, 0.75, -1.6);
  addInkEdges(THREE, desk);
  scene.add(desk);

  const lampShade = new THREE.Mesh(
    new THREE.ConeGeometry(0.45, 0.35, 12),
    new THREE.MeshStandardMaterial({ color: 0x15803d, emissive: 0x166534, emissiveIntensity: 0.65 })
  );
  lampShade.position.set(-2.4, 2.25, -1.4);
  scene.add(lampShade);
  const lampStand = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.16, 0.65, 10), goldMat);
  lampStand.position.set(-2.4, 1.82, -1.4);
  scene.add(lampStand);

  const briefcase = new THREE.Mesh(
    new THREE.BoxGeometry(1.5, 0.95, 0.45),
    new THREE.MeshStandardMaterial({ color: 0x5c3317, roughness: 0.6 })
  );
  briefcase.position.set(1.9, 1.98, -1.35);
  briefcase.rotation.y = -0.25;
  addInkEdges(THREE, briefcase);
  scene.add(briefcase);

  const moneyTagMat = new THREE.SpriteMaterial({
    map: makeBillboardSignTexture(THREE, '70.000 FRANC · TIỀN MẶT', '#451A03', '#FACC15', '#FEF08A'),
  });
  const moneyTag = new THREE.Sprite(moneyTagMat);
  moneyTag.scale.set(2.8, 0.7, 1);
  moneyTag.position.set(1.9, 2.95, -1.3);
  scene.add(moneyTag);

  const dustCount = 90;
  const dBase = new Float32Array(dustCount * 3);
  const dCurr = new Float32Array(dustCount * 3);
  for (let i = 0; i < dustCount; i++) {
    dBase[i * 3] = ((i * 53) % 160) / 10 - 8;
    dBase[i * 3 + 1] = ((i * 37) % 65) / 10 + 0.6;
    dBase[i * 3 + 2] = ((i * 23) % 80) / 10 - 3.5;
  }
  const dustGeo = new THREE.BufferGeometry();
  dustGeo.setAttribute('position', new THREE.BufferAttribute(dCurr, 3));
  const dustPts = new THREE.Points(
    dustGeo,
    new THREE.PointsMaterial({ color: 0xffe6a3, size: 0.08, transparent: true, opacity: 0.65 })
  );
  scene.add(dustPts);

  return {
    scene,
    update(sceneSpec, localT, progress, globalT, opts = {}) {
      const extra = sceneSpec.world_extra || {};
      const isThumb = Boolean(opts.isThumbnailMode);

      // Context-aware painting switching (zero spoilers, zero Paris-in-US mismatch!)
      let pMode = extra.painting_mode || 'eiffel_blueprint';
      if (isThumb && pMode === 'eiffel_blueprint') pMode = 'eiffel_blueprint_clean';
      paintingMat.map = paintings[pMode] || paintings.eiffel_blueprint;
      paintingMat.needsUpdate = true;

      // Hide money tag unless explicitly enabled (or legacy pilot with no world_extra)
      const hasExplicitFlag = typeof extra.show_money_tag === 'boolean';
      const showMoney = isThumb ? false : (hasExplicitFlag ? extra.show_money_tag : true);
      moneyTag.visible = showMoney;
      briefcase.visible = showMoney || Boolean(extra.show_briefcase);
      if (showMoney) {
        const mText = extra.money_tag_text || '70.000 FRANC · TIỀN MẶT';
        moneyTagMat.map = makeBillboardSignTexture(THREE, mText, '#451A03', '#FACC15', '#FEF08A');
        moneyTagMat.needsUpdate = true;
      }

      chandelier.intensity = 39 + Math.sin(globalT * 2.2) * 3.5;
      const arr = dustGeo.attributes.position.array;
      for (let i = 0; i < dustCount; i++) {
        arr[i * 3] = dBase[i * 3] + Math.sin(globalT * 0.5 + i) * 0.25;
        arr[i * 3 + 1] = dBase[i * 3 + 1] + Math.cos(globalT * 0.4 + i) * 0.18;
        arr[i * 3 + 2] = dBase[i * 3 + 2];
      }
      dustGeo.attributes.position.needsUpdate = true;
    },
  };
}

function buildEiffelPlaza1925(THREE) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x6da6e2);
  scene.fog = new THREE.FogExp2(0x88b9eb, 0.014);

  const hemi = new THREE.HemisphereLight(0xfef9c3, 0x3b4d7a, 1.9);
  scene.add(hemi);
  const sun = new THREE.DirectionalLight(0xfff1cc, 1.45);
  sun.position.set(10, 16, 12);
  scene.add(sun);

  const plaza = new THREE.Mesh(
    new THREE.PlaneGeometry(50, 36),
    new THREE.MeshStandardMaterial({ map: makeCobblestoneTexture(THREE, true), roughness: 0.85 })
  );
  plaza.rotation.x = -Math.PI / 2;
  scene.add(plaza);

  const lawnMat = new THREE.MeshStandardMaterial({ color: 0x3f7d4c, roughness: 0.9 });
  for (const lx of [-11.5, 11.5]) {
    const lawn = new THREE.Mesh(new THREE.BoxGeometry(11, 0.16, 26), lawnMat);
    lawn.position.set(lx, 0.08, -2);
    addInkEdges(THREE, lawn, 0x1d3b24);
    scene.add(lawn);
  }

  const trunkMat = new THREE.MeshStandardMaterial({ color: 0x5c3a21, roughness: 0.85 });
  const leafMat = new THREE.MeshStandardMaterial({ color: 0x2f6b3e, roughness: 0.8 });
  for (const tx of [-8.2, -9.8, 8.2, 9.8]) {
    for (const tz of [-6.0, -1.0, 3.5]) {
      const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.24, 1.6, 8), trunkMat);
      trunk.position.set(tx, 0.8, tz);
      const foliage = new THREE.Mesh(new THREE.DodecahedronGeometry(1.05, 0), leafMat);
      foliage.position.set(tx, 2.35, tz);
      addInkEdges(THREE, foliage, 0x16321e);
      scene.add(trunk, foliage);
    }
  }

  const heroEiffel = buildStylizedEiffelTower(THREE, 1.75, 0xf59e0b);
  heroEiffel.position.set(0.0, 0, -9.2);
  scene.add(heroEiffel);

  // Authentic 1925 black luxury limousine parked near plaza edge!
  const limo = buildVintageLimousine(THREE, 1, 0x151a28);
  limo.position.set(-5.6, 0.02, -1.8);
  limo.rotation.y = 0.28;
  scene.add(limo);

  const signMat = new THREE.SpriteMaterial({
    map: makeBillboardSignTexture(THREE, '7.300 TẤN SẮT · THÁP EIFFEL', '#111827', '#FACC15', '#FEF08A'),
  });
  const sign = new THREE.Sprite(signMat);
  sign.scale.set(5.4, 1.0, 1);
  sign.position.set(4.1, 5.1, -5.2);
  scene.add(sign);

  return {
    scene,
    update(sceneSpec, localT, progress, globalT, opts = {}) {
      const extra = sceneSpec.world_extra || {};
      const isDusk = sceneSpec.time_of_day === 'dusk' || sceneSpec.time_of_day === 'night';
      scene.background.setHex(isDusk ? 0x1f254d : 0x6da6e2);
      scene.fog.color.setHex(isDusk ? 0x2c2e59 : 0x88b9eb);
      hemi.intensity = isDusk ? 1.28 : 1.9;
      heroEiffel.userData.setGlowBoost(isDusk);

      limo.visible = extra.show_limo !== false;
      const hidePlaque = Boolean(extra.hide_plaque || opts.isThumbnailMode || extra.plaque_text === '');
      sign.visible = !hidePlaque;
      if (!hidePlaque) {
        const pText = extra.plaque_text || '7.300 TẤN SẮT · THÁP EIFFEL';
        signMat.map = makeBillboardSignTexture(THREE, pText, '#111827', '#FACC15', '#FEF08A');
        signMat.needsUpdate = true;
      }
      sign.position.y = 5.15 + Math.sin(globalT * 1.8) * 0.1;
    },
  };
}

function buildTrainEurope1925(THREE) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x0b1129);
  scene.fog = new THREE.FogExp2(0x101836, 0.021);

  const hemi = new THREE.HemisphereLight(0x88a8f0, 0x1c2042, 1.2);
  scene.add(hemi);
  const moon = new THREE.DirectionalLight(0xc7dcff, 1.05);
  moon.position.set(8, 14, 10);
  scene.add(moon);

  const moonDisc = new THREE.Mesh(
    new THREE.SphereGeometry(1.5, 18, 18),
    new THREE.MeshBasicMaterial({ color: 0xfef3c7 })
  );
  moonDisc.position.set(8.2, 7.6, -22);
  scene.add(moonDisc);

  const ground = new THREE.Mesh(
    new THREE.PlaneGeometry(80, 34),
    new THREE.MeshStandardMaterial({ color: 0x1e294a, roughness: 0.9 })
  );
  ground.rotation.x = -Math.PI / 2;
  scene.add(ground);

  const railMat = new THREE.MeshStandardMaterial({ color: 0x94a3b8, metalness: 0.65, roughness: 0.35 });
  for (const rz of [-1.2, 0.2]) {
    const rail = new THREE.Mesh(new THREE.BoxGeometry(60, 0.12, 0.14), railMat);
    rail.position.set(0, 0.06, rz);
    scene.add(rail);
  }
  // Wooden rail sleepers
  const sleeperMat = new THREE.MeshStandardMaterial({ color: 0x3b2618, roughness: 0.9 });
  const sleepers = new THREE.Group();
  for (let s = -24; s <= 24; s += 1.2) {
    const sl = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.06, 2.0), sleeperMat);
    sl.position.set(s, 0.03, -0.5);
    sleepers.add(sl);
  }
  scene.add(sleepers);

  const treeGroup = new THREE.Group();
  const pineMat = new THREE.MeshStandardMaterial({ color: 0x172540, roughness: 0.9 });
  const hillMat = new THREE.MeshStandardMaterial({ color: 0x192347, roughness: 0.9 });
  for (let i = 0; i < 20; i++) {
    const px = -28 + i * 3.0;
    const cone = new THREE.Mesh(new THREE.ConeGeometry(0.95, 3.6 + (i % 3) * 0.7, 7), pineMat);
    cone.position.set(px, 1.8, -6.5 - (i % 4) * 1.5);
    addInkEdges(THREE, cone, 0x0b1024);
    treeGroup.add(cone);
  }
  for (let h = 0; h < 6; h++) {
    const hill = new THREE.Mesh(new THREE.ConeGeometry(6.5, 5.2, 6), hillMat);
    hill.position.set(-24 + h * 10, 2.5, -16);
    treeGroup.add(hill);
  }
  scene.add(treeGroup);

  // Upgraded 1925 Orient Express Locomotive + Passenger Coach
  const trainGroup = new THREE.Group();
  const coachBodyMat = new THREE.MeshStandardMaterial({ color: 0x1e3a5f, roughness: 0.5 });
  const goldTrimMat = new THREE.MeshStandardMaterial({ color: 0xeab308, metalness: 0.55, roughness: 0.3 });
  const darkIronMat = new THREE.MeshStandardMaterial({ color: 0x1b202e, roughness: 0.5, metalness: 0.45 });
  const steelMat = new THREE.MeshStandardMaterial({ color: 0x94a3b8, metalness: 0.75, roughness: 0.25 });
  const warmWinMat = new THREE.MeshStandardMaterial({
    color: 0xffe68a,
    emissive: 0xf59e0b,
    emissiveIntensity: 0.95,
  });
  const fireboxMat = new THREE.MeshStandardMaterial({
    color: 0xfb923c,
    emissive: 0xea580c,
    emissiveIntensity: 1.15,
  });

  // Passenger Coach with clerestory roof & brass trim
  const coach = new THREE.Mesh(new THREE.BoxGeometry(7.2, 2.45, 2.1), coachBodyMat);
  coach.position.set(-3.1, 2.02, -0.5);
  addInkEdges(THREE, coach, 0x0b0f1c);
  trainGroup.add(coach);
  const coachRoof = new THREE.Mesh(new THREE.BoxGeometry(7.5, 0.28, 2.26), darkIronMat);
  coachRoof.position.set(-3.1, 3.36, -0.5);
  addInkEdges(THREE, coachRoof);
  trainGroup.add(coachRoof);
  const clerestory = new THREE.Mesh(new THREE.BoxGeometry(6.5, 0.24, 1.3), coachBodyMat);
  clerestory.position.set(-3.1, 3.58, -0.5);
  trainGroup.add(clerestory);
  const goldStripe = new THREE.Mesh(new THREE.BoxGeometry(7.24, 0.14, 2.14), goldTrimMat);
  goldStripe.position.set(-3.1, 1.38, -0.5);
  trainGroup.add(goldStripe);

  for (let w = 0; w < 5; w++) {
    const win = new THREE.Mesh(new THREE.PlaneGeometry(0.92, 0.92), warmWinMat);
    win.position.set(-5.7 + w * 1.3, 2.34, 0.57);
    trainGroup.add(win);
  }

  // Engineer Cab (connects coach & steam boiler!)
  const cab = new THREE.Mesh(new THREE.BoxGeometry(1.75, 2.5, 2.08), darkIronMat);
  cab.position.set(1.55, 2.12, -0.5);
  addInkEdges(THREE, cab, 0x090d16);
  trainGroup.add(cab);
  const cabRoof = new THREE.Mesh(new THREE.BoxGeometry(2.05, 0.22, 2.24), goldTrimMat);
  cabRoof.position.set(1.55, 3.45, -0.5);
  trainGroup.add(cabRoof);
  const cabWin = new THREE.Mesh(new THREE.PlaneGeometry(0.88, 0.82), fireboxMat);
  cabWin.position.set(1.55, 2.55, 0.56);
  trainGroup.add(cabWin);

  // Steam Boiler + Brass Boiler Bands + Steam Dome + Chimney + Cowcatcher
  const engine = new THREE.Mesh(new THREE.CylinderGeometry(0.88, 0.92, 3.45, 16), darkIronMat);
  engine.rotation.z = Math.PI / 2;
  engine.position.set(4.1, 2.02, -0.5);
  addInkEdges(THREE, engine);
  trainGroup.add(engine);

  for (const bx of [2.9, 3.9, 4.9]) {
    const band = new THREE.Mesh(new THREE.TorusGeometry(0.92, 0.045, 8, 18), goldTrimMat);
    band.rotation.y = Math.PI / 2;
    band.position.set(bx, 2.02, -0.5);
    trainGroup.add(band);
  }

  const dome = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.36, 0.52, 12), goldTrimMat);
  dome.position.set(3.45, 3.05, -0.5);
  trainGroup.add(dome);

  const chimney = new THREE.Mesh(new THREE.CylinderGeometry(0.30, 0.22, 1.25, 12), darkIronMat);
  chimney.position.set(5.15, 3.22, -0.5);
  trainGroup.add(chimney);
  const chimneyRim = new THREE.Mesh(new THREE.TorusGeometry(0.30, 0.05, 8, 14), goldTrimMat);
  chimneyRim.rotation.x = Math.PI / 2;
  chimneyRim.position.set(5.15, 3.84, -0.5);
  trainGroup.add(chimneyRim);

  // Front cowcatcher wedge
  const cowcatcher = new THREE.Mesh(new THREE.ConeGeometry(0.82, 1.15, 4), darkIronMat);
  cowcatcher.rotation.z = -Math.PI / 2;
  cowcatcher.rotation.x = Math.PI / 4;
  cowcatcher.position.set(6.2, 0.82, -0.5);
  trainGroup.add(cowcatcher);

  const headlight = new THREE.Mesh(new THREE.SphereGeometry(0.24, 10, 10), warmWinMat);
  headlight.position.set(5.9, 2.18, -0.5);
  trainGroup.add(headlight);
  const headBeam = new THREE.PointLight(0xffd670, 38, 16, 1.35);
  headBeam.position.set(7.0, 2.15, -0.5);
  trainGroup.add(headBeam);

  // Slim dark-iron wheels with brass rims + animated connecting piston rod
  const wheelRimMat = new THREE.MeshStandardMaterial({ color: 0x334155, metalness: 0.6, roughness: 0.35 });
  for (const [wx, r] of [
    [-5.6, 0.44],
    [-4.3, 0.44],
    [-1.7, 0.44],
    [-0.4, 0.44],
    [2.1, 0.56],
    [3.5, 0.56],
    [4.9, 0.48],
  ]) {
    for (const wz of [-1.52, 0.52]) {
      const wheel = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 0.16, 16), wheelRimMat);
      wheel.rotation.x = Math.PI / 2;
      wheel.position.set(wx, r + 0.08, wz);
      trainGroup.add(wheel);
      const hub = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.42, r * 0.42, 0.2, 10), goldTrimMat);
      hub.rotation.x = Math.PI / 2;
      hub.position.set(wx, r + 0.08, wz);
      trainGroup.add(hub);
    }
  }
  // Animated locomotive connecting rod on foreground side
  const pistonRod = new THREE.Mesh(new THREE.BoxGeometry(3.1, 0.12, 0.08), steelMat);
  pistonRod.position.set(3.5, 0.64, 0.66);
  trainGroup.add(pistonRod);

  scene.add(trainGroup);

  // Soft translucent steam puffs trailing LOWER & BEHIND so they NEVER block the top route sign!
  const puffs = [];
  const puffMat = new THREE.MeshStandardMaterial({
    color: 0xdbeafe,
    transparent: true,
    opacity: 0.38,
    roughness: 1.0,
  });
  for (let p = 0; p < 7; p++) {
    const sp = new THREE.Mesh(new THREE.SphereGeometry(0.28 + p * 0.05, 10, 10), puffMat);
    scene.add(sp);
    puffs.push(sp);
  }

  // Route sign positioned cleanly BELOW top HUD pills and ABOVE steam trail
  const routeSignMat = new THREE.SpriteMaterial({
    map: makeBillboardSignTexture(THREE, 'ORIENT EXPRESS · PARIS ➔ VIÊN', '#0F172A', '#FACC15', '#FFFFFF'),
  });
  const routeSign = new THREE.Sprite(routeSignMat);
  routeSign.scale.set(5.6, 0.96, 1);
  routeSign.position.set(0.0, 4.95, -1.3);
  scene.add(routeSign);

  return {
    scene,
    update(sceneSpec, localT, progress, globalT, opts = {}) {
      const extra = sceneSpec.world_extra || {};
      const rev = Boolean(extra.reverse_direction);
      const dirSign = rev ? -1 : 1;

      const scroll = (globalT * 5.6) % 6.0;
      treeGroup.position.x = -scroll * dirSign;
      sleepers.position.x = -((globalT * 9.0) % 1.2) * dirSign;
      trainGroup.position.y = Math.abs(Math.sin(globalT * 11.0)) * 0.05;
      pistonRod.position.x = 3.5 + Math.cos(globalT * 12.0) * 0.24;
      pistonRod.position.y = 0.64 + Math.sin(globalT * 12.0) * 0.20;

  // Keep steam puffs cleanly below y=4.45 and behind routeSign!
      for (let p = 0; p < puffs.length; p++) {
        const u = (globalT * 1.15 + p / puffs.length) % 1;
        puffs[p].position.set(5.15 - u * 8.6, 3.78 + Math.sin(u * Math.PI * 0.65) * 0.52, -1.75 - u * 0.7);
        puffs[p].scale.setScalar(0.36 + u * 0.78);
      }

      const hideSign = Boolean(extra.hide_signs || opts.isThumbnailMode);
      routeSign.visible = !hideSign;
      if (!hideSign) {
        const rText = extra.route_text || 'ORIENT EXPRESS · PARIS ➔ VIÊN';
        routeSignMat.map = makeBillboardSignTexture(THREE, rText, '#0F172A', '#FACC15', '#FFFFFF');
        routeSignMat.needsUpdate = true;
      }
    },
  };
}

function makeWantedBoardTexture(THREE, mode = 'paris_wanted') {
  const c = document.createElement('canvas');
  c.width = 640;
  c.height = 420;
  const ctx = c.getContext('2d');
  ctx.fillStyle = '#7C5332';
  ctx.fillRect(0, 0, 640, 420);
  ctx.strokeStyle = '#3B2314';
  ctx.lineWidth = 14;
  ctx.strokeRect(7, 7, 626, 406);

  ctx.strokeStyle = '#DC2626';
  ctx.lineWidth = 4;
  ctx.beginPath();
  ctx.moveTo(150, 145); ctx.lineTo(320, 210); ctx.lineTo(500, 140);
  ctx.moveTo(320, 210); ctx.lineTo(485, 305);
  ctx.stroke();

  if (mode === 'alcatraz_file') {
    // US Secret Service / Alcatraz 1935 File Board (for S29!)
    ctx.fillStyle = '#F5ECD7';
    ctx.fillRect(55, 65, 170, 180);
    ctx.fillStyle = '#1E293B';
    ctx.font = 'bold 19px Arial';
    ctx.fillText('MẬT VỤ MỸ', 72, 102);
    ctx.fillStyle = '#B91C1C';
    ctx.font = 'bold 17px Arial';
    ctx.fillText('TIỀN GIẢ · 1935', 72, 134);
    ctx.fillStyle = '#334155';
    ctx.font = '15px Arial';
    ctx.fillText('• 47 bí danh giả', 72, 174);
    ctx.fillText('• Án 20 năm tù', 72, 202);

    ctx.fillStyle = '#FEF3C7';
    ctx.fillRect(245, 55, 195, 250);
    ctx.fillStyle = '#1D4ED8';
    ctx.fillRect(255, 65, 175, 40);
    ctx.fillStyle = '#FFFFFF';
    ctx.font = '900 22px Arial';
    ctx.textAlign = 'center';
    ctx.fillText('ĐÃ BẮT GIỮ', 342, 92);
    ctx.fillStyle = '#1E2233';
    ctx.fillRect(318, 122, 48, 30);
    ctx.fillRect(306, 148, 72, 8);
    ctx.fillStyle = '#FFFFFF';
    ctx.strokeStyle = '#161822';
    ctx.lineWidth = 3;
    ctx.beginPath(); ctx.arc(342, 188, 28, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#161822';
    ctx.font = 'bold 20px Arial';
    ctx.fillText('VICTOR LUSTIG', 342, 246);
    ctx.fillStyle = '#DC2626';
    ctx.font = 'bold 16px Arial';
    ctx.fillText('ALCATRAZ · 1935', 342, 276);

    ctx.textAlign = 'left';
    ctx.fillStyle = '#E2E8F0';
    ctx.fillRect(460, 80, 140, 150);
    ctx.fillStyle = '#0F172A';
    ctx.font = 'bold 18px Arial';
    ctx.fillText('NHÀ TÙ', 478, 114);
    ctx.fillText('ALCATRAZ', 478, 138);
    ctx.fillStyle = '#1D4ED8';
    ctx.font = 'bold 16px Arial';
    ctx.fillText('HỒ SƠ ĐÓNG!', 474, 178);
  } else {
    ctx.fillStyle = '#F5ECD7';
    ctx.fillRect(55, 65, 170, 180);
    ctx.fillStyle = '#1E293B';
    ctx.font = 'bold 20px Arial';
    ctx.fillText('THÁP EIFFEL', 75, 102);
    ctx.fillStyle = '#B91C1C';
    ctx.font = 'bold 18px Arial';
    ctx.fillText('BÁN LẦN 1 & 2', 75, 134);
    ctx.fillStyle = '#334155';
    ctx.font = '15px Arial';
    ctx.fillText('• 70.000 Franc', 75, 174);
    ctx.fillText('• Hôtel Crillon', 75, 202);

    ctx.fillStyle = '#FEF3C7';
    ctx.fillRect(245, 55, 195, 250);
    ctx.fillStyle = '#DC2626';
    ctx.fillRect(255, 65, 175, 40);
    ctx.fillStyle = '#FFFFFF';
    ctx.font = '900 26px Arial';
    ctx.textAlign = 'center';
    ctx.fillText('TRUY NÃ', 342, 93);
    ctx.fillStyle = '#1E2233';
    ctx.fillRect(318, 122, 48, 30);
    ctx.fillRect(306, 148, 72, 8);
    ctx.fillStyle = '#FFFFFF';
    ctx.strokeStyle = '#161822';
    ctx.lineWidth = 3;
    ctx.beginPath(); ctx.arc(342, 188, 28, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#161822';
    ctx.font = 'bold 20px Arial';
    ctx.fillText('VICTOR LUSTIG', 342, 246);
    ctx.fillStyle = '#B91C1C';
    ctx.font = 'bold 16px Arial';
    ctx.fillText('47 BÍ DANH GIẢ', 342, 276);

    ctx.textAlign = 'left';
    ctx.fillStyle = '#E2E8F0';
    ctx.fillRect(460, 80, 140, 150);
    ctx.fillStyle = '#0F172A';
    ctx.font = 'bold 18px Arial';
    ctx.fillText('CẢNH SÁT', 478, 114);
    ctx.fillText('PARIS', 478, 138);
    ctx.fillStyle = '#DC2626';
    ctx.font = 'bold 16px Arial';
    ctx.fillText('KHẨN CẤP!', 478, 178);
  }

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function buildPoliceOfficeParis1925(THREE) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x131b2e);
  scene.fog = new THREE.FogExp2(0x131b2e, 0.024);

  const hemi = new THREE.HemisphereLight(0x93c5fd, 0x1e293b, 1.15);
  scene.add(hemi);
  const lamp = new THREE.PointLight(0xfde68a, 34, 18, 1.4);
  lamp.position.set(0, 4.8, 1.8);
  scene.add(lamp);

  const floor = new THREE.Mesh(
    new THREE.PlaneGeometry(24, 18),
    new THREE.MeshStandardMaterial({ map: makeWoodTexture(THREE), roughness: 0.8 })
  );
  floor.rotation.x = -Math.PI / 2;
  scene.add(floor);

  const backWall = new THREE.Mesh(
    new THREE.BoxGeometry(22, 9.5, 0.4),
    new THREE.MeshStandardMaterial({ color: 0x243049, roughness: 0.85 })
  );
  backWall.position.set(0, 4.75, -5.0);
  scene.add(backWall);

  const boards = {
    paris_wanted: makeWantedBoardTexture(THREE, 'paris_wanted'),
    alcatraz_file: makeWantedBoardTexture(THREE, 'alcatraz_file'),
  };
  const boardMat = new THREE.MeshBasicMaterial({ map: boards.paris_wanted });
  const board = new THREE.Mesh(new THREE.PlaneGeometry(5.3, 3.4), boardMat);
  board.position.set(0, 3.65, -4.72);
  scene.add(board);

  const cabMat = new THREE.MeshStandardMaterial({ color: 0x475569, roughness: 0.55, metalness: 0.3 });
  for (const cx of [-5.8, 5.8]) {
    const cab = new THREE.Mesh(new THREE.BoxGeometry(2.1, 4.4, 1.6), cabMat);
    cab.position.set(cx, 2.2, -4.0);
    addInkEdges(THREE, cab);
    scene.add(cab);
  }

  const desk = new THREE.Mesh(
    new THREE.BoxGeometry(6.4, 1.45, 2.1),
    new THREE.MeshStandardMaterial({ color: 0x3f2a1d, roughness: 0.7 })
  );
  desk.position.set(0, 0.72, -1.6);
  addInkEdges(THREE, desk);
  scene.add(desk);

  const signMat = new THREE.SpriteMaterial({
    map: makeBillboardSignTexture(THREE, 'SỞ CẢNH SÁT PARIS', '#1E293B', '#EF4444', '#FCA5A5'),
  });
  const sign = new THREE.Sprite(signMat);
  sign.scale.set(4.5, 0.78, 1);
  sign.position.set(0, 5.52, -4.5);
  scene.add(sign);

  return {
    scene,
    update(sceneSpec, localT, progress, globalT, opts = {}) {
      const extra = sceneSpec.world_extra || {};
      const bMode = extra.board_mode || 'paris_wanted';
      boardMat.map = boards[bMode] || boards.paris_wanted;
      boardMat.needsUpdate = true;

      const hideSign = Boolean(extra.hide_signs || opts.isThumbnailMode);
      sign.visible = !hideSign;
      if (!hideSign) {
        const sText = extra.office_sign || 'SỞ CẢNH SÁT PARIS';
        const borderCol = bMode === 'alcatraz_file' ? '#38BDF8' : '#EF4444';
        const txtCol = bMode === 'alcatraz_file' ? '#E0F2FE' : '#FCA5A5';
        signMat.map = makeBillboardSignTexture(THREE, sText, '#1E293B', borderCol, txtCol);
        signMat.needsUpdate = true;
      }

      lamp.intensity = 33 + Math.sin(globalT * 3.1) * 2.8;
    },
  };
}

// NEW 7th 3D World Kit: 1920s Chicago Art Deco Noir Night Street (for Al Capone / US Crime episodes!)
function buildChicago1920sNight(THREE) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x090e1c);
  scene.fog = new THREE.FogExp2(0x10182d, 0.022);

  const hemi = new THREE.HemisphereLight(0x60a5fa, 0x1e1b2e, 1.15);
  scene.add(hemi);
  const rimLight = new THREE.DirectionalLight(0x93c5fd, 0.9);
  rimLight.position.set(-10, 15, 8);
  scene.add(rimLight);
  const jazzGlow = new THREE.PointLight(0xf59e0b, 42, 22, 1.35);
  jazzGlow.position.set(-4.2, 4.4, -1.8);
  scene.add(jazzGlow);
  const neonRedGlow = new THREE.PointLight(0xef4444, 24, 16, 1.5);
  neonRedGlow.position.set(4.5, 4.5, -2.2);
  scene.add(neonRedGlow);

  // Wet Chicago asphalt street + concrete sidewalks
  const road = new THREE.Mesh(
    new THREE.PlaneGeometry(52, 28),
    new THREE.MeshStandardMaterial({ map: makeWetAsphaltTexture(THREE), roughness: 0.42, metalness: 0.18 })
  );
  road.rotation.x = -Math.PI / 2;
  road.position.set(0, 0, 2);
  scene.add(road);

  const curbMat = new THREE.MeshStandardMaterial({ color: 0x334155, roughness: 0.85 });
  const sidewalk = new THREE.Mesh(new THREE.BoxGeometry(52, 0.24, 5.2), curbMat);
  sidewalk.position.set(0, 0.12, -3.5);
  addInkEdges(THREE, sidewalk);
  scene.add(sidewalk);

  // Midground Art Deco brick buildings & speakeasy facades (left & right with skyline avenue center!)
  const brickDark = makeBrickTexture(THREE, '#4C282B', '#1C141E');
  const stoneMat = new THREE.MeshStandardMaterial({ color: 0x263147, roughness: 0.72 });
  const winGoldMat = new THREE.MeshStandardMaterial({
    color: 0xfef08a,
    emissive: 0xf59e0b,
    emissiveIntensity: 0.95,
  });
  const winCyanMat = new THREE.MeshStandardMaterial({
    color: 0x7dd3fc,
    emissive: 0x0284c7,
    emissiveIntensity: 0.7,
  });

  const midBuildings = [
    { cx: -10.5, bw: 4.8, bh: 7.8, useBrick: false },
    { cx: -5.4, bw: 4.6, bh: 6.4, useBrick: true },
    { cx: 5.8, bw: 4.6, bh: 7.2, useBrick: false },
    { cx: 10.8, bw: 4.8, bh: 8.6, useBrick: true },
  ];
  for (let i = 0; i < midBuildings.length; i++) {
    const b = midBuildings[i];
    const mesh = new THREE.Mesh(
      new THREE.BoxGeometry(b.bw, b.bh, 4.0),
      b.useBrick ? new THREE.MeshStandardMaterial({ map: brickDark, roughness: 0.8 }) : stoneMat
    );
    mesh.position.set(b.cx, b.bh / 2, -7.2);
    addInkEdges(THREE, mesh, 0x0b0f1c);
    scene.add(mesh);

    // Art Deco stepped crown
    const crown = new THREE.Mesh(new THREE.BoxGeometry(b.bw * 0.76, 1.0, 3.2), stoneMat);
    crown.position.set(b.cx, b.bh + 0.5, -7.2);
    addInkEdges(THREE, crown, 0x0b0f1c);
    scene.add(crown);

    // Lit Art Deco window columns
    for (let fl = 0; fl < 3; fl++) {
      for (let wc = 0; wc < 3; wc++) {
        const isWarm = (i + fl + wc) % 3 !== 0;
        const win = new THREE.Mesh(new THREE.PlaneGeometry(0.68, 1.15), isWarm ? winGoldMat : winCyanMat);
        win.position.set(b.cx - b.bw * 0.28 + wc * (b.bw * 0.28), 2.1 + fl * 1.75, -5.18);
        scene.add(win);
      }
    }
  }

  // Iconic Chicago Art Deco Skyscraper Silhouette rising down the central avenue!
  const skyMat = new THREE.MeshStandardMaterial({ color: 0x162038, roughness: 0.7 });
  const skyscrapers = [
    { x: -1.8, w: 2.6, h: 11.5, z: -16.5 },
    { x: 0.6, w: 3.1, h: 14.5, z: -18.0 },
    { x: 3.1, w: 2.4, h: 10.8, z: -16.2 },
  ];
  for (const sk of skyscrapers) {
    const tower = new THREE.Mesh(new THREE.BoxGeometry(sk.w, sk.h, 2.6), skyMat);
    tower.position.set(sk.x, sk.h / 2, sk.z);
    addInkEdges(THREE, tower, 0x0a0f1f);
    scene.add(tower);
    // Art Deco spire top
    const topCap = new THREE.Mesh(new THREE.BoxGeometry(sk.w * 0.62, 1.8, 1.8), skyMat);
    topCap.position.set(sk.x, sk.h + 0.9, sk.z);
    scene.add(topCap);
    const spire = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.14, 2.2, 6), winGoldMat);
    spire.position.set(sk.x, sk.h + 2.8, sk.z);
    scene.add(spire);
    // Vertical lit skyscraper window strip
    const strip = new THREE.Mesh(new THREE.PlaneGeometry(sk.w * 0.45, sk.h * 0.68), winGoldMat);
    strip.position.set(sk.x, sk.h * 0.56, sk.z + 1.32);
    scene.add(strip);
  }

  // Iconic Chicago Elevated Train ("The L") steel girder bridge across the background!
  const girderMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, metalness: 0.55, roughness: 0.5 });
  const bridge = new THREE.Mesh(new THREE.BoxGeometry(26, 0.75, 1.8), girderMat);
  bridge.position.set(0, 4.95, -10.8);
  addInkEdges(THREE, bridge, 0x090d16);
  scene.add(bridge);
  for (const px of [-6.8, -2.2, 2.4, 7.0]) {
    const pillar = new THREE.Mesh(new THREE.BoxGeometry(0.38, 4.95, 0.38), girderMat);
    pillar.position.set(px, 2.47, -10.8);
    scene.add(pillar);
  }

  // 1920s Black Gangster Sedan parked at right curb
  const sedan = buildVintageLimousine(THREE, -1, 0x111521);
  sedan.position.set(5.4, 0.02, -0.8);
  sedan.rotation.y = -0.18;
  sedan.scale.multiplyScalar(0.88);
  scene.add(sedan);

  // Vintage Chicago globe streetlamps
  const poleMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.45 });
  for (const lx of [-7.8, -2.5, 2.6, 8.2]) {
    const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.11, 3.8, 8), poleMat);
    pole.position.set(lx, 1.9, -3.5);
    scene.add(pole);
    const globe = new THREE.Mesh(new THREE.SphereGeometry(0.26, 12, 12), winGoldMat);
    globe.position.set(lx, 3.9, -3.5);
    scene.add(globe);
  }

  // Glowing Speakeasy / Chicago Neon Marquee
  const marqueeMat = new THREE.MeshBasicMaterial({
    map: makeBillboardSignTexture(THREE, 'CHICAGO · 1926 · LEXINGTON CLUB', '#2A0A12', '#F59E0B', '#FEF08A'),
    transparent: true,
  });
  const marquee = new THREE.Mesh(new THREE.PlaneGeometry(4.2, 0.85), marqueeMat);
  marquee.position.set(-5.2, 4.6, -5.05);
  scene.add(marquee);

  // Subtle night mist/rain particles
  const rainCount = 150;
  const rBase = new Float32Array(rainCount * 3);
  const rCurr = new Float32Array(rainCount * 3);
  for (let i = 0; i < rainCount; i++) {
    rBase[i * 3] = ((i * 67) % 260) / 10 - 13;
    rBase[i * 3 + 1] = ((i * 43) % 110) / 10;
    rBase[i * 3 + 2] = ((i * 31) % 130) / 10 - 6;
  }
  const rainGeo = new THREE.BufferGeometry();
  rainGeo.setAttribute('position', new THREE.BufferAttribute(rCurr, 3));
  const rainPts = new THREE.Points(
    rainGeo,
    new THREE.PointsMaterial({ color: 0xbae6fd, size: 0.09, transparent: true, opacity: 0.55 })
  );
  scene.add(rainPts);

  return {
    scene,
    update(sceneSpec, localT, progress, globalT, opts = {}) {
      const extra = sceneSpec.world_extra || {};
      const hideSign = Boolean(extra.hide_signs || opts.isThumbnailMode || extra.marquee_text === '');
      marquee.visible = !hideSign;
      if (!hideSign) {
        const mText = extra.marquee_text || 'CHICAGO · 1926 · LEXINGTON CLUB';
        marqueeMat.map = makeBillboardSignTexture(THREE, mText, '#2A0A12', '#F59E0B', '#FEF08A');
        marqueeMat.needsUpdate = true;
      }

      jazzGlow.intensity = 40 + Math.sin(globalT * 5.2) * 4.5;
      const arr = rainGeo.attributes.position.array;
      for (let i = 0; i < rainCount; i++) {
        arr[i * 3] = rBase[i * 3] + Math.sin(globalT * 0.6 + i) * 0.12;
        arr[i * 3 + 1] = ((rBase[i * 3 + 1] - globalT * 2.4) % 11 + 11) % 11;
        arr[i * 3 + 2] = rBase[i * 3 + 2];
      }
      rainGeo.attributes.position.needsUpdate = true;
    },
  };
}

export function createWorldController(THREE, canvas, width, height) {
  const renderer = new THREE.WebGLRenderer({
    canvas,
    antialias: true,
    alpha: false,
    preserveDrawingBuffer: true,
  });
  renderer.setSize(width, height, false);
  renderer.setPixelRatio(1);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.14;

  const camera = new THREE.PerspectiveCamera(42, width / height, 0.1, 120);

  const worlds = {
    street_paris_1925: buildStreetParis1925(THREE),
    table_map_paris_1925: buildTableMapParis1925(THREE),
    interior_crillon_1925: buildInteriorCrillon1925(THREE),
    eiffel_plaza_1925: buildEiffelPlaza1925(THREE),
    train_europe_1925: buildTrainEurope1925(THREE),
    police_office_paris_1925: buildPoliceOfficeParis1925(THREE),
    chicago_1920s_night: buildChicago1920sNight(THREE),
  };

  return {
    renderScene(sceneSpec, localT, progress, globalT, opts = {}) {
      const world = worlds[sceneSpec.world_kit] || worlds.street_paris_1925;
      const cam = opts.cameraOverride || sceneSpec.camera || {};
      const beatProgress = typeof opts.beatProgress === 'number' ? opts.beatProgress : progress;
      const e = easeInOutCubic(beatProgress);

      const sp = cam.start_pos || [0, 2.4, 9.5];
      const ep = cam.end_pos || sp;
      const sl = cam.start_look || [0, 2.0, 0];
      const el = cam.end_look || sl;

      camera.fov = cam.fov || 42;
      camera.updateProjectionMatrix();
      camera.position.set(
        sp[0] + (ep[0] - sp[0]) * e,
        sp[1] + (ep[1] - sp[1]) * e,
        sp[2] + (ep[2] - sp[2]) * e
      );
      camera.lookAt(
        sl[0] + (el[0] - sl[0]) * e,
        sl[1] + (el[1] - sl[1]) * e,
        sl[2] + (el[2] - sl[2]) * e
      );

      world.update(sceneSpec, localT, progress, globalT, opts);
      renderer.render(world.scene, camera);
    },
  };
}
