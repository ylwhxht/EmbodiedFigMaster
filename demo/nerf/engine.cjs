// A hand-modelled miniature locomotive. CPU triangle rasterizer and analytic studio lighting.
// No external geometry, code packages or texture inputs. Right-handed Y-up frame.
'use strict';
const fs = require('node:fs');
const zlib = require('node:zlib');
const pi = Math.PI, tau = 2 * pi;
const {cos, sin, exp, sqrt, abs, max, min} = Math;
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]],
  mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k],
  sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]],
  dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2],
  unit = a => mul(a, 1 / Math.hypot(...a)),
  cross = ([x, y, z], [a, b, c]) => [y * c - z * b, z * a - x * c, x * b - y * a];
const X = [1, 0, 0],
  Y = [0, 1, 0],
  Z = [0, 0, 1],
  NX = [-1, 0, 0],
  clamp = (x, a = 0, b = 1) => min(max(x, a), b);
const materials = [];

function metal(name, hex, k = .4, l = .2, r = .1, wood = 0) {
  const rgb = hex.match(/../g).map(h => (parseInt(h, 16) / 255) ** 2.2);
  materials.push({
    name,
    rgb,
    k,
    l,
    r,
    wood
  });
  return materials.length - 1;
}
const black = metal("blue black", "223249", .23, .14, .09),
  charcoal = metal("graphite", "2a303a", .22, .12, .07),
  rubber = metal("iron tires", "273038", .12, .09, .04),
  red = metal("scarlet enamel", "d92e22", .59, .14, .08),
  dark = metal("oxblood enamel", "a9161b", .47, .12, .1),
  cream = metal("glass glow", "ffde8b", .37, .12, .1),
  teal = metal("midnight teal", "0b646a", .4, .11, .06),
  tealD = metal("green moulding", "154453", .31, .17, .09),
  gold = metal("polished brass", "f6aa43", 1, .7, .85),
  copper = metal("aged brass", "c5792b", .82, .5, .86),
  chrome = metal("chrome", "becbd6", .88, .6, .9),
  pewter = metal("pewter", "6d7c89", .75, .45, .9),
  wood = metal("oak", "b16838", .04, .13, .03, 1),
  wood2 = metal("sleeper", "865034", .04, .13, .03, 1),
  glass = metal("cabin glass", "397b95", .92, .36, .22),
  deep = metal("deep", "09121c", .08, .04, .04);
const tris = [];

function tri(a, b, c, m) {
  tris.push([a, b, c, m]);
}

function quad(a, b, c, d, m) {
  tri(a, b, c, m);
  tri(a, c, d, m)
}

function frame(ax) {
  const u = unit(cross(ax, abs(ax[1]) > .85 ? Z : Y));
  return [u, cross(ax, u)];
}

function turn(C, axis, profile, mat, n = 72) {
  const ax = unit(axis),
    [ex, ey] = frame(ax);
  const circ = Array.from({
    length: n
  }, (_, i) => add(mul(ex, cos(i * tau / n)), mul(ey, sin(i * tau / n))));
  const layer = (index, nH, nR) => {
    const [h, r] = profile[index], o = add(C, mul(ax, h));
    return circ.map(e => [...add(o, mul(e, r)), ...add(mul(ax, nH), mul(e, nR))])
  };
  for (let i = 1; i < profile.length; i++) {
    const [a, b] = profile[i - 1], [c, d] = profile[i];
    let h = a - c,
      r = b - d,
      l = Math.hypot(h, r);
    if (!l) continue;
    const norm = (id) => {
      let row = profile[id];
      if (row.length > 2) return row.slice(2);
      if (id > 0 && id < profile.length - 1) {
        let p = profile[id - 1],
          q = profile[id + 1],
          x = p[1] - q[1],
          y = q[0] - p[0],
          s = Math.hypot(x, y);
        if (s > 0) return [x / s, y / s]
      }
      return [r / l, -h / l];
    };
    let p = layer(i - 1, ...norm(i - 1)),
      q = layer(i, ...norm(i));
    for (let j = 0; j < n; j++) quad(p[j], p[(j + 1) % n], q[(j + 1) % n], q[j], mat)
  }
}

