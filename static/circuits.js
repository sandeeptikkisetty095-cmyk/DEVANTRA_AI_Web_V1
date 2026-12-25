/* DEVANTRA AI diagram library: exact ECE circuit and block diagrams drawn from code (SVG).
   window.DevantraDiagrams = { list, get(id), svg(id), find(text) } */
(function () {
  var S = "#1c4e75", T = "#061826", W = 2.2, FONT = "Inter,Arial,sans-serif";

  /* ---------- drawing kit ---------- */
  function sub(s) { return String(s).replace(/~([A-Za-z])/g, '<tspan text-decoration="overline">$1</tspan>').replace(/_\{?([A-Za-z0-9+\-]+)\}?/g, '<tspan dy="5" font-size="11">$1</tspan>'); }
  function ln(pts) { return '<polyline points="' + pts.map(function (p) { return p[0] + "," + p[1]; }).join(" ") + '" fill="none" stroke="' + S + '" stroke-width="' + W + '" stroke-linecap="round" stroke-linejoin="round"/>'; }
  function dot(x, y) { return '<circle cx="' + x + '" cy="' + y + '" r="4" fill="' + S + '"/>'; }
  function term(x, y) { return '<circle cx="' + x + '" cy="' + y + '" r="5" fill="#fff" stroke="' + S + '" stroke-width="' + W + '"/>'; }
  function tx(x, y, s, o) {
    o = o || {};
    return '<text x="' + x + '" y="' + y + '" text-anchor="' + (o.a || "middle") + '" font-size="' + (o.s || 15) + '" font-family="' + FONT + '" fill="' + (o.c || T) + '"' + (o.i ? ' font-style="italic"' : "") + (o.b ? ' font-weight="600"' : "") + ">" + sub(s) + "</text>";
  }
  function gnd(x, y) {
    return '<g stroke="' + S + '" stroke-width="' + W + '" stroke-linecap="round"><line x1="' + x + '" y1="' + y + '" x2="' + x + '" y2="' + (y + 10) + '"/><line x1="' + (x - 14) + '" y1="' + (y + 10) + '" x2="' + (x + 14) + '" y2="' + (y + 10) + '"/><line x1="' + (x - 9) + '" y1="' + (y + 16) + '" x2="' + (x + 9) + '" y2="' + (y + 16) + '"/><line x1="' + (x - 4) + '" y1="' + (y + 22) + '" x2="' + (x + 4) + '" y2="' + (y + 22) + '"/></g>';
  }
  function rail(x1, x2, y, label) { return ln([[x1, y], [x2, y]]) + tx((x1 + x2) / 2, y - 8, label, { b: 1 }); }
  function arrowHead(tx_, ty_, dx, dy, size) {
    size = size || 10; var l = Math.sqrt(dx * dx + dy * dy); dx /= l; dy /= l;
    var bx = tx_ - dx * size, by = ty_ - dy * size, px = -dy * size * 0.45, py = dx * size * 0.45;
    return '<polygon points="' + tx_ + "," + ty_ + " " + (bx + px) + "," + (by + py) + " " + (bx - px) + "," + (by - py) + '" fill="' + S + '"/>';
  }
  var BODY = {
    R: { half: 30, svg: '<polyline points="-30,0 -21,0 -16,-9 -8,9 0,-9 8,9 16,-9 21,0 30,0"/>' },
    C: { half: 6, svg: '<line x1="-6" y1="-16" x2="-6" y2="16"/><line x1="6" y1="-16" x2="6" y2="16"/>' },
    L: { half: 24, svg: '<path d="M-24 0 a6 6 0 0 1 12 0 a6 6 0 0 1 12 0 a6 6 0 0 1 12 0 a6 6 0 0 1 12 0"/>' },
    D: { half: 10, svg: '<polygon points="-10,-12 -10,12 10,0" fill="#fff"/><line x1="10" y1="-12" x2="10" y2="12"/>' },
    Z: { half: 10, svg: '<polygon points="-10,-12 -10,12 10,0" fill="#fff"/><polyline points="6,-12 10,-12 10,12 14,12"/>' }
  };
  /* two-terminal part from (x1,y1) to (x2,y2); label sits beside it */
  function two(kind, x1, y1, x2, y2, label, o) {
    o = o || {};
    var dx = x2 - x1, dy = y2 - y1, len = Math.sqrt(dx * dx + dy * dy), ang = Math.atan2(dy, dx) * 180 / Math.PI;
    var mx = (x1 + x2) / 2, my = (y1 + y2) / 2, h = len / 2, b = BODY[kind];
    var g = '<g transform="translate(' + mx + " " + my + ") rotate(" + ang + ')" fill="none" stroke="' + S + '" stroke-width="' + W + '" stroke-linecap="round" stroke-linejoin="round">' +
      (kind === "R" ? "" : '<line x1="' + -h + '" y1="0" x2="' + -b.half + '" y2="0"/><line x1="' + b.half + '" y1="0" x2="' + h + '" y2="0"/>') +
      (kind === "R" ? '<line x1="' + -h + '" y1="0" x2="-30" y2="0"/><line x1="30" y1="0" x2="' + h + '" y2="0"/>' : "") + b.svg + "</g>";
    if (label) {
      var ux = dx / len, uy = dy / len, side = o.side || 1, d = o.d || 28;
      var lx = mx + uy * d * side, ly = my - ux * d * side;
      var vertical = Math.abs(ux) < 0.5;
      g += tx(lx + (vertical ? (lx > mx ? 2 : -2) : 0), vertical ? ly + 5 : (ly < my ? ly : ly + 8), label, { a: vertical ? (lx > mx ? "start" : "end") : "middle" });
    }
    return g;
  }
  /* round sources: kind ac | dc ; p1 is the + side for dc */
  function source(kind, x1, y1, x2, y2, label) {
    var dx = x2 - x1, dy = y2 - y1, len = Math.sqrt(dx * dx + dy * dy), ux = dx / len, uy = dy / len, mx = (x1 + x2) / 2, my = (y1 + y2) / 2, r = 18;
    var s = ln([[x1, y1], [mx - ux * r, my - uy * r]]) + ln([[mx + ux * r, my + uy * r], [x2, y2]]) +
      '<circle cx="' + mx + '" cy="' + my + '" r="' + r + '" fill="#fff" stroke="' + S + '" stroke-width="' + W + '"/>';
    if (kind === "ac") s += '<path d="M' + (mx - 10) + " " + my + " q5 -10 10 0 t10 0" + '" fill="none" stroke="' + S + '" stroke-width="2"/>';
    else s += tx(mx - ux * 8, my - uy * 8 + 5, "+", { s: 16, b: 1 }) + tx(mx + ux * 8, my + uy * 8 + 5, "\u2212", { s: 16, b: 1 });
    if (label) { var vertical = Math.abs(ux) < 0.5; s += vertical ? tx(mx - 28, my + 5, label, { a: "end" }) : tx(mx, my - 28, label); }
    return s;
  }
  function opamp(x, y, swap) {
    var a = swap ? y + 25 : y - 25, b = swap ? y - 25 : y + 25; /* a = inverting input row, b = non-inverting */
    return {
      svg: '<polygon points="' + x + "," + (y - 52) + " " + x + "," + (y + 52) + " " + (x + 100) + "," + y + '" fill="#fff" stroke="' + S + '" stroke-width="' + W + '" stroke-linejoin="round"/>' +
        tx(x + 12, a + 5, "\u2212", { a: "start", s: 18, b: 1 }) + tx(x + 12, b + 5, "+", { a: "start", s: 18, b: 1 }),
      inm: [x, a], inp: [x, b], out: [x + 100, y]
    };
  }
  function bjt(x, y) {
    return {
      svg: '<g fill="none" stroke="' + S + '" stroke-width="' + W + '" stroke-linecap="round" stroke-linejoin="round"><line x1="' + x + '" y1="' + y + '" x2="' + (x + 22) + '" y2="' + y + '"/><line x1="' + (x + 22) + '" y1="' + (y - 22) + '" x2="' + (x + 22) + '" y2="' + (y + 22) + '"/>' +
        '<polyline points="' + (x + 22) + "," + (y - 10) + " " + (x + 50) + "," + (y - 32) + " " + (x + 50) + "," + (y - 60) + '"/><polyline points="' + (x + 22) + "," + (y + 10) + " " + (x + 50) + "," + (y + 32) + " " + (x + 50) + "," + (y + 60) + '"/></g>' +
        arrowHead(x + 47, y + 29.6, 28, 22, 11),
      B: [x, y], C: [x + 50, y - 60], E: [x + 50, y + 60]
    };
  }
  function mos(x, y, type, mir) {
    var p = type === "p", m = mir ? -1 : 1;
    var s = '<g transform="translate(' + x + " " + y + ") scale(" + m + "," + (p ? -1 : 1) + ')" fill="none" stroke="' + S + '" stroke-width="' + W + '" stroke-linecap="round" stroke-linejoin="round">' +
      '<line x1="0" y1="0" x2="' + (p ? 14 : 22) + '" y2="0"/>' + (p ? '<circle cx="18" cy="0" r="4" fill="#fff"/>' : "") +
      '<line x1="22" y1="-22" x2="22" y2="22"/><line x1="31" y1="-24" x2="31" y2="-11"/><line x1="31" y1="-6" x2="31" y2="6"/><line x1="31" y1="11" x2="31" y2="24"/>' +
      '<polyline points="31,-17 56,-17 56,-50"/><polyline points="31,17 56,17 56,50"/></g>';
    var D = p ? [x + 56 * m, y + 50] : [x + 56 * m, y - 50], Sx = p ? [x + 56 * m, y - 50] : [x + 56 * m, y + 50];
    return { svg: s, G: [x, y], D: D, S: Sx };
  }
  /* gates: origin (x,y) is the left edge of the body, vertical centre y */
  function gate(type, x, y) {
    var s = '<g fill="#fff" stroke="' + S + '" stroke-width="' + W + '" stroke-linecap="round" stroke-linejoin="round">', ins, out, bub = 0;
    var andPath = "M" + x + " " + (y - 25) + " H" + (x + 25) + " A25 25 0 0 1 " + (x + 25) + " " + (y + 25) + " H" + x + " Z";
    var orPath = "M" + x + " " + (y - 25) + " Q" + (x + 30) + " " + (y - 25) + " " + (x + 55) + " " + y + " Q" + (x + 30) + " " + (y + 25) + " " + x + " " + (y + 25) + " Q" + (x + 14) + " " + y + " " + x + " " + (y - 25) + " Z";
    if (type === "AND" || type === "NAND") { s += '<path d="' + andPath + '"/>'; ins = [[x - 15, y - 12], [x - 15, y + 12]]; out = x + 50; bub = type === "NAND"; }
    else if (type === "OR" || type === "NOR" || type === "XOR") {
      s += '<path d="' + orPath + '"/>'; ins = [[x - 15, y - 12], [x - 15, y + 12]]; out = x + 55; bub = type === "NOR";
      if (type === "XOR") s += '<path d="M' + (x - 7) + " " + (y - 25) + " Q" + (x + 7) + " " + y + " " + (x - 7) + " " + (y + 25) + '" fill="none"/>';
    } else { s += '<polygon points="' + x + "," + (y - 20) + " " + x + "," + (y + 20) + " " + (x + 36) + "," + y + '"/>'; ins = [[x - 15, y]]; out = x + 36; bub = 1; }
    if (bub) { s += '<circle cx="' + (out + 5) + '" cy="' + y + '" r="5"/>'; out += 10; }
    s += "</g>";
    var left = type === "XOR" ? x - 7 : x;
    ins.forEach(function (p) { s += ln([p, [type === "XOR" ? left + 6 : x, p[1]]]); });
    s += ln([[out, y], [out + 15, y]]);
    return { svg: s, in: ins, out: [out + 15, y] };
  }
  function box(x, y, w, h, label, o) {
    o = o || {}; var lines = [].concat(label), s = '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="' + (o.r == null ? 8 : o.r) + '" fill="' + (o.fill || "#fff") + '" stroke="' + S + '" stroke-width="' + W + '"/>';
    lines.forEach(function (t, i) { s += tx(x + w / 2, y + h / 2 + 5 - (lines.length - 1) * 9 + i * 18, t, { b: o.b == null ? 1 : o.b }); });
    return s;
  }
  function hopV(x, y1, y2, hops) {
    var d = "M" + x + " " + y1, dir = y2 > y1 ? 1 : -1;
    (hops || []).forEach(function (h) { d += " V" + (h - 7 * dir) + " a7 7 0 0 1 0 " + (14 * dir); });
    return '<path d="' + d + " V" + y2 + '" fill="none" stroke="' + S + '" stroke-width="' + W + '"/>';
  }
  function wrap(w, h, inner) { return { w: w, h: h, inner: inner.join("") }; }

  /* ---------- diagrams ---------- */
  var D = [];
  function add(id, title, cat, desc, kw, make) { D.push({ id: id, title: title, cat: cat, desc: desc, kw: kw, make: make }); }

  add("half-wave-rectifier", "Half-wave rectifier", "Devices and circuits", "A single diode passes only the positive half-cycles of the AC input to the load.", ["half wave", "half-wave", "rectifier"], function () {
    var o = [];
    o.push(source("ac", 70, 200, 70, 60, "V_s"), ln([[70, 60], [140, 60]]), two("D", 140, 60, 240, 60, "D"), ln([[240, 60], [400, 60]]));
    o.push(two("R", 400, 60, 400, 200, "R_L", { side: -1 }), ln([[70, 200], [400, 200]]), dot(235, 200), gnd(235, 200));
    o.push(tx(436, 92, "+", { b: 1 }), tx(436, 186, "\u2212", { b: 1 }), tx(452, 134, "V_out", { a: "start" }));
    return wrap(540, 250, o);
  });

  add("bridge-rectifier", "Full-wave bridge rectifier", "Devices and circuits", "Four diodes steer both half-cycles through the load in the same direction.", ["bridge", "full wave", "full-wave"], function () {
    var o = [], L = [150, 170], R = [350, 170], T_ = [250, 80], B = [250, 260];
    o.push(two("D", L[0], L[1], T_[0], T_[1], "D_1", { side: 1, d: 26 }), two("D", R[0], R[1], T_[0], T_[1], "D_2", { side: -1, d: 26 }));
    o.push(two("D", B[0], B[1], L[0], L[1], "D_3", { side: -1, d: 26 }), two("D", B[0], B[1], R[0], R[1], "D_4", { side: 1, d: 26 }));
    o.push(source("ac", L[0], L[1], R[0], R[1], ""), tx(250, 142, "V_s"));
    o.push(dot(L[0], L[1]), dot(R[0], R[1]), dot(T_[0], T_[1]), dot(B[0], B[1]));
    o.push(ln([[T_[0], T_[1]], [250, 30], [470, 30]]), two("R", 470, 30, 470, 310, "R_L", { side: 1 }), ln([[470, 310], [250, 310], [B[0], B[1]]]), gnd(250, 310));
    o.push(tx(494, 62, "+", { b: 1 }), tx(494, 300, "\u2212", { b: 1 }));
    return wrap(560, 350, o);
  });

  add("zener-regulator", "Zener voltage regulator", "Devices and circuits", "The Zener diode, reverse biased, holds the load voltage nearly constant.", ["zener", "voltage regulator", "regulator"], function () {
    var o = [];
    o.push(source("dc", 70, 60, 70, 240, "V_in"), ln([[70, 60], [110, 60]]), two("R", 110, 60, 230, 60, "R_s"), ln([[230, 60], [440, 60]]));
    o.push(two("Z", 320, 240, 320, 60, "D_Z", { side: 1 }), two("R", 420, 60, 420, 240, "R_L", { side: -1 }), dot(320, 60), dot(320, 240), dot(420, 60), dot(420, 240));
    o.push(ln([[70, 240], [440, 240]]), gnd(245, 240), tx(470, 70, "+", { b: 1 }), tx(470, 236, "\u2212", { b: 1 }), tx(486, 152, "V_out", { a: "start" }));
    return wrap(560, 290, o);
  });

  add("ce-amplifier", "Common-emitter amplifier", "Devices and circuits", "NPN amplifier with voltage-divider bias, coupling capacitors and an emitter bypass capacitor.", ["common emitter", "common-emitter", "ce amplifier", "voltage divider bias", "bjt amplifier", "transistor amplifier"], function () {
    var o = [], q = bjt(210, 190);
    o.push(q.svg, ln([[130, 50], [260, 50]]), tx(195, 36, "+V_CC", { b: 1 }));
    o.push(two("R", 130, 50, 130, 130, "R_1", { side: -1 }), ln([[130, 130], [130, 190]]), two("R", 130, 190, 130, 270, "R_2", { side: -1 }), ln([[130, 270], [130, 330]]));
    o.push(two("R", 260, 50, 260, 130, "R_C", { side: 1 }), ln([[260, 130], [q.C[0], q.C[1]]]));
    o.push(ln([[130, 190], [210, 190]]), dot(130, 190), two("C", 20, 190, 100, 190, "C_in"), ln([[100, 190], [130, 190]]), term(20, 190), tx(20, 172, "V_in"));
    o.push(dot(260, 130), ln([[260, 130], [340, 130]]), two("C", 340, 130, 420, 130, "C_out"), ln([[420, 130], [450, 130]]), term(450, 130), tx(450, 112, "V_out"));
    o.push(two("R", q.E[0], q.E[1], 260, 330, "R_E", { side: -1 }), dot(260, q.E[1]), ln([[260, q.E[1]], [340, q.E[1]]]), two("C", 340, q.E[1], 340, 330, "C_E", { side: 1 }));
    o.push(ln([[130, 330], [340, 330]]), dot(260, 330), gnd(235, 330),);
    return wrap(500, 380, o);
  });

  function opampAmp(zin, zf, inv, vin, vout) {
    var o = [], a = opamp(260, 150, !inv);
    o.push(a.svg);
    if (inv) {
      o.push(term(40, a.inm[1]), tx(40, a.inm[1] - 18, "V_in"), two(zin[0], 40, a.inm[1], 190, a.inm[1], zin[1]), ln([[190, a.inm[1]], [a.inm[0], a.inm[1]]]), dot(220, a.inm[1]));
      o.push(ln([[220, a.inm[1]], [220, 50]]), two(zf[0], 220, 50, 420, 50, zf[1]), ln([[420, 50], [420, a.out[1]]]), dot(420, a.out[1]));
      o.push(ln([[a.inp[0], a.inp[1]], [230, a.inp[1]], [230, 215]]), gnd(230, 215));
    }
    o.push(ln([[a.out[0], a.out[1]], [500, a.out[1]]]), term(500, a.out[1]), tx(500, a.out[1] - 16, "V_out"));
    return { o: o, a: a };
  }
  add("inverting-amplifier", "Inverting amplifier (op-amp)", "Analog circuits", "Gain = \u2212R_f / R_in. The inverting input is a virtual ground.", ["inverting amplifier", "inverting op", "op-amp amplifier", "op amp amplifier"], function () {
    var r = opampAmp(["R", "R_in"], ["R", "R_f"], true); return wrap(560, 260, r.o);
  });
  add("integrator", "Op-amp integrator", "Analog circuits", "A capacitor in the feedback path makes the output the time integral of the input.", ["integrator"], function () {
    var r = opampAmp(["R", "R"], ["C", "C"], true); return wrap(560, 260, r.o);
  });
  add("differentiator", "Op-amp differentiator", "Analog circuits", "A capacitor at the input and a resistor in feedback give an output proportional to dVin/dt.", ["differentiator"], function () {
    var r = opampAmp(["C", "C"], ["R", "R"], true); return wrap(560, 260, r.o);
  });
  add("non-inverting-amplifier", "Non-inverting amplifier (op-amp)", "Analog circuits", "Gain = 1 + R_f / R_1. The input is applied to the non-inverting terminal.", ["non-inverting", "non inverting", "noninverting"], function () {
    var o = [], a = opamp(260, 150, true);
    o.push(a.svg, term(40, a.inp[1]), tx(40, a.inp[1] - 18, "V_in"), ln([[40, a.inp[1]], [a.inp[0], a.inp[1]]]));
    o.push(ln([[a.inm[0], a.inm[1]], [220, a.inm[1]]]), dot(220, a.inm[1]));
    o.push(two("R", 220, a.inm[1], 220, 270, "R_f", { side: 1 }), ln([[220, 270], [420, 270], [420, a.out[1]]]), dot(420, a.out[1]));
    o.push(two("R", 220, a.inm[1], 100, a.inm[1], "R_1"), ln([[100, a.inm[1]], [100, 235]]), gnd(100, 235));
    o.push(ln([[a.out[0], a.out[1]], [500, a.out[1]]]), term(500, a.out[1]), tx(500, a.out[1] - 16, "V_out"));
    return wrap(560, 310, o);
  });
  add("voltage-follower", "Voltage follower (buffer)", "Analog circuits", "Unity gain: the output is connected straight back to the inverting input.", ["voltage follower", "buffer amplifier", "unity gain"], function () {
    var o = [], a = opamp(260, 150, true);
    o.push(a.svg, term(60, a.inp[1]), tx(60, a.inp[1] - 18, "V_in"), ln([[60, a.inp[1]], [a.inp[0], a.inp[1]]]));
    o.push(ln([[a.out[0], a.out[1]], [480, a.out[1]]]), dot(420, a.out[1]), ln([[420, a.out[1]], [420, 240], [230, 240], [230, a.inm[1]], [a.inm[0], a.inm[1]]]), term(480, a.out[1]), tx(480, a.out[1] - 16, "V_out"));
    return wrap(540, 270, o);
  });
  add("summing-amplifier", "Summing amplifier (op-amp)", "Analog circuits", "Each input current adds at the virtual ground; Vout = \u2212R_f (V1/R1 + V2/R2 + V3/R3).", ["summing amplifier", "summer", "adder circuit"], function () {
    var o = [], a = opamp(300, 230, false), ys = [90, 140, 190];
    o.push(a.svg);
    ys.forEach(function (y, i) { o.push(term(30, y), tx(30, y - 12, "V_" + (i + 1)), two("R", 30, y, 200, y, "R_" + (i + 1)), ln([[200, y], [230, y]])); });
    o.push(ln([[230, 90], [230, a.inm[1]], [a.inm[0], a.inm[1]]]), dot(230, 140), dot(230, 190), dot(265, a.inm[1]));
    o.push(ln([[265, a.inm[1]], [265, 56]]), two("R", 265, 56, 440, 56, "R_f", { side: 1 }), ln([[440, 56], [440, a.out[1]]]), dot(440, a.out[1]));
    o.push(ln([[a.inp[0], a.inp[1]], [280, a.inp[1]], [280, 310]]), gnd(280, 310));
    o.push(ln([[a.out[0], a.out[1]], [520, a.out[1]]]), term(520, a.out[1]), tx(520, a.out[1] - 16, "V_out"));
    return wrap(580, 360, o);
  });

  add("rc-low-pass", "RC low-pass filter", "Network analysis", "Passes low frequencies; cut-off frequency f_c = 1 / (2\u03c0RC).", ["low pass", "low-pass", "lowpass"], function () {
    var o = [];
    o.push(term(40, 80), tx(40, 62, "V_in"), two("R", 40, 80, 240, 80, "R"), ln([[240, 80], [400, 80]]), dot(320, 80), two("C", 320, 80, 320, 190, "C", { side: 1 }));
    o.push(ln([[320, 190], [320, 220]]), gnd(320, 220), term(400, 80), tx(400, 62, "V_out"));
    return wrap(460, 270, o);
  });
  add("rc-high-pass", "RC high-pass filter", "Network analysis", "Passes high frequencies; cut-off frequency f_c = 1 / (2\u03c0RC).", ["high pass", "high-pass", "highpass"], function () {
    var o = [];
    o.push(term(40, 80), tx(40, 62, "V_in"), two("C", 40, 80, 240, 80, "C"), ln([[240, 80], [400, 80]]), dot(320, 80), two("R", 320, 80, 320, 190, "R", { side: 1 }));
    o.push(ln([[320, 190], [320, 220]]), gnd(320, 220), term(400, 80), tx(400, 62, "V_out"));
    return wrap(460, 270, o);
  });
  add("series-rlc", "Series RLC circuit", "Network analysis", "Resonance occurs at \u03c9\u2080 = 1 / \u221a(LC), where the reactances cancel.", ["rlc", "series resonance", "resonant circuit"], function () {
    var o = [];
    o.push(source("ac", 80, 220, 80, 60, "V_s"), ln([[80, 60], [130, 60]]), two("R", 130, 60, 250, 60, "R"), two("L", 250, 60, 370, 60, "L"), ln([[370, 60], [450, 60], [450, 100]]), two("C", 450, 100, 450, 180, "C", { side: 1 }), ln([[450, 180], [450, 220], [80, 220]]));
    return wrap(540, 260, o);
  });
  add("thevenin-equivalent", "Th\u00e9venin equivalent circuit", "Network analysis", "Any linear network seen from two terminals equals V_th in series with R_th.", ["thevenin", "th\u00e9venin", "norton"], function () {
    var o = [];
    o.push(source("dc", 80, 70, 80, 200, "V_th"), ln([[80, 70], [140, 70]]), two("R", 140, 70, 260, 70, "R_th"), ln([[260, 70], [340, 70]]), term(340, 70), ln([[80, 200], [340, 200]]), term(340, 200));
    o.push(tx(366, 136, "Load", { a: "start" }), '<path d="M356 82 v108" stroke="' + S + '" stroke-width="1.5" fill="none" stroke-dasharray="4 4"/>', tx(340, 54, "a"), tx(340, 226, "b"));
    return wrap(440, 250, o);
  });

  add("logic-gates", "Basic logic gates", "Digital electronics", "AND, OR, NOT, NAND, NOR and XOR with their symbols and truth behaviour.", ["logic gate", "logic gates", "nand gate", "nor gate", "xor gate", "and gate", "or gate", "not gate"], function () {
    var o = [], names = ["AND", "OR", "NOT", "NAND", "NOR", "XOR"], notes = ["Y = A\u00b7B", "Y = A + B", "Y = A\u2032", "Y = (A\u00b7B)\u2032", "Y = (A + B)\u2032", "Y = A \u2295 B"];
    names.forEach(function (n, i) {
      var cx = 80 + (i % 3) * 200, cy = 70 + Math.floor(i / 3) * 140, g = gate(n, cx, cy);
      o.push(g.svg); g.in.forEach(function (p, k) { o.push(ln([[p[0] - 22, p[1]], p]), tx(p[0] - 28, p[1] + 5, k ? "B" : "A", { a: "end", s: 13 })); });
      o.push(tx(cx + 30, cy + 52, n, { b: 1, s: 14 }), tx(cx + 30, cy + 70, notes[i], { s: 13, c: "#3b627f" }));
    });
    return wrap(640, 290, o);
  });
  add("half-adder", "Half adder", "Digital electronics", "Sum = A \u2295 B (XOR), Carry = A\u00b7B (AND).", ["half adder", "adder"], function () {
    var o = [], x = gate("XOR", 300, 70), a = gate("AND", 300, 190);
    o.push(x.svg, a.svg);
    o.push(term(40, x.in[0][1]), tx(26, x.in[0][1] + 5, "A", { a: "end" }), ln([[40, x.in[0][1]], x.in[0]]), dot(110, x.in[0][1]), ln([[110, x.in[0][1]], [110, a.in[0][1]], a.in[0]]));
    o.push(term(40, x.in[1][1]), tx(26, x.in[1][1] + 5, "B", { a: "end" }), ln([[40, x.in[1][1]], x.in[1]]), dot(75, x.in[1][1]), ln([[75, x.in[1][1]], [75, a.in[1][1]], a.in[1]]));
    o.push(ln([x.out, [470, x.out[1]]]), term(470, x.out[1]), tx(490, x.out[1] + 5, "Sum", { a: "start" }), ln([a.out, [470, a.out[1]]]), term(470, a.out[1]), tx(490, a.out[1] + 5, "Carry", { a: "start" }));
    return wrap(560, 260, o);
  });
  add("sr-latch", "SR latch (NOR)", "Digital electronics", "Two cross-coupled NOR gates store one bit. S = 1 sets Q, R = 1 resets Q.", ["sr latch", "s-r latch", "latch", "sr flip", "cross-coupled"], function () {
    var o = [], g1 = gate("NOR", 200, 70), g2 = gate("NOR", 200, 220);
    o.push(g1.svg, g2.svg);
    o.push(term(40, g1.in[0][1]), tx(26, g1.in[0][1] + 5, "R", { a: "end" }), ln([[40, g1.in[0][1]], g1.in[0]]));
    o.push(term(40, g2.in[1][1]), tx(26, g2.in[1][1] + 5, "S", { a: "end" }), ln([[40, g2.in[1][1]], g2.in[1]]));
    o.push(ln([g1.out, [450, g1.out[1]]]), dot(330, g1.out[1]), term(450, g1.out[1]), tx(470, g1.out[1] + 5, "Q", { a: "start" }));
    o.push(ln([g2.out, [450, g2.out[1]]]), dot(300, g2.out[1]), term(450, g2.out[1]), tx(470, g2.out[1] + 5, "~Q", { a: "start" }));
    o.push(ln([[330, g1.out[1]], [330, 135], [150, 135], [150, g2.in[0][1]], g2.in[0]]));
    o.push(ln([[300, g2.out[1]], [300, 165], [120, 165], [120, g1.in[1][1]], g1.in[1]]));
    return wrap(540, 300, o);
  });
  function ffBlock(title, ins, qlabel) {
    var o = [], x = 200, y = 40, w = 130, h = 40 + ins.length * 40;
    o.push(box(x, y, w, h, "", { r: 6 }), tx(x + w / 2, y + 22, title, { b: 1 }));
    ins.forEach(function (n, i) {
      var py = y + 55 + i * 40;
      o.push(ln([[x - 50, py], [x, py]]), term(x - 50, py), tx(x - 62, py + 5, n.replace(">", ""), { a: "end" }));
      if (n === ">CLK" || n === ">") o.push('<polyline points="' + x + "," + (py - 9) + " " + (x + 14) + "," + py + " " + x + "," + (py + 9) + '" fill="none" stroke="' + S + '" stroke-width="' + W + '"/>');
      if (n !== ">CLK") o.push(tx(x + 10, py + 5, n, { a: "start", s: 13, c: "#3b627f" }));
    });
    o.push(ln([[x + w, y + 55], [x + w + 50, y + 55]]), term(x + w + 50, y + 55), tx(x + w + 62, y + 60, "Q", { a: "start" }));
    o.push(ln([[x + w, y + h - 25], [x + w + 50, y + h - 25]]), term(x + w + 50, y + h - 25), tx(x + w + 62, y + h - 20, "~Q", { a: "start" }));
    o.push(tx(x + w - 10, y + 60, "Q", { a: "end", s: 13, c: "#3b627f" }), tx(x + w - 10, y + h - 20, "~Q", { a: "end", s: 13, c: "#3b627f" }));
    return wrap(440, y + h + 30, o);
  }
  add("d-flip-flop", "D flip-flop", "Digital electronics", "On each active clock edge Q takes the value of D.", ["d flip", "d-flip", "flip flop", "flip-flop", "data flip"], function () { return ffBlock("D flip-flop", ["D", ">CLK"]); });
  add("jk-flip-flop", "JK flip-flop", "Digital electronics", "J = K = 1 toggles the output on each clock edge; J = K = 0 holds it.", ["jk flip", "j-k flip", "toggle", "race around"], function () { return ffBlock("JK flip-flop", ["J", ">CLK", "K"]); });
  add("mux-4to1", "4:1 multiplexer", "Digital electronics", "Select lines S1 S0 choose which of four data inputs reaches the output.", ["multiplexer", "mux", "data selector"], function () {
    var o = [];
    o.push('<polygon points="200,30 320,70 320,210 200,250" fill="#fff" stroke="' + S + '" stroke-width="' + W + '" stroke-linejoin="round"/>');
    ["I0", "I1", "I2", "I3"].forEach(function (n, i) { var y = 80 + i * 40 + 0; o.push(ln([[140, y], [200, y]]), term(140, y), tx(126, y + 5, n, { a: "end" })); });
    o.push(tx(260, 146, "4 : 1", { b: 1 }), tx(260, 166, "MUX", { b: 1 }));
    o.push(ln([[320, 140], [390, 140]]), term(390, 140), tx(406, 145, "Y", { a: "start" }));
    o.push(ln([[245, 235], [245, 280]]), term(245, 280), tx(245, 302, "S_0"), ln([[285, 222], [285, 280]]), term(285, 280), tx(285, 302, "S_1"));
    return wrap(460, 320, o);
  });

  function inverterParts() {
    var p = mos(130, 120, "p"), n = mos(130, 260, "n");
    return { p: p, n: n };
  }
  add("cmos-inverter", "CMOS inverter", "VLSI design", "PMOS pulls the output up to VDD, NMOS pulls it down to ground. Only one conducts in steady state.", ["cmos inverter", "inverter", "vlsi inverter", "inverter delay"], function () {
    var o = [], t = inverterParts(), p = t.p, n = t.n;
    o.push(p.svg, n.svg);
    o.push(ln([[p.S[0], p.S[1]], [p.S[0], 40]]), rail(p.S[0] - 60, p.S[0] + 60, 40, "V_DD"));
    o.push(ln([[n.S[0], n.S[1]], [n.S[0], 340]]), gnd(n.S[0], 340));
    o.push(ln([[p.D[0], p.D[1]], [n.D[0], n.D[1]]]), dot(186, 190));
    o.push(ln([[p.G[0], p.G[1]], [90, p.G[1]], [90, n.G[1]], [n.G[0], n.G[1]]]), dot(90, 190), ln([[50, 190], [90, 190]]), term(50, 190), tx(50, 172, "V_in"));
    o.push(ln([[186, 190], [380, 190]]), term(380, 190), tx(380, 172, "V_out"), dot(300, 190), two("C", 300, 190, 300, 280, "C_L", { side: 1 }), ln([[300, 280], [300, 300]]), gnd(300, 300));
    o.push(tx(222, 125, "PMOS", { a: "start", s: 12, c: "#3b627f" }), tx(222, 265, "NMOS", { a: "start", s: 12, c: "#3b627f" }));
    return wrap(460, 380, o);
  });
  add("cmos-nand", "CMOS 2-input NAND", "VLSI design", "PMOS transistors in parallel pull up; NMOS transistors in series pull down. Y = (A\u00b7B)\u2032.", ["cmos nand", "nand gate", "transistor level nand"], function () {
    var o = [], pA = mos(110, 120, "p"), pB = mos(360, 120, "p", 1), nA = mos(110, 285, "n"), nB = mos(222, 415, "n", 1);
    o.push(pA.svg, pB.svg, nA.svg, nB.svg);
    o.push(ln([pA.S, [pA.S[0], 40], [pB.S[0], 40], pB.S]), rail(pA.S[0] - 30, pB.S[0] + 30, 40, "V_DD"), dot(pA.S[0], 40), dot(pB.S[0], 40));
    o.push(ln([pA.D, [pA.D[0], 190], [pB.D[0], 190], pB.D]), ln([[pA.D[0], 190], nA.D]), dot(pA.D[0], 190), dot(pB.D[0], 190));
    o.push(ln([[pB.D[0], 190], [380, 190]]), term(380, 190), tx(380, 172, "Y"));
    o.push(ln([nA.S, nB.D]), ln([nB.S, [nB.S[0], 500]]), gnd(nB.S[0], 500));
    o.push(ln([pA.G, [60, pA.G[1]], [60, nA.G[1]], nA.G]), dot(60, 250), ln([[30, 250], [60, 250]]), term(30, 250), tx(30, 232, "A"));
    o.push(ln([pB.G, [430, pB.G[1]], [430, nB.G[1]], nB.G]), dot(430, 270), ln([[430, 270], [470, 270]]), term(470, 270), tx(470, 252, "B"));
    o.push(tx(236, 160, "parallel PMOS", { s: 12, c: "#3b627f" }), tx(236, 320, "series NMOS", { s: 12, c: "#3b627f", a: "start" }));
    return wrap(520, 550, o);
  });
  add("cmos-nor", "CMOS 2-input NOR", "VLSI design", "PMOS transistors in series pull up; NMOS transistors in parallel pull down. Y = (A + B)\u2032.", ["cmos nor", "nor gate", "transistor level nor"], function () {
    var o = [], pA = mos(110, 120, "p"), pB = mos(222, 250, "p", 1), nA = mos(110, 420, "n"), nB = mos(360, 420, "n", 1);
    o.push(pA.svg, pB.svg, nA.svg, nB.svg);
    o.push(ln([pA.S, [pA.S[0], 40]]), rail(pA.S[0] - 60, pA.S[0] + 60, 40, "V_DD"));
    o.push(ln([pA.D, pB.S]), ln([pB.D, [pB.D[0], 335], [nB.D[0], 335], nB.D]), ln([[nA.D[0], 335], nA.D]), dot(nA.D[0], 335));
    o.push(ln([[nB.D[0], 335], [380, 335]]), term(380, 335), tx(380, 317, "Y"), dot(nB.D[0], 335));
    o.push(ln([nA.S, [nA.S[0], 505], [nB.S[0], 505], nB.S]), dot(nA.S[0], 505), gnd(235, 505), dot(235, 505));
    o.push(ln([pA.G, [60, pA.G[1]], [60, nA.G[1]], nA.G]), dot(60, 270), ln([[30, 270], [60, 270]]), term(30, 270), tx(30, 252, "A"));
    o.push(ln([pB.G, [430, pB.G[1]], [430, nB.G[1]], nB.G]), dot(430, 290), ln([[430, 290], [470, 290]]), term(470, 290), tx(470, 272, "B"));
    o.push(tx(250, 190, "series PMOS", { s: 12, c: "#3b627f", a: "start" }), tx(236, 470, "parallel NMOS", { s: 12, c: "#3b627f" }));
    return wrap(520, 560, o);
  });

  add("communication-system", "Communication system block diagram", "Communications", "Information source, transmitter, channel (with noise), receiver and destination.", ["communication system", "block diagram of communication", "transmitter receiver", "noise channel"], function () {
    var o = [], names = [["Information", "source"], ["Transmitter"], ["Channel"], ["Receiver"], ["Destination"]], x = 20;
    names.forEach(function (n, i) { o.push(box(x + i * 160, 70, 120, 64, n)); if (i < 4) o.push(ln([[x + i * 160 + 120, 102], [x + (i + 1) * 160, 102]]), arrowHead(x + (i + 1) * 160, 102, 1, 0, 11)); });
    o.push(ln([[360 + 60, 20], [360 + 60, 70]]), arrowHead(420, 70, 0, 1, 11), tx(420, 14, "Noise", { b: 1 }));
    o.push(tx(160, 170, "message", { s: 12, c: "#3b627f" }), tx(320, 170, "modulated signal", { s: 12, c: "#3b627f" }), tx(480, 170, "received signal", { s: 12, c: "#3b627f" }), tx(640, 170, "message", { s: 12, c: "#3b627f" }));
    return wrap(820, 200, o);
  });
  add("feedback-system", "Negative feedback block diagram", "Control systems", "Closed-loop transfer function T(s) = G(s) / (1 + G(s)H(s)).", ["negative feedback", "closed loop", "closed-loop", "feedback system", "transfer function"], function () {
    var o = [];
    o.push(term(30, 100), tx(30, 80, "R(s)"), ln([[30, 100], [112, 100]]), arrowHead(112, 100, 1, 0, 10));
    o.push('<circle cx="130" cy="100" r="18" fill="#fff" stroke="' + S + '" stroke-width="' + W + '"/>', tx(110, 90, "+", { s: 15, b: 1 }), tx(146, 128, "\u2212", { s: 15, b: 1 }));
    o.push(ln([[148, 100], [230, 100]]), arrowHead(230, 100, 1, 0, 10), tx(190, 88, "E(s)", { s: 13 }), box(230, 70, 110, 60, "G(s)"));
    o.push(ln([[340, 100], [460, 100]]), arrowHead(460, 100, 1, 0, 10), term(460, 100), tx(470, 85, "C(s)", { a: "start" }), dot(400, 100));
    o.push(ln([[400, 100], [400, 200], [340, 200]]), box(230, 170, 110, 60, "H(s)"), ln([[230, 200], [130, 200], [130, 118]]), arrowHead(130, 118, 0, -1, 10));
    return wrap(540, 260, o);
  });
  add("adc-chain", "Analog-to-digital conversion chain", "Communications", "Anti-aliasing filter, sample-and-hold, quantizer and encoder.", ["analog to digital", "analog-to-digital", "adc", "sampling and quantization", "sampling theorem", "nyquist", "aliasing"], function () {
    var o = [], names = [["Anti-alias", "filter"], ["Sample", "and hold"], ["Quantizer"], ["Encoder"]], x = 60;
    o.push(term(20, 80), tx(20, 60, "x(t)"), ln([[20, 80], [x, 80]]), arrowHead(x, 80, 1, 0, 10));
    names.forEach(function (n, i) { o.push(box(x + i * 150, 50, 110, 60, n)); if (i < 3) o.push(ln([[x + i * 150 + 110, 80], [x + (i + 1) * 150, 80]]), arrowHead(x + (i + 1) * 150, 80, 1, 0, 10)); });
    o.push(ln([[x + 3 * 150 + 110, 80], [x + 3 * 150 + 160, 80]]), arrowHead(x + 3 * 150 + 160, 80, 1, 0, 10), tx(x + 3 * 150 + 168, 85, "101101\u2026", { a: "start", s: 13 }));
    o.push(ln([[x + 150 + 55, 150], [x + 150 + 55, 110]]), arrowHead(x + 150 + 55, 110, 0, -1, 10), tx(x + 150 + 55, 170, "f_s \u2265 2 f_max", { s: 13 }));
    return wrap(780, 200, o);
  });

  /* ---------- registry ---------- */
  var byId = {}; D.forEach(function (d) { byId[d.id] = d; });
  function svg(id, o) {
    var d = byId[id]; if (!d) return "";
    var m = d.make();
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + m.w + " " + m.h + '" role="img" aria-label="' + d.title + '" style="width:100%;height:auto;max-width:' + ((o && o.maxWidth) || m.w) + 'px;background:#fff">' + m.inner + "</svg>";
  }
  function find(text, max) {
    var t = String(text || "").toLowerCase(), hits = [];
    D.forEach(function (d) {
      var s = 0; d.kw.forEach(function (k) { if (t.indexOf(k) > -1) s += k.length; });
      if (t.indexOf(d.title.toLowerCase()) > -1) s += 20;
      if (s) hits.push([s, d.id]);
    });
    hits.sort(function (a, b) { return b[0] - a[0]; });
    return hits.slice(0, max || 3).map(function (h) { return h[1]; });
  }
  window.DevantraDiagrams = {
    list: D.map(function (d) { return { id: d.id, title: d.title, cat: d.cat, desc: d.desc }; }),
    get: function (id) { var d = byId[id]; return d ? { id: d.id, title: d.title, cat: d.cat, desc: d.desc } : null; },
    svg: svg, find: find
  };
})();
