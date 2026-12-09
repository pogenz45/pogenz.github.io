// Three.js 3D Stylized World Kits (Ricks Clips Aesthetic)
// Follows all 6 golden rules:
// 1. In-world 3D signage/maps  2. Colored shadows (never flat black)
// 3. Smooth damped camera glide 4. Cel-shaded dark ink outlines
// 5. Layered depth for foreground 2D character  6. Deterministic frame time (tSec)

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
  // Colored shadow base: cool blue-violet at night, sky-slate by day
  ctx.fillStyle = isDay ? '#6B7EA3' : '#29325C';
  ctx.fillRect(0, 0, 512, 512);

  for (let r = 0; r < 18; r++) {
    const off = (r % 2) * 18;
    for (let col = -1; col < 16; col++) {
      const x = col * 34 + off;
      const y = r * 29;
      const v = ((r * 23 + col * 41) % 5);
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

  // Aged parchment gradient
  const grd = ctx.createRadialGradient(512, 350, 80, 512, 350, 560);
  grd.addColorStop(0, '#F5E9CB');
  grd.addColorStop(1, '#D9C196');
  ctx.fillStyle = grd;
  ctx.fillRect(0, 0, 1024, 700);

  // Subtle city block street grid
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

  // River Seine winding across Paris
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

  // Vintage double border frame
  ctx.strokeStyle = '#533B22';
  ctx.lineWidth = 8;
  ctx.strokeRect(20, 20, 984, 660);
  ctx.lineWidth = 2;
  ctx.strokeRect(32, 32, 960, 636);

  // Vintage map header "PARIS · 1925"
  ctx.fillStyle = '#3B2613';
  ctx.font = 'bold 54px Georgia, serif';
  ctx.fillText('PARIS · 1925', 62, 104);
  ctx.font = 'italic 24px Georgia, serif';
  ctx.fillStyle = '#6B4D2E';
  ctx.fillText('Sông Seine · Champ de Mars · Place de la Concorde', 64, 138);

  // District labels
  ctx.fillStyle = 'rgba(59, 38, 19, 0.72)';
  ctx.font = 'bold 22px Georgia, serif';
  ctx.fillText('CHAMP DE MARS', 180, 560);
  ctx.fillText('HÔTEL DE CRILLON', 460, 235);
  ctx.fillText('SÔNG SEINE', 690, 395);

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function makeBillboardSignTexture(THREE, text, bgColor = '#111827', borderColor = '#EAB308', textColor = '#FFFFFF') {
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
  while (fontPx > 22) {
    ctx.font = `bold ${fontPx}px "Segoe UI", Arial, sans-serif`;
    if (ctx.measureText(text).width <= c.width - 80) break;
    fontPx -= 2;
  }
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, c.width / 2, c.height / 2 + 2);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function makePaintingTexture(THREE) {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 340;
  const ctx = c.getContext('2d');
  // Blueprint dark blue background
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
  // Stylized Eiffel blueprint outline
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

  // Stamp text inside painting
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

function buildStylizedEiffelTower(THREE, scale = 1.0, glowColor = 0xf5c25b) {
  const group = new THREE.Group();
  const matIron = new THREE.MeshStandardMaterial({
    color: 0x3b3446,
    roughness: 0.7,
    metalness: 0.35,
  });
  const matGold = new THREE.MeshStandardMaterial({
    color: glowColor,
    emissive: glowColor,
    emissiveIntensity: 0.45,
    roughness: 0.4,
  });

  // 4 slanted corner legs converging toward tier 1
  const legOffsets = [
    [-1.4, -1.4],
    [1.4, -1.4],
    [-1.4, 1.4],
    [1.4, 1.4],
  ];
  for (const [lx, lz] of legOffsets) {
    const leg = new THREE.Mesh(new THREE.BoxGeometry(0.42, 3.6, 0.42), matIron);
    leg.position.set(lx * 0.72, 1.65, lz * 0.72);
    leg.rotation.z = lx > 0 ? 0.24 : -0.24;
    leg.rotation.x = lz > 0 ? -0.24 : 0.24;
    addInkEdges(THREE, leg);
    group.add(leg);
  }
  // Tier 1 platform
  const deck1 = new THREE.Mesh(new THREE.BoxGeometry(2.5, 0.34, 2.5), matIron);
  deck1.position.y = 3.2;
  addInkEdges(THREE, deck1);
  group.add(deck1);

  // Mid tapered body
  const mid = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 1.12, 3.6, 4), matIron);
  mid.rotation.y = Math.PI / 4;
  mid.position.y = 5.1;
  addInkEdges(THREE, mid);
  group.add(mid);

  // Tier 2 platform
  const deck2 = new THREE.Mesh(new THREE.BoxGeometry(1.45, 0.26, 1.45), matIron);
  deck2.position.y = 6.9;
  addInkEdges(THREE, deck2);
  group.add(deck2);

  // Upper spire
  const spire = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.56, 5.2, 4), matIron);
  spire.rotation.y = Math.PI / 4;
  spire.position.y = 9.5;
  addInkEdges(THREE, spire);
  group.add(spire);

  // Golden top beacon
  const beacon = new THREE.Mesh(new THREE.SphereGeometry(0.24, 12, 12), matGold);
  beacon.position.y = 12.25;
  group.add(beacon);

  group.scale.setScalar(scale);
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

  // Cabin
  const cabin = new THREE.Mesh(new THREE.BoxGeometry(2.3, 1.65, 1.45), bodyMat);
  cabin.position.set(0, 1.55, 0);
  addInkEdges(THREE, cabin, 0x0c0e18);
  g.add(cabin);

  // Roof cap
  const roof = new THREE.Mesh(new THREE.BoxGeometry(2.55, 0.18, 1.62), trimMat);
  roof.position.set(0, 2.45, 0);
  addInkEdges(THREE, roof, 0x0c0e18);
  g.add(roof);

  // Glowing side windows
  for (const zSide of [-0.74, 0.74]) {
    const win = new THREE.Mesh(new THREE.PlaneGeometry(1.15, 0.72), winMat);
    win.position.set(0, 1.72, zSide);
    if (zSide < 0) win.rotation.y = Math.PI;
    g.add(win);
  }

  // Driver seat front
  const seat = new THREE.Mesh(new THREE.BoxGeometry(0.65, 0.65, 1.25), bodyMat);
  seat.position.set(1.38, 1.35, 0);
  addInkEdges(THREE, seat, 0x0c0e18);
  g.add(seat);

  // 4 Spoked wheels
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

  // Front lantern
  const lamp = new THREE.Mesh(new THREE.SphereGeometry(0.13, 10, 10), winMat);
  lamp.position.set(1.55, 2.0, 0.66);
  g.add(lamp);

  g.scale.x = facingDir;
  return g;
}