function cyl(C, a, L, R, m, B = .012, n = 56) {
  const h = .5 * L,
    b = min(h * .9, B, R * .4),
    c = .70 * b;
  turn(C, a, [
    [-h, 0, -1, 0],
    [-h, R - b, -1, 0],
    [-h + b - c, R - b + c, -.707, .707],
    [-h + b, R, 0, 1],
    [h - b, R, 0, 1],
    [h - b + c, R - b + c, .707, .707],
    [h, R - b, 1, 0],
    [h, 0, 1, 0]
  ], m, n)
}

function tube(A, B, r, m, N = 20) {
  cyl(mul(add(A, B), .5), unit(sub(B, A)), Math.hypot(...sub(B, A)), r, m, .005, N)
}

function ring(C, axis, R, r, m, n = 68) {
  const pp = Array.from({
    length: 11
  }, (_, i) => {
    let a = i * tau / 10;
    return [sin(a) * r, R + cos(a) * r, sin(a), cos(a)]
  });
  turn(C, axis, pp, m, n)
}

function ball(C, R, m, n = 18, aa = Y, e = 1) {
  const pp = Array.from({
    length: 11
  }, (_, i) => {
    let a = i * pi / 10 - .5 * pi;
    return [sin(a) * R * e, R * cos(a), sin(a), cos(a)]
  });
  turn(C, aa, pp, m, n)
}

function box(C, S, m, bevel = .014, rot = 0) {
  const h = mul(S, .5),
    b = min(bevel, ...h) * .87;
  const tr = ([x, y, z]) => [x * cos(rot) - y * sin(rot), y * cos(rot) + x * sin(rot), z];
  for (let a = 0; a < 3; a++)
    for (let sign of [-1, 1]) {
      const i = (a + 1) % 3,
        j = (a + 2) % 3,
        grid = d => [-h[d] - b, -h[d] + b, h[d] - b, h[d] + b],
        points = grid(i).map(u => grid(j).map(w => {
          let p = [0, 0, 0];
          p[a] = sign * h[a];
          p[i] = u;
          p[j] = w;
          let q = p.map((x, k) => clamp(x, -h[k] + b, h[k] - b)),
            n = unit(sub(p, q));
          return [...add(C, tr(add(q, mul(n, b)))), ...tr(n)]
        }));
      for (let l = 0; l < 3; l++)
        for (let k = 0; k < 3; k++) quad(points[l][k], points[l + 1][k], points[l + 1][k + 1], points[l][k + 1],
          m)
    }
}

