/* TEDBIKE 專業計算器：計算核心（胎壓、尺寸推估）
 * 網頁與自動化測試（tests/calc/calc.test.mjs）共用同一份程式，改公式只改這裡。
 * 公式版本與資料版本：見 TB.VERSION。修改後必須同步更新版本號、頁面「最後更新」與 CLAUDE.md。
 * 不含任何追蹤或網路請求；使用者輸入的身體數據只在瀏覽器內計算。
 */
(function (root) {
  'use strict';
  var TB = {};
  TB.VERSION = {
    tire: { formula: 'v2.1', updated: '2026-12-11' },
    frame: { data: '2026.12', updated: '2026-12-11' }
  };

  /* ---------- 胎壓 ---------- */
  var PSI_PER_BAR = 14.5038, LB_PER_KG = 2.20462;
  TB.TIRE = {
    /* 以 7 組公路車參考胎壓數據（乾地、一般胎體、700c、有鉤框）最小平方回歸：
     * 後輪 psi ＝ (C0 ＋ C1 × 系統總重 kg) × (實際胎寬 mm ÷ 30)^−WW；前輪 ＝ 後輪 × FRONT_RATIO；無內胎 ×TUBELESS
     * 對照點（系統重 kg／標示胎寬／內寬／內胎 → 參考值 前／後）：80.1/28/21 有 63.9/68、無 62.7/66.7；
     * 80.1/30/22 有 59.4/63.2、無 58.3/62；66.8/28/21 無 57.9/61.6；46/30/22 有 47.9/51；120/30/22 有 72.2/76.8 */
    C0: 36.33, C1: 0.3624, WW: 0.9288,
    FRONT_RATIO: 0.94,       // 各組前／後比皆約 0.94
    TUBELESS: 0.982,         // 無內胎比有內胎低約 1.8%
    BASE_RIM: 19,            // 標示胎寬的基準輪框內寬（mm）
    RIM_GAIN: 0.4,           // 內寬每 +1 mm，實際胎寬約 +0.4 mm
    HOOKLESS_MAX: 5 * PSI_PER_BAR, // ETRTO／ISO：無勾輪框最高 5 bar（約 72.5 psi）
    FLOOR: 25,               // 顯示下限（psi）
    CHECK_ABOVE: 100,        // 有勾輪框未填上限時，超過此值要求先核對標示
    SYS_RANGE: [46, 120],    // 參考數據涵蓋的系統總重（kg）；超出屬外插，結果頁要提醒
    FIT_RATIO: [1.25, 2.1],  // 外胎標示寬／輪框內寬的常見範圍
    LIMITS: { rider: [30, 150], bike: [4, 25], rim: [13, 30], widths: [25, 26, 28, 30, 32, 35], max: [29, 220] }
  };
  TB.psiToBar = function (p) { return p / PSI_PER_BAR; };
  TB.barToPsi = function (b) { return b * PSI_PER_BAR; };

  /* 後輪參考胎壓（有內胎）：參考數據回歸 */
  TB.rearPsi = function (sysKg, widthMm) {
    var T = TB.TIRE;
    return (T.C0 + T.C1 * sysKg) * Math.pow(widthMm / 30, -T.WW);
  };

  /* 輸入：{rider, bike, width, rim, hookless, tubeless(選填), maxPsi(選填，外胎／輪框標示上限中較低者)} */
  TB.tire = function (i) {
    var T = TB.TIRE, L = T.LIMITS, err = [];
    var num = function (v) { return typeof v === 'number' && isFinite(v); };
    if (!num(i.rider) || i.rider < L.rider[0] || i.rider > L.rider[1]) err.push('rider');
    if (!num(i.bike) || i.bike < L.bike[0] || i.bike > L.bike[1]) err.push('bike');
    if (!num(i.rim) || i.rim < L.rim[0] || i.rim > L.rim[1]) err.push('rim');
    if (L.widths.indexOf(i.width) < 0) err.push('width');
    if (i.maxPsi != null && (!num(i.maxPsi) || i.maxPsi < L.max[0] || i.maxPsi > L.max[1])) err.push('maxPsi');
    if (err.length) return { ok: false, errors: err };

    var sys = i.rider + i.bike, aw = i.width + T.RIM_GAIN * (i.rim - T.BASE_RIM);
    var r = TB.rearPsi(sys, aw) * (i.tubeless ? T.TUBELESS : 1), f = r * T.FRONT_RATIO, notes = [], cap = Infinity, capBy = '';
    if (i.hookless) { cap = T.HOOKLESS_MAX; capBy = 'hookless'; }
    if (i.maxPsi != null && i.maxPsi < cap) { cap = i.maxPsi; capBy = 'label'; }
    var capped = false;
    if (f > cap || r > cap) { capped = true; f = Math.min(f, cap); r = Math.min(r, cap); notes.push(capBy === 'hookless' ? 'cap_hookless' : 'cap_label'); }
    var floored = false;
    if (f < T.FLOOR || r < T.FLOOR) { floored = true; f = Math.max(f, T.FLOOR); r = Math.max(r, T.FLOOR); notes.push('floor'); }
    if (floored && cap < T.FLOOR) notes.push('label_below_floor');
    if (sys < T.SYS_RANGE[0] || sys > T.SYS_RANGE[1]) notes.push('sys_range');
    if (i.hookless && i.width < 28) notes.push('hookless_narrow');
    /* 外胎標示寬 ÷ 輪框內寬 低於 1.25 或高於 2.1：組合少見，提醒核對原廠相容表（只提醒，不影響計算） */
    if (i.width / i.rim < T.FIT_RATIO[0] || i.width / i.rim > T.FIT_RATIO[1]) notes.push('width_fit');
    var needCheck = !i.hookless && i.maxPsi == null && Math.max(f, r) > T.CHECK_ABOVE;
    if (needCheck) notes.push('check_label');
    /* 顯示值：四捨五入後若超過上限，改為無條件捨去，確保畫面上的數字不會高於上限 */
    var showPsi = function (v) { var n = Math.round(v); return n > cap ? Math.floor(cap) : n; };
    var showBar = function (v) { var n = Math.round(TB.psiToBar(v) * 10) / 10; var c = TB.psiToBar(cap); return n > c + 1e-9 ? Math.floor(c * 10) / 10 : n; };
    return {
      ok: true, frontPsi: f, rearPsi: r, frontBar: TB.psiToBar(f), rearBar: TB.psiToBar(r),
      show: { frontPsi: showPsi(f), rearPsi: showPsi(r), frontBar: showBar(f).toFixed(1), rearBar: showBar(r).toFixed(1) },
      actualWidth: aw, systemKg: sys, capped: capped, floored: floored, needCheck: needCheck, notes: notes
    };
  };

  /* ---------- 尺寸推估 ---------- */
  /* source：chart＝原廠身高／跨下長度尺寸表；range＝原廠建議身高；geo＝原廠未公布身高表，由網站以 stack／reach 推估 */
  var CT = [[155,68,'420'],[158,70,'420'],[161,72,'420'],[164,73,'455'],[167,75,'455'],[170,77,'455'],[172,79,'485'],[174,81,'485'],[176,83,'485'],[178,85,'510'],[180,86,'510'],[182,87,'530'],[184,88,'530'],[186,89,'530'],[188,90,'550'],[190,91,'550'],[192,92,'570'],[194,93,'570'],[196,94,'570']];
  var YS = ['XS','XS','XS','S','S','S','M','M','M','L','L','L','L','XL','XL','XL','XL','XL','XL'];
  TB.FRAME = {
    models: [
      { id: 'y1rs', brand: 'Colnago', name: 'Colnago Y1Rs', year: '2026', type: 'chart', chart: CT.map(function (r, k) { return [r[0], r[1], YS[k]]; }),
        geo: { XS: [495, 368], S: [520, 377], M: [540, 386], L: [565, 395], XL: [590, 404] },
        src: 'Colnago 官方尺寸表', url: 'https://www.colnago.com/en-ae/size-guide' },
      { id: 'v5rs', brand: 'Colnago', name: 'Colnago V5Rs／C72', year: '2026', type: 'chart', chart: CT,
        src: 'Colnago 官方尺寸表（V5Rs、C72 Road 共用）', url: 'https://www.colnago.com/en-ae/size-guide' },
      { id: 'filante', brand: 'Wilier', name: 'Wilier Filante SLR ID2', year: '2026', type: 'geo',
        geo: { XS: [505, 373.5], S: [523, 380], M: [541, 386.5], L: [559, 393], XL: [577, 400], XXL: [595, 408] },
        src: 'Wilier 官方幾何表', url: 'https://usa.wilier.com/products/filante-slr-id2/' },
      { id: 'dogmaf', brand: 'Pinarello', name: 'Pinarello Dogma F', year: '2026', type: 'geo',
        geo: { '43': [502, 351.5], '46.5': [517.3, 365.4], '50': [525.2, 372.2], '51.5': [532.1, 378.2], '53': [542.4, 383.3], '54': [551, 385.3], '55': [561.5, 389.2], '56': [570.1, 390.8], '57.5': [584.8, 396.7], '59.5': [613.2, 393.4], '62': [651.6, 410] },
        src: 'Pinarello 官方幾何表', url: 'https://pinarello.com/europe/en/bikes/road/competition/new-dogma-f' },
      { id: 'evo', brand: 'Cannondale', name: 'Cannondale SuperSix EVO（Gen 5）', year: '2026', type: 'range',
        range: [['44', 144, 154], ['48', 152, 162], ['50', 157, 167], ['52', 165, 175], ['54', 170, 180], ['56', 177, 185], ['58', 182, 193], ['61', 190, 200]],
        geo: { '44': [495, 373], '48': [508, 376], '50': [520, 379], '52': [532, 383], '54': [545, 387], '56': [565, 393], '58': [585, 398], '61': [615, 406] },
        src: 'Cannondale 官方建議身高', url: 'https://www.cannondale.com/en/bikes/road/race/supersix-evo/supersix-evo-lab71-frameset' }
    ],
    LIMITS: { height: [145, 205], inseam: [60, 105] },
    SADDLE: 0.883,           // LeMond：座墊高度＝跨下長度 × 0.883（五通中心至座墊頂）
    CHART_H: [155, 196], CHART_I: [68, 94]
  };
  function byId(id) { return TB.FRAME.models.filter(function (m) { return m.id === id; })[0]; }
  function uniq(a) { return a.filter(function (x, k) { return a.indexOf(x) === k; }); }
  function clamp(v, r) { return Math.min(Math.max(v, r[0]), r[1]); }
  /* 表格中最接近的列；距離相同時全部列出 */
  TB.nearest = function (chart, col, v) {
    var best = 1e9, out = [];
    chart.forEach(function (r) {
      var d = Math.abs(r[col] - v);
      if (d < best - 1e-9) { best = d; out = [r[2]]; } else if (Math.abs(d - best) < 1e-9 && out.indexOf(r[2]) < 0) out.push(r[2]);
    });
    return out;
  };
  /* 同身高在 Cannondale、Colnago Y1Rs 原廠建議尺寸的 stack／reach 平均，作為推估目標 */
  TB.target = function (h) {
    var c = byId('evo'), y = byId('y1rs'), pts = [];
    c.range.forEach(function (r) { if (h >= r[1] && h <= r[2]) pts.push(c.geo[r[0]]); });
    if (!pts.length) {
      var r = c.range.reduce(function (p, q) { return Math.abs((q[1] + q[2]) / 2 - h) < Math.abs((p[1] + p[2]) / 2 - h) ? q : p; });
      pts.push(c.geo[r[0]]);
    }
    TB.nearest(y.chart, 0, clamp(h, TB.FRAME.CHART_H)).forEach(function (s) { pts.push(y.geo[s]); });
    var a = [0, 0];
    pts.forEach(function (g) { a[0] += g[0] / pts.length; a[1] += g[1] / pts.length; });
    return a;
  };

  TB.frame = function (i) {
    var F = TB.FRAME, L = F.LIMITS, err = [];
    var num = function (v) { return typeof v === 'number' && isFinite(v); };
    if (!num(i.height) || i.height < L.height[0] || i.height > L.height[1]) err.push('height');
    if (!num(i.inseam) || i.inseam < L.inseam[0] || i.inseam > L.inseam[1]) err.push('inseam');
    if (err.length) return { ok: false, errors: err };
    var h = i.height, ins = i.inseam, ratio = ins / h * 100, notes = [];
    if (ratio < 42 || ratio > 50) notes.push('ratio');
    if (h < F.CHART_H[0] || h > F.CHART_H[1]) notes.push('out_of_chart');
    var T = TB.target(h), out = [];
    F.models.forEach(function (m) {
      var sizes = [], basis = '', official = m.type !== 'geo';
      if (m.type === 'chart') {
        var a = TB.nearest(m.chart, 0, clamp(h, F.CHART_H)), b = TB.nearest(m.chart, 1, clamp(ins, F.CHART_I));
        sizes = uniq(a.concat(b));
        basis = m.src + '：身高對應 ' + a.join('／') + (b.join() !== a.join() ? '，跨下長度對應 ' + b.join('／') : '，跨下長度對應相同尺寸');
      } else if (m.type === 'range') {
        m.range.forEach(function (r) { if (h >= r[1] && h <= r[2]) sizes.push(r[0]); });
        if (!sizes.length) {
          var r = m.range.reduce(function (p, c) { return Math.abs((c[1] + c[2]) / 2 - h) < Math.abs((p[1] + p[2]) / 2 - h) ? c : p; });
          sizes = [r[0]];
        }
        basis = m.src + '：' + sizes.map(function (s) { var r = m.range.filter(function (x) { return x[0] === s; })[0]; return s + ' 號建議 ' + r[1] + '～' + r[2] + ' cm'; }).join('、');
      } else {
        var ks = Object.keys(m.geo).map(function (k) { var g = m.geo[k]; return [k, Math.sqrt(Math.pow(g[0] - T[0], 2) + Math.pow((g[1] - T[1]) * 0.5, 2))]; })
          .sort(function (x, y) { return x[1] - y[1]; });
        sizes = [ks[0][0]];
        if (ks[1][1] - ks[0][1] < 6) sizes.push(ks[1][0]);
        basis = m.src + '對照（官方未公布身高表）：' + sizes.map(function (s) { return s + ' 號 stack ' + m.geo[s][0] + '／reach ' + m.geo[s][1]; }).join('、');
      }
      out.push({ id: m.id, brand: m.brand, name: m.name, sizes: sizes, official: official, basis: basis, src: m.src, url: m.url });
    });
    return { ok: true, saddleCm: ins * F.SADDLE, ratio: ratio, target: T, models: out, notes: notes };
  };

  if (typeof module === 'object' && module.exports) module.exports = TB; else root.TB = TB;
})(typeof self !== 'undefined' ? self : this);