function buildStreetParis1925(THREE) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x101938);
  scene.fog = new THREE.FogExp2(0x131d40, 0.028);

  // Colored shadow lighting (warm key + cool navy-violet hemisphere fill)
  const hemi = new THREE.HemisphereLight(0x88a4f2, 0x262958, 1.15);
  scene.add(hemi);

  const moonLight = new THREE.DirectionalLight(0xc2d5ff, 0.95);
  moonLight.position.set(-8, 14, 10);
  scene.add(moonLight);

  const warmFill = new THREE.PointLight(0xffb84d, 32, 24, 1.4);
  warmFill.position.set(0, 4.2, 3.2);
  scene.add(warmFill);

  // Cobblestone road (night & day textures for crisp night->day contrast)
  const roadTexNight = makeCobblestoneTexture(THREE, false);
  const roadTexDay = makeCobblestoneTexture(THREE, true);
  const roadMat = new THREE.MeshStandardMaterial({ map: roadTexNight, roughness: 0.85 });
  const road = new THREE.Mesh(new THREE.PlaneGeometry(46, 26), roadMat);
  road.rotation.x = -Math.PI / 2;
  road.position.set(0, 0, 2);
  scene.add(road);

  // Sidewalk curb
  const sidewalkMat = new THREE.MeshStandardMaterial({ color: 0x566494, roughness: 0.85 });
  const sidewalk = new THREE.Mesh(new THREE.BoxGeometry(46, 0.24, 4.5), sidewalkMat);
  sidewalk.position.set(0, 0.12, -3.2);
  addInkEdges(THREE, sidewalk);
  scene.add(sidewalk);

  // Row of 6 Parisian townhouses split by a central grand avenue gap revealing the 3D Eiffel Tower!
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

  // Left block (3 houses) + open Parisian avenue (-1.6 .. +3.2) + Right block (3 houses)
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

    // Mansard roof
    const roof = new THREE.Mesh(new THREE.BoxGeometry(bw + 0.16, 0.82, 3.8), roofMat);
    roof.position.set(cx, bh + 0.41, -6.5);
    addInkEdges(THREE, roof);
    scene.add(roof);

    // Windows grid (2 floors x 3 cols)
    const floors = 2;
    for (let fl = 0; fl < floors; fl++) {
      for (let wc = 0; wc < 3; wc++) {
        const isWarm = (i * 5 + fl * 3 + wc) % 3 !== 1;
        const win = new THREE.Mesh(
          new THREE.PlaneGeometry(0.74, 1.08),
          isWarm ? winWarmMat : winBlueMat
        );
        win.position.set(cx - bw * 0.29 + wc * (bw * 0.29), 2.35 + fl * 1.85, -4.68);
        scene.add(win);
      }
    }

    // Ground floor door
    const door = new THREE.Mesh(new THREE.PlaneGeometry(0.86, 1.68), doorMat);
    door.position.set(cx, 0.88, -4.68);
    scene.add(door);
  }

  // Iconic Stylized 3D Eiffel Tower rising majestically through the avenue gap!
  const eiffel = buildStylizedEiffelTower(THREE, 1.18, 0xffd166);
  eiffel.position.set(0.85, 0, -13.2);
  scene.add(eiffel);
  const eiffelGlow = new THREE.PointLight(0xffd166, 36, 20, 1.4);
  eiffelGlow.position.set(0.85, 7.5, -10.5);
  scene.add(eiffelGlow);

  // 2 Vintage Carriages (just like Ricks Clips 7:04 frame!)
  const carLeft = buildVintageCarriage(THREE, 1);
  carLeft.position.set(-4.7, 0.05, -0.6);
  carLeft.rotation.y = 0.08;
  scene.add(carLeft);

  const carRight = buildVintageCarriage(THREE, -1);
  carRight.position.set(5.6, 0.05, 0.5);
  carRight.rotation.y = -0.14;
  scene.add(carRight);

  // 4 Victorian Parisian Street Lamps
  const lampPostMat = new THREE.MeshStandardMaterial({ color: 0x1d2236, roughness: 0.5 });
  const lampXs = [-8.5, -2.0, 2.9, 8.8];
  for (const lx of lampXs) {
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

  // In-world Parisian street sign ("RUE DE PARIS · 1925")
  const signTex = makeBillboardSignTexture(THREE, 'PARIS · THÁNG 5 / 1925', '#152447', '#FACC15', '#FFFFFF');
  const signMesh = new THREE.Mesh(
    new THREE.PlaneGeometry(2.8, 0.7),
    new THREE.MeshBasicMaterial({ map: signTex, transparent: true })
  );
  signMesh.position.set(-5.8, 4.4, -4.64);
  scene.add(signMesh);

  // Deterministic falling snow / mist motes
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
    update(sceneSpec, localT, progress, globalT) {
      const isDay = sceneSpec.time_of_day === 'day';
      scene.background.setHex(isDay ? 0x7ab4ec : 0x101938);
      scene.fog.color.setHex(isDay ? 0x8bc0f0 : 0x131d40);
      scene.fog.density = isDay ? 0.015 : 0.026;
      hemi.intensity = isDay ? 2.25 : 1.15;
      moonLight.intensity = isDay ? 1.55 : 0.95;
      roadMat.map = isDay ? roadTexDay : roadTexNight;
      roadMat.needsUpdate = true;
      sidewalkMat.color.setHex(isDay ? 0x94a8cc : 0x566494);
      snowPoints.visible = sceneSpec.weather === 'snow';

      // Smooth deterministic snow drift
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

      // Subtle carriage gentle sway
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

  // Wooden tabletop
  const woodTex = makeWoodTexture(THREE);
  const table = new THREE.Mesh(
    new THREE.BoxGeometry(22, 0.6, 15),
    new THREE.MeshStandardMaterial({ map: woodTex, roughness: 0.78 })
  );
  table.position.set(0, -0.3, 0);
  scene.add(table);

  // Parchment map board
  const mapTex = makeParisMapTexture(THREE);
  const mapBoard = new THREE.Mesh(
    new THREE.BoxGeometry(12.2, 0.08, 8.2),
    new THREE.MeshStandardMaterial({ map: mapTex, roughness: 0.88 })
  );
  mapBoard.position.set(0, 0.05, 0);
  addInkEdges(THREE, mapBoard, 0x452d17);
  scene.add(mapBoard);

  // Miniature 3D Eiffel Tower on Champ de Mars
  const miniEiffel = buildStylizedEiffelTower(THREE, 0.23, 0xfacc15);
  miniEiffel.position.set(-2.9, 0.1, 1.45);
  scene.add(miniEiffel);

  // 3D Hotel de Crillon palace block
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

  // 5 Colored 3D Scrap-Tycoon Markers (cleanly spaced from Eiffel & Hotel)
  const tycoonCoords = [
    [-4.5, -2.2, 0x38bdf8],
    [-1.1, -2.9, 0x34d399],
    [3.9, -2.1, 0xf472b6],
    [4.5, 1.6, 0xfb923c],
    [1.7, 2.5, 0xa78bfa],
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

    // Connecting route arc to Hotel de Crillon
    const pts = [];
    for (let s = 0; s <= 16; s++) {
      const u = s / 16;
      const ax = px + (0.45 - px) * u;
      const az = pz + (-0.95 - pz) * u;
      const ay = 0.16 + Math.sin(Math.PI * u) * 0.75;
      pts.push(new THREE.Vector3(ax, ay, az));
    }
    const lineGeo = new THREE.BufferGeometry().setFromPoints(pts);
    const route = new THREE.Line(
      lineGeo,
      new THREE.LineBasicMaterial({ color: 0xfacc15, transparent: true, opacity: 0.85 })
    );
    scene.add(route);
  }

  // In-world floating 3D labels
  const lbl1 = new THREE.Sprite(
    new THREE.SpriteMaterial({
      map: makeBillboardSignTexture(THREE, 'THÁP EIFFEL · 7.300 TẤN', '#111827', '#FACC15', '#FDE047'),
    })
  );
  lbl1.scale.set(2.9, 0.72, 1);
  lbl1.position.set(-2.9, 3.35, 1.45);
  scene.add(lbl1);

  const lbl2 = new THREE.Sprite(
    new THREE.SpriteMaterial({
      map: makeBillboardSignTexture(THREE, 'HÔTEL DE CRILLON · HỌP MẬT', '#1E293B', '#38BDF8', '#FFFFFF'),
    })
  );
  lbl2.scale.set(3.2, 0.76, 1);
  lbl2.position.set(0.45, 1.95, -0.95);
  scene.add(lbl2);

  return {
    scene,
    update(sceneSpec, localT, progress, globalT) {
      const eScale = 0.23 * springOut(Math.min(1, localT * 1.4));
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

  const hemi = new THREE.HemisphereLight(0xffd89b, 0x241933, 1.05);
  scene.add(hemi);
  const chandelier = new THREE.PointLight(0xffc971, 40, 22, 1.35);
  chandelier.position.set(0, 5.4, 1.2);
  scene.add(chandelier);

  // Dark hardwood floor
  const floor = new THREE.Mesh(
    new THREE.PlaneGeometry(24, 18),
    new THREE.MeshStandardMaterial({ map: makeWoodTexture(THREE), roughness: 0.72 })
  );
  floor.rotation.x = -Math.PI / 2;
  scene.add(floor);

  // Back wall (deep regal navy + gold trim)
  const backWall = new THREE.Mesh(
    new THREE.BoxGeometry(22, 9.5, 0.4),
    new THREE.MeshStandardMaterial({ color: 0x222742, roughness: 0.8 })
  );
  backWall.position.set(0, 4.75, -5.0);
  scene.add(backWall);

  // Gold horizontal wainscot trim
  const goldMat = new THREE.MeshStandardMaterial({ color: 0xd9a441, roughness: 0.35, metalness: 0.55 });
  const trim = new THREE.Mesh(new THREE.BoxGeometry(22, 0.16, 0.52), goldMat);
  trim.position.set(0, 2.2, -4.92);
  scene.add(trim);

  // Framed Eiffel blueprint painting on center back wall (framed cleanly below top HUD)
  const frameOuter = new THREE.Mesh(new THREE.BoxGeometry(4.0, 2.65, 0.2), goldMat);
  frameOuter.position.set(0, 3.75, -4.78);
  addInkEdges(THREE, frameOuter);
  scene.add(frameOuter);

  const painting = new THREE.Mesh(
    new THREE.PlaneGeometry(3.65, 2.3),
    new THREE.MeshBasicMaterial({ map: makePaintingTexture(THREE) })
  );
  painting.position.set(0, 3.75, -4.66);
  scene.add(painting);

  // Velvet curtains framing left & right
  const curtainMat = new THREE.MeshStandardMaterial({ color: 0x6b1828, roughness: 0.85 });
  for (const cx of [-6.4, 6.4]) {
    const curt = new THREE.Mesh(new THREE.BoxGeometry(2.6, 9.2, 0.9), curtainMat);
    curt.position.set(cx, 4.6, -4.2);
    addInkEdges(THREE, curt);
    scene.add(curt);
  }

  // Grand mahogany desk
  const desk = new THREE.Mesh(
    new THREE.BoxGeometry(7.2, 1.5, 2.4),
    new THREE.MeshStandardMaterial({ color: 0x452617, roughness: 0.65 })
  );
  desk.position.set(0, 0.75, -1.6);
  addInkEdges(THREE, desk);
  scene.add(desk);

  // Warm banker lamp on desk
  const lampShade = new THREE.Mesh(
    new THREE.ConeGeometry(0.45, 0.35, 12),
    new THREE.MeshStandardMaterial({ color: 0x15803d, emissive: 0x166534, emissiveIntensity: 0.65 })
  );
  lampShade.position.set(-2.4, 2.25, -1.4);
  scene.add(lampShade);
  const lampStand = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.16, 0.65, 10), goldMat);
  lampStand.position.set(-2.4, 1.82, -1.4);
  scene.add(lampStand);

  // Leather briefcase on desk with brass locks
  const briefcase = new THREE.Mesh(
    new THREE.BoxGeometry(1.5, 0.95, 0.45),
    new THREE.MeshStandardMaterial({ color: 0x5c3317, roughness: 0.6 })
  );
  briefcase.position.set(1.9, 1.98, -1.35);
  briefcase.rotation.y = -0.25;
  addInkEdges(THREE, briefcase);
  scene.add(briefcase);

  const moneyTag = new THREE.Sprite(
    new THREE.SpriteMaterial({
      map: makeBillboardSignTexture(THREE, '70.000 FRANC · TIỀN MẶT', '#451A03', '#FACC15', '#FEF08A'),
    })
  );
  moneyTag.scale.set(2.8, 0.7, 1);
  moneyTag.position.set(1.9, 2.95, -1.3);
  scene.add(moneyTag);

  // Floating warm golden dust motes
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
    update(sceneSpec, localT, progress, globalT) {
      chandelier.intensity = 38 + Math.sin(globalT * 2.2) * 3.5;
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
  const sun = new THREE.DirectionalLight(0xfff1cc, 1.4);
  sun.position.set(10, 16, 12);
  scene.add(sun);

  // Grand Champ de Mars stone plaza & manicured lawns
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

  // Stylized low-poly park trees lining Champ de Mars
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

  // GIANT Hero 3D Eiffel Tower close-up right behind the plaza!
  const heroEiffel = buildStylizedEiffelTower(THREE, 1.75, 0xf59e0b);
  heroEiffel.position.set(0.0, 0, -9.2);
  scene.add(heroEiffel);

  // Vintage black limousine parked near plaza edge (Lustig rented a limo for the 5 tycoons!)
  const limo = buildVintageCarriage(THREE, 1);
  limo.position.set(-5.8, 0.05, -2.5);
  limo.rotation.y = 0.28;
  scene.add(limo);

  // In-world 3D monument info plaque
  const sign = new THREE.Sprite(
    new THREE.SpriteMaterial({
      map: makeBillboardSignTexture(THREE, '7.300 TẤN SẮT · THÁP EIFFEL', '#111827', '#FACC15', '#FEF08A'),
    })
  );
  sign.scale.set(5.4, 1.0, 1);
  sign.position.set(3.9, 5.1, -5.2);
  scene.add(sign);

  return {
    scene,
    update(sceneSpec, localT, progress, globalT) {
      const isDusk = sceneSpec.time_of_day === 'dusk' || sceneSpec.time_of_day === 'night';
      scene.background.setHex(isDusk ? 0x1f254d : 0x6da6e2);
      scene.fog.color.setHex(isDusk ? 0x2c2e59 : 0x88b9eb);
      hemi.intensity = isDusk ? 1.25 : 1.9;
      sign.position.y = 5.2 + Math.sin(globalT * 1.8) * 0.12;
    },
  };
}

function buildTrainEurope1925(THREE) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x0b1129);
  scene.fog = new THREE.FogExp2(0x101836, 0.022);

  const hemi = new THREE.HemisphereLight(0x88a8f0, 0x1c2042, 1.1);
  scene.add(hemi);
  const moon = new THREE.DirectionalLight(0xc7dcff, 1.0);
  moon.position.set(8, 14, 10);
  scene.add(moon);

  // Glowing full moon in night sky
  const moonDisc = new THREE.Mesh(
    new THREE.SphereGeometry(1.6, 18, 18),
    new THREE.MeshBasicMaterial({ color: 0xfef3c7 })
  );
  moonDisc.position.set(7.5, 7.2, -22);
  scene.add(moonDisc);

  // Rolling Alpine night ground + steel rails
  const ground = new THREE.Mesh(
    new THREE.PlaneGeometry(80, 34),
    new THREE.MeshStandardMaterial({ color: 0x1e294a, roughness: 0.9 })
  );
  ground.rotation.x = -Math.PI / 2;
  scene.add(ground);

  const railMat = new THREE.MeshStandardMaterial({ color: 0x94a3b8, metalness: 0.6, roughness: 0.4 });
  for (const rz of [-1.2, 0.2]) {
    const rail = new THREE.Mesh(new THREE.BoxGeometry(60, 0.12, 0.14), railMat);
    rail.position.set(0, 0.06, rz);
    scene.add(rail);
  }

  // Scrolling dark pine trees + rolling hills for authentic moving train feel!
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

  // Vintage 1925 Orient Express Locomotive + Passenger Coach
  const trainGroup = new THREE.Group();
  const coachBodyMat = new THREE.MeshStandardMaterial({ color: 0x1e3a5f, roughness: 0.55 });
  const goldTrimMat = new THREE.MeshStandardMaterial({ color: 0xeab308, metalness: 0.5, roughness: 0.35 });
  const roofDarkMat = new THREE.MeshStandardMaterial({ color: 0x1e2436, roughness: 0.75 });
  const warmWinMat = new THREE.MeshStandardMaterial({
    color: 0xffe68a,
    emissive: 0xf59e0b,
    emissiveIntensity: 0.95,
  });

  // Passenger Coach
  const coach = new THREE.Mesh(new THREE.BoxGeometry(7.2, 2.55, 2.1), coachBodyMat);
  coach.position.set(-2.6, 2.0, -0.5);
  addInkEdges(THREE, coach, 0x0b0f1c);
  trainGroup.add(coach);
  const coachRoof = new THREE.Mesh(new THREE.BoxGeometry(7.45, 0.38, 2.24), roofDarkMat);
  coachRoof.position.set(-2.6, 3.42, -0.5);
  addInkEdges(THREE, coachRoof);
  trainGroup.add(coachRoof);
  const goldStripe = new THREE.Mesh(new THREE.BoxGeometry(7.24, 0.16, 2.14), goldTrimMat);
  goldStripe.position.set(-2.6, 1.35, -0.5);
  trainGroup.add(goldStripe);

  for (let w = 0; w < 5; w++) {
    const win = new THREE.Mesh(new THREE.PlaneGeometry(0.92, 0.95), warmWinMat);
    win.position.set(-5.2 + w * 1.3, 2.32, 0.57);
    trainGroup.add(win);
  }

  // Steam Engine Front
  const engine = new THREE.Mesh(new THREE.CylinderGeometry(0.92, 0.92, 4.2, 14), roofDarkMat);
  engine.rotation.z = Math.PI / 2;
  engine.position.set(3.4, 2.0, -0.5);
  addInkEdges(THREE, engine);
  trainGroup.add(engine);
  const chimney = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.22, 1.4, 10), roofDarkMat);
  chimney.position.set(4.8, 3.2, -0.5);
  trainGroup.add(chimney);
  const headlight = new THREE.Mesh(new THREE.SphereGeometry(0.26, 10, 10), warmWinMat);
  headlight.position.set(5.55, 2.1, -0.5);
  trainGroup.add(headlight);
  const headBeam = new THREE.PointLight(0xffd670, 32, 14, 1.4);
  headBeam.position.set(6.5, 2.1, -0.5);
  trainGroup.add(headBeam);

  // Train wheels
  for (const wx of [-5.2, -3.5, -1.6, 0.0, 2.2, 3.8, 5.0]) {
    const wh = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 2.25, 14), goldTrimMat);
    wh.rotation.x = Math.PI / 2;
    wh.position.set(wx, 0.55, -0.5);
    trainGroup.add(wh);
  }
  scene.add(trainGroup);

  // Drifting steam puffs from chimney
  const puffs = [];
  const puffMat = new THREE.MeshStandardMaterial({ color: 0xe2e8f0, transparent: true, opacity: 0.65, roughness: 1.0 });
  for (let p = 0; p < 8; p++) {
    const sp = new THREE.Mesh(new THREE.SphereGeometry(0.35 + p * 0.08, 10, 10), puffMat);
    scene.add(sp);
    puffs.push(sp);
  }

  // In-world route billboard
  const routeSign = new THREE.Sprite(
    new THREE.SpriteMaterial({
      map: makeBillboardSignTexture(THREE, 'ORIENT EXPRESS · PARIS ➔ VIÊN', '#111827', '#FACC15', '#FFFFFF'),
    })
  );
  routeSign.scale.set(5.8, 1.05, 1);
  routeSign.position.set(-0.2, 5.35, -3.0);
  scene.add(routeSign);

  return {
    scene,
    update(sceneSpec, localT, progress, globalT) {
      // Seamless scrolling trees to simulate moving Orient Express
      const scroll = (globalT * 5.2) % 6.0;
      treeGroup.position.x = -scroll;
      // Subtle rhythmic rail bounce
      trainGroup.position.y = Math.abs(Math.sin(globalT * 11.0)) * 0.06;
      // Steam puffs trailing behind chimney
      for (let p = 0; p < puffs.length; p++) {
        const u = ((globalT * 1.1 + p / puffs.length) % 1);
        puffs[p].position.set(4.8 - u * 8.5, 3.8 + u * 2.2, -0.5 + Math.sin(u * 6 + p) * 0.2);
        puffs[p].scale.setScalar(0.5 + u * 1.4);
      }
    },
  };
}