function model() {
  // Carved maple display base, dark ties, steel rails
  box([0, .086, 0], [6.62, .172, 2.58], wood, .058);
  box([0, .181, 0], [6.53, .06, 2.49], wood2, .021);
  for (let j = -6; j <= 6; j++) box([.493 * j, .241, 0], [.292, .103, 2.157], wood, .036);
  for (let side of [-1, 1]) {
    const z = .758 * side;
    box([0, .322, z], [6.57, .072, .204], pewter);
    box([0, .39, z], [6.55, .122, .078], charcoal);
    box([0, .462, z], [6.6, .072, .151], chrome);
    for (let j = -6; j <= 6; j++)
      for (let off of [-.125, .125]) cyl([.493 * j, .325, z + off], Y, .062, .04, pewter, .007, 8);
  }
  // Chassis, footplate and buffers
  box([-.02, 1.34, 0], [5.28, .388, 1.30], charcoal, .06);
  box([-.02, 1.56, 0], [5.55, .223, 1.94], dark, .05);
  box([-.02, 1.688, 0], [5.61, .084, 2], gold, .028);
  for (let s of [-1, 1]) {
    box([s * 2.72, 1.395, 0], [.228, .494, 2.054], red, .025);
    for (let z of [-.67, .67]) {
      cyl([s * 2.91, 1.408, z], X, .27, .113, pewter);
      cyl([s * 3.05, 1.408, z], X, .096, .195, black, .025);
      cyl([s * 3.10, 1.408, z], X, .023, .151, charcoal);
    }
    for (let z of [-.935, -.348, .348, .935])
      for (let y of [1.23, 1.552]) ball([s * 2.83, y, z], .036, chrome, 10);
    box([s * 2.94, 1.108, 0], [.42, .128, .261], black);
    ring([s * 3.133, 1.094, 0], Y, .15, .033, pewter, 26);
  }
  // Spoked drivers and connecting rods
  for (let [j, x] of [-1.875, -.645, .585, 1.815].entries()) {
    const r = .574,
      y = .498 + r;
    cyl([x, y, 0], Z, 1.69, .148, black);
    for (let side of [-1, 1]) {
      const k = side,
        ax = [0, 0, side],
        at = (d, dx = 0, dy = 0) => [x + dx, y + dy, d * k];
      cyl(at(.774), ax, .22, r, rubber, .021);
      cyl(at(.855), ax, .095, r - .035, chrome, .012);
      cyl(at(.911), ax, .05, r - .068, dark);
      cyl(at(.943), ax, .027, r - .126, black);
      ring(at(.957), ax, r - .103, .022, red, 48);
      for (let t = 0; t < 12; t++) {
        let a = t * pi / 6 + j * .08;
        box(at(.964, .292 * cos(a), .292 * sin(a)), [.319, .056, .060], red, .013, a)
      }
      cyl(at(.988), ax, .08, .177, red);
      cyl(at(1.029), ax, .06, .112, gold);
      cyl(at(1.067), ax, .042, .068, pewter, .009, 6);
      cyl(at(1.036, -.141, -.21), ax, .135, .097, copper);
      cyl(at(1.117, -.141, -.21), ax, .050, .074, chrome, .015, 6);
    }
  }
  for (let s of [-1, 1]) {
    box([-.177, .86, 1.071 * s], [3.782, .105, .07], chrome, .025);
    for (let i = -6; i <= 6; i++) ball([i * .42, 1.58, .961 * s], .037, copper, 12)
  }
  // Firebox and copper-banded boiler
  box([-.686, 1.88, 0], [3.55, .395, 1.30], tealD, .056);
  let C = [-.639, 2.355, 0],
    R = .714;
  cyl(C, X, 3.43, R, red, .072, 120);
  for (let x of [-2.226, -1.142, -.138, .736]) {
    cyl([x, 2.355, 0], X, .114, .73, dark, .008, 84);
    cyl([x, 2.355, 0], X, .075, .749, gold, .012, 84)
  }
  for (let s of [-1, 1]) {
    tube([-2.287, 2.224, s * .778], [.855, 2.224, s * .778], .032, gold);
    for (let x of [-2.12, -1.084, -.024, .67]) {
      tube([x, 2.224, s * .66], [x, 2.224, s * .789], .052, copper);
      ball([x, 2.224, s * .795], .05, gold, 12)
    }
    box([-.669, 1.856, s * .771], [3.351, .143, .153], black);
  }
  // Luminous front plate, door latches and brass nameplate
  const face = (d, y = 0, z = 0) => [-2.25 - d, 2.355 + y, z];
  cyl(face(.16), NX, .27, .75, black, .043, 84);
  ring(face(.276), NX, .679, .047, gold);
  cyl(face(.296), NX, .10, .60, charcoal, .063, 88);
  ball(face(.326), .527, black, 64, NX, .205);
  ring(face(.396), NX, .365, .019, pewter, 60);
  for (let i = 0; i < 12; i++) {
    const a = i * pi / 6;
    cyl(face(.354, .553 * cos(a), .553 * sin(a)), NX, .046, .038, copper, .008, 6)
  }
  for (let a of [0, 2 * pi / 3, 4 * pi / 3]) tube(face(.452), face(.448, .259 * cos(a), .259 * sin(a)), .034,
    chrome);
  cyl(face(.47), NX, .094, .121, gold);
  cyl(face(.532), NX, .055, .064, copper, .01, 6);
  // Flared chimney
  const chimney = [-1.857, 2.975, 0];
  cyl(add(chimney, [0, .055, 0]), Y, .17, .392, black, .035);
  turn(chimney, Y, [
    [.095, .36],
    [.151, .341],
    [.229, .248],
    [.35, .236],
    [.664, .256],
    [.771, .366],
    [.825, .419],
    [.9, .417],
    [.92, .342],
    [.857, .342],
    [.605, .179],
    [.6, 0]
  ], black);
  cyl(add(chimney, [0, .197, 0]), Y, .044, .302, copper, .01);
  ring(add(chimney, [0, .882, 0]), Y, .407, .041, gold, 68);
  cyl(add(chimney, [0, .788, 0]), Y, .011, .279, deep);
  // Brass steam dome & whistle
  const dome = [-.615, 3.043, 0];
  cyl(dome, Y, .139, .365, copper, .032);
  turn(dome, Y, [
    [0, .34],
    [.089, .321],
    [.12, .286],
    [.346, .284],
    [.417, .27],
    [.491, .217],
    [.53, .14],
    [.56, 0]
  ], gold);
  ring(add(dome, [0, .138, 0]), Y, .283, .016, copper, 56);
  cyl([.285, 3.24, 0], Y, .463, .085, copper);
  cyl([.285, 3.533, 0], Y, .265, .127, gold);
  for (let h of [3.452, 3.623]) cyl([.285, h, 0], Y, .031, .145, copper);
  // Front headlight
  box([-2.48, 3.084, 0], [.243, .268, .283], black);
  cyl([-2.53, 3.261, 0], X, .362, .205, black, .041);
  ring([-2.706, 3.261, 0], NX, .18, .033, gold, 40);
  ball([-2.705, 3.261, 0], .158, cream, 32, NX, .40);
  // Cab walls, trimmed windows and bowed roof
  box([1.742, 2.25, 0], [1.659, 1.101, 1.793], teal, .059);
  box([1.742, 3.193, 0], [1.584, .991, 1.699], deep, .051);
  for (let s of [-1, 1]) {
    let z = s * .875;
    for (let x of [.977, 1.755, 2.519]) box([x, 3.172, z], [.131, 1.039, .132], teal, .025);
    box([1.747, 2.726, z], [1.70, .119, .133], gold, .024);
    box([1.747, 3.614, z], [1.70, .192, .133], teal, .022);
    for (let x of [1.374, 2.128]) {
      box([x, 3.159, z], [.661, .820, .074], copper, .046);
      box([x, 3.159, z + s * .035], [.577, .734, .056], glass, .044);
      box([x, 3.155, z + s * .07], [.550, .027, .025], gold, .009)
    }
    box([1.743, 2.205, s * .903], [1.387, .748, .057], copper, .021);
    box([1.743, 2.205, s * .935], [1.313, .674, .048], teal, .014);
    cyl([1.743, 2.205, s * .968], Z, .047, .261, gold);
    cyl([1.743, 2.205, s * .998], Z, .033, .196, dark);
    for (let i = 0; i < 5; i++) {
      let a = pi * .5 + i * tau / 5;
      box([1.743 + .069 * cos(a), 2.205 + .069 * sin(a), s * 1.022], [.177, .048, .024], gold, .01, a)
    }
    for (let side of [-1, 1]) {
      const xx = 1.746 + side * .794;
      box([xx, 3.138, .44 * s], [.106, 1, .857], teal, .026);
      box([xx + .057 * side, 3.138, .44 * s], [.065, .781, .678], gold, .032);
      box([xx + .099 * side, 3.138, .44 * s], [.036, .695, .593], glass, .016);
      box([xx + .115 * side, 3.138, .44 * s], [.03, .047, .597], gold, .016)
    }
  }

  function roofPoint(x, t, h) {
    let a = .47 * t;
    return [x, 1.457 + h * cos(a), h * sin(a), 0, cos(a), sin(a)]
  }
  for (let j = 0; j < 35; j++) {
    let t = -1 + 2 * j / 35,
      u = -1 + 2 * (j + 1) / 35;
    for (let h of [2.455, 2.306]) quad(roofPoint(.687, t, h), roofPoint(.687, u, h), roofPoint(2.847, u, h),
      roofPoint(2.847, t, h), black);
    for (let x of [.687, 2.847]) quad(roofPoint(x, t, 2.306), roofPoint(x, u, 2.306), roofPoint(x, u, 2.455),
      roofPoint(x, t, 2.455), tealD)
  }
  for (let s of [-1, 1]) {
    box([1.767, 3.567, s * 1.079], [2.207, .168, .116], black, .041);
    tube([.663, 3.52, s * 1.108], [2.851, 3.52, s * 1.108], .031, gold)
  }
}
// A fixed position on the red boiler, visible from cameras A and B.
const point = [-1.555, 2.355 + .714 * .343, .714 * sqrt(1 - .343 ** 2)];

function camera(az, el, D, c = [0, 1.711, 0]) {
  const a = az * pi / 180,
    e = el * pi / 180,
    z = [-sin(a) * cos(e), sin(e), cos(a) * cos(e)],
    x = [cos(a), 0, sin(a)],
    y = cross(z, x),
    from = add(c, mul(z, D));
  return {
    z,
    x,
    y,
    c,
    from,
    D,
    project: (p) => {
      const q = sub(p, c),
        h = dot(q, z),
        k = D / (D - h);
      return [dot(q, x) * k, -dot(q, y) * k, h]
    }
  };
}
// Depth and screen-space normals are shared by the lighting passes.
function raster(cam, w, h, f, shadow = false) {
  let zz = new Float32Array(w * h).fill(-1e3),
    buf = shadow ? null : new Float32Array(4 * w * h);

  function vertex(a) {
    let [x, y, z] = cam.project(a.slice(0, 3));
    return [x * f + w * .5, y * f + h * .5, z, a[3], a[4], a[5]]
  }
  for (let i = 0; i < tris.length; i++) {
    const tri = tris[i];
    let p = vertex(tri[0]),
      q = vertex(tri[1]),
      r = vertex(tri[2]);
    let x0 = max(0, Math.ceil(min(p[0], q[0], r[0]))),
      x1 = min(w - 1, Math.floor(max(p[0], q[0], r[0]))),
      y0 = max(0, Math.ceil(min(p[1], q[1], r[1]))),
      y1 = min(h - 1, Math.floor(max(p[1], q[1], r[1])));
    if (x0 > x1 || y0 > y1) continue;
    let ux = q[0] - p[0],
      uy = q[1] - p[1],
      vx = r[0] - p[0],
      vy = r[1] - p[1],
      d = ux * vy - uy * vx;
    if (abs(d) < 1e-8) continue;
    for (let y = y0; y <= y1; y++)
      for (let x = x0; x <= x1; x++) {
        let a = ((x - p[0]) * vy - (y - p[1]) * vx) / d,
          b = ((y - p[1]) * ux - (x - p[0]) * uy) / d,
          c = 1 - a - b;
        if (min(a, b, c) < -1.e-5) continue;
        let z = p[2] * c + q[2] * a + r[2] * b,
          index = y * w + x;
        if (z <= zz[index]) continue;
        zz[index] = z;
        if (shadow) continue;
        let off = index * 4;
        buf[off] = tri[3];
        for (let k = 1; k < 4; k++) buf[off + k] = p[k + 2] * c + q[k + 2] * a + r[k + 2] * b
      }
  }
  return {
    zz,
    buf
  };
}
// Three lights with soft shadows.
const lights = [camera(42, 56, 2000), camera(-98, 39, 2000), camera(136, 29, 2000)],
  W = 1152,
  lf = W / 8;