function makeWantedBoardTexture(THREE) {
  const c = document.createElement('canvas');
  c.width = 640;
  c.height = 420;
  const ctx = c.getContext('2d');
  // Corkboard brown
  ctx.fillStyle = '#7C5332';
  ctx.fillRect(0, 0, 640, 420);
  ctx.strokeStyle = '#3B2314';
  ctx.lineWidth = 14;
  ctx.strokeRect(7, 7, 626, 406);

  // Red strings connecting evidence cards
  ctx.strokeStyle = '#DC2626';
  ctx.lineWidth = 4;
  ctx.beginPath();
  ctx.moveTo(150, 145); ctx.lineTo(320, 210); ctx.lineTo(500, 140);
  ctx.moveTo(320, 210); ctx.lineTo(485, 305);
  ctx.stroke();

  // Left card: Eiffel Sketch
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

  // Center card: WANTED VICTOR LUSTIG
  ctx.fillStyle = '#FEF3C7';
  ctx.fillRect(245, 55, 195, 250);
  ctx.fillStyle = '#DC2626';
  ctx.fillRect(255, 65, 175, 40);
  ctx.fillStyle = '#FFFFFF';
  ctx.font = '900 26px Arial';
  ctx.textAlign = 'center';
  ctx.fillText('TRUY NÃ', 342, 93);
  // Mini top-hat head sketch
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

  // Right card: Case file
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

  // Office floor & slate-blue walls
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

  // Giant Wanted Corkboard on center wall
  const board = new THREE.Mesh(
    new THREE.PlaneGeometry(5.6, 3.65),
    new THREE.MeshBasicMaterial({ map: makeWantedBoardTexture(THREE) })
  );
  board.position.set(0, 4.0, -4.72);
  scene.add(board);

  // Steel filing cabinets on left & right
  const cabMat = new THREE.MeshStandardMaterial({ color: 0x475569, roughness: 0.55, metalness: 0.3 });
  for (const cx of [-5.8, 5.8]) {
    const cab = new THREE.Mesh(new THREE.BoxGeometry(2.1, 4.4, 1.6), cabMat);
    cab.position.set(cx, 2.2, -4.0);
    addInkEdges(THREE, cab);
    scene.add(cab);
  }

  // Inspector desk
  const desk = new THREE.Mesh(
    new THREE.BoxGeometry(6.4, 1.45, 2.1),
    new THREE.MeshStandardMaterial({ color: 0x3f2a1d, roughness: 0.7 })
  );
  desk.position.set(0, 0.72, -1.6);
  addInkEdges(THREE, desk);
  scene.add(desk);

  // Header sign
  const sign = new THREE.Sprite(
    new THREE.SpriteMaterial({
      map: makeBillboardSignTexture(THREE, 'SỞ CẢNH SÁT PARIS', '#1E293B', '#EF4444', '#FCA5A5'),
    })
  );
  sign.scale.set(4.6, 0.85, 1);
  sign.position.set(0, 6.08, -4.5);
  scene.add(sign);

  return {
    scene,
    update(sceneSpec, localT, progress, globalT) {
      lamp.intensity = 33 + Math.sin(globalT * 3.1) * 2.8;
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
  renderer.toneMappingExposure = 1.12;

  const camera = new THREE.PerspectiveCamera(42, width / height, 0.1, 120);

  const worlds = {
    street_paris_1925: buildStreetParis1925(THREE),
    table_map_paris_1925: buildTableMapParis1925(THREE),
    interior_crillon_1925: buildInteriorCrillon1925(THREE),
    eiffel_plaza_1925: buildEiffelPlaza1925(THREE),
    train_europe_1925: buildTrainEurope1925(THREE),
    police_office_paris_1925: buildPoliceOfficeParis1925(THREE),
  };

  return {
    renderScene(sceneSpec, localT, progress, globalT) {
      const world = worlds[sceneSpec.world_kit] || worlds.street_paris_1925;
      const cam = sceneSpec.camera || {};
      const e = easeInOutCubic(progress);

      const sp = cam.start_pos || [0, 2.4, 9.5];
      const ep = cam.end_pos || [1.4, 2.5, 8.8];
      const sl = cam.start_look || [0, 2.0, 0];
      const el = cam.end_look || [0.5, 2.0, 0];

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

      world.update(sceneSpec, localT, progress, globalT);
      renderer.render(world.scene, camera);
    },
  };
}