function cast(s, p, n) {
  let [x, y, z] = s.project(add(p, mul(n, .014)));
  x = x * lf + W * .5;
  y = y * lf + W * .5;
  let shadow = 0;
  for (let a = -3; a <= 3; a++)
    for (let b = -3; b <= 3; b++) {
      let i = Math.round(y + b * 2.76) * W + Math.round(x + a * 2.76);
      if (s.zz[i] > z + .021) shadow++
    }
  return 1 - shadow / 49;
}

// The strip lights stay in the same world positions as the camera moves.
const strips = [
  [camera(-56, 27, 2), .276, .121, 1.08],
  [camera(-34, 27, 2), .44, .074, .96],
  [camera(52, 58, 2), .22, .45, .64],
  [camera(-130, 42, 2), .6, .137, .81],
  [camera(142, 23, 2), .113, .357, .46],
];

function render(cam, w, h, f, aa, alpha) {
  const {zz, buf} = raster(cam, w, h, f);
  const stride = w / aa * 4 + 1;
  const data = new Uint8Array(stride * h / aa), pix = new Float32Array(4 * w * h);
  const offsets = Array.from({length: 23}, (_, i) => {
    const angle = i * 2.39996, radius = f * (.02 + .27 * (i / 23) ** 2);
    return [radius * cos(angle), radius * sin(angle), (radius / f) ** 2];
  });
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      let i = y * w + x,
        z = zz[i],
        o = i * 4,
        sx = (x - w * .5) / f,
        sy = (y - h * .5) / f,
        dir = unit(add(mul(cam.z, cam.D), add(mul(cam.x, -sx), mul(cam.y, sy))));
      if (z < -50) {
        // Floor patch and diffuse contact shadow
        let q = dir[1] > .001 ? sub(cam.from, mul(dir, cam.from[1] / dir[1])) : [90, 0, 90],
          dx = max(0, abs(q[0]) - 3.25),
          dz = max(0, abs(q[2]) - 1.223),
          d = Math.hypot(dx, dz),
          t = (.51 * exp(-8 * d) + .21 * exp(-2 * (dx * dx + dz * dz)));
        if (alpha && t < .007) t = 0;
        if (alpha) {
          pix[o] = .083 * t;
          pix[o + 1] = .089 * t;
          pix[o + 2] = .101 * t;
          pix[o + 3] = t
        } else {
          let u = y / h;
          for (let j = 0; j < 3; j++) pix[o + j] = ((1 - u) * [.788, .827, .839][j] + u * [.99, .945, .862][j]) *
            (1 - .92 * t);
          pix[o + 3] = 1
        }
        continue;
      }
      let p = sub(cam.from, mul(dir, (cam.D - z) / dot(cam.z, dir))),
        n = unit([buf[o + 1], buf[o + 2], buf[o + 3]]),
        material = materials[buf[o]],
        {
          rgb,
          k,
          l,
          r,
          wood
        } = material;
      if (dot(n, dir) < 0) n = mul(n, -1);
      let refl = sub(mul(n, 2 * dot(n, dir)), dir),
        [rx, ry, rz] = refl;
      let diff = .392 + .125 * n[1],
        spec = 0;
      for (let j = 0; j < lights.length; j++) {
        let lgt = lights[j],
          nDot = dot(n, lgt.z);
        if (nDot <= 0) continue;
        let visibility = cast(lgt, p, n);
        diff += nDot * visibility * [.765, .455, .361][j];
        spec += visibility * max(0, dot(lgt.z, refl)) ** (j ? 42 : 23) * [.562, .36, .24][j];
      }
      let shine = 0;
      for (const [c, ex, ey, strength] of strips) {
        if (dot(c.z, refl) <= 0) continue;
        const u = dot(refl, c.x) / ex, v = dot(refl, c.y) / ey;
        shine += strength * exp(-(u ** 6 + v ** 6));
      }
      let fres = (1 - dot(n, dir)) ** 3,
        env = .244 + .403 * max(0, ry) + .372 * max(0, -ry) + .238 * (.5 + .5 * sin(6 * rx + 3 * rz));
      // Approximate ambient occlusion from 23 neighbors in the depth buffer.
      let ao = 0;
      for (const [dx, dy, radius2] of offsets) {
        const xx = Math.round(x + dx), yy = Math.round(y + dy);
        if (xx < 0 || xx >= w || yy < 0 || yy >= h) continue;
        let dz = zz[yy * w + xx] - z,
          dd = sqrt(radius2 + dz ** 2);
        if (dd > .65) continue;
        let sim = (dot(n, cam.x) * (xx - x) / f - dot(n, cam.y) * (yy - y) / f + dot(n, cam.z) * dz) / dd;
        ao += max(0, sim - .09) * (1 - dd / .65)
      }
      ao = clamp(1 - ao * .095, .45, 1);
      let noise = .5 + .5 * sin(45 * p[0] + 129 * p[1] + 27 * p[2] + 1.5 * sin(121 * p[2] + p[0] * 16)),
        grain = wood ? .87 + .08 * sin(164 * p[1] + 6 * sin(4 * p[2]) + 7 * sin(p[2] * 5 + p[0])) + .08 * noise :
        1 + .016 * (noise - .5);
      for (let j = 0; j < 3; j++) {
        let u = ao * (diff * (1 - r * .62) + env * r * .838) * rgb[j] * grain * (j == 0 ? 1.02 : 1);
        u += ao * ((spec * k + shine * k * (1 - l * .27) + .064 * l + .189 * fres) * ((1 - .74 * r) + .74 * r *
          sqrt(rgb[j])));
        if (material.name === 'glass glow') u += .41 * rgb[j];
        u = max(u, .0001);
        if (u > .784) u = .784 + .216 * (1 - exp(-4.63 * (u - .784)));
        pix[o + j] = clamp(u ** .46)
      }
      pix[o + 3] = 1
    }
  for (let y = 0; y < h; y += aa)
    for (let x = 0; x < w; x += aa) {
      let sum = [0, 0, 0, 0];
      for (let b = 0; b < aa; b++)
        for (let a = 0; a < aa; a++)
          for (let j = 0; j < 4; j++) sum[j] += pix[((y + b) * w + x + a) * 4 + j];
      let q = 1 + y / aa * stride + x / aa * 4;
      for (let j = 0; j < 4; j++) {
        const divisor = j === 3 ? aa * aa : (sum[3] || 1);
        data[q + j] = Math.round(255 * clamp(sum[j] / divisor));
      }
    }
  const [dx, dy] = cam.project(point), px = w * .5 + dx * f, py = h * .5 + dy * f;
  const o = Math.round(py / aa) * stride + Math.round(px / aa) * 4 + 1;
  return {
    data,
    point: [px / w, py / h],
    rgb: Array.from(data.slice(o, o + 3)),
    orig: cam.from
  };
}

function png(file, w, h, data) {
  const u32 = n => {
    let b = Buffer.alloc(4);
    b.writeUInt32BE(n >>> 0);
    return b
  };
  const chunk = (kind, bytes) => {
    let q = Buffer.concat([Buffer.from(kind), Buffer.from(bytes)]);
    return Buffer.concat([u32(bytes.length), q, u32(zlib.crc32(q))])
  };
  fs.writeFileSync(file, Buffer.concat([
    Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]),
    chunk("IHDR", Buffer.concat([u32(w), u32(h), Buffer.from([8, 6, 0, 0, 0])])),
    chunk("IDAT", zlib.deflateSync(data, {level: 7})),
    chunk("IEND", [])
  ]), {flag: "wx"});
}

// Output paths are relative to the working directory set by build.py.
if (typeof zlib.crc32 !== 'function') throw new Error('Use Node.js 22 or newer.');
fs.mkdirSync('images');
model();
console.log('Triangles:', tris.length);
for (let lgt of lights) lgt.zz = raster(lgt, W, W, lf, true).zz;
// Camera azimuth, elevation, distance, width, height, scale, transparency, target height.
const specs = {
  hero: [33, 24, 19, 840, 664, 102, 1],
  A: [49, 2, 16, 480, 352, 59, 0, 1.86],
  B: [10, 3, 16, 480, 352, 60, 0, 1.93],
  C: [131, 25, 15, 684, 486, 73, 0, 1.49]
};
const all = {point};
for (let [key, [az, el, D, w, h, f, alpha, center = 1.711]] of Object.entries(specs)) {
  const aa = 2, cam = camera(az, el, D, [0, center, 0]);
  const {data, ...info} = render(cam, w * aa, h * aa, f * aa, aa, alpha);
  png('images/' + key + '.png', w, h, data);
  all[key] = {...info, az, el, D, w, h, f, center};
  console.log(key, w + 'x' + h);
}
const overview = camera(...specs.hero.slice(0, 3));
for (const key of ['A', 'B']) {
  const [x, y] = overview.project(all[key].orig);
  const {w, h, f} = all.hero;
  all[key].projectionOnHero = [.5 + x * f / w, .5 + y * f / h];
}
fs.writeFileSync('geometry.json', JSON.stringify(all, null, 2), {flag: 'wx'});
