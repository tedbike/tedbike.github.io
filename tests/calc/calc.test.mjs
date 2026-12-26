// 計算器單元測試：node --test tests/calc/calc.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const TB = require('../../assets/calc.js');
const base = { rider: 70, bike: 8, width: 28, rim: 21, hookless: false };
const T = (o) => TB.tire({ ...base, ...o });

/* ---------- 胎壓 ---------- */
test('胎壓：基準案例（70 kg＋8 kg、28c、內寬 21 mm、有勾）結果鎖定', () => {
  const r = T({});
  assert.equal(r.ok, true);
  assert.equal(Math.round(r.frontPsi), 63);
  assert.equal(Math.round(r.rearPsi), 67);
  assert.equal(r.actualWidth.toFixed(1), '28.8');
  assert.equal(r.systemKg, 78);
});
test('胎壓：單位換算', () => {
  assert.ok(Math.abs(TB.psiToBar(14.5038) - 1) < 1e-9);
  assert.ok(Math.abs(TB.barToPsi(5) - 72.519) < 1e-3);
  const r = T({});
  assert.ok(Math.abs(r.frontBar * 14.5038 - r.frontPsi) < 1e-9);
});
test('胎壓：對照參考數據點，誤差 0.5 psi 以內', () => {
  const pts = [
    [72.5, 7.6, 28, 21, false, 63.9, 68], [72.5, 7.6, 28, 21, true, 62.7, 66.7],
    [72.5, 7.6, 30, 22, false, 59.4, 63.2], [72.5, 7.6, 30, 22, true, 58.3, 62],
    [60, 6.8, 28, 21, true, 57.9, 61.6],
    [40, 6, 30, 22, false, 47.9, 51], [110, 10, 30, 22, false, 72.2, 76.8]];
  for (const [rider, bike, width, rim, tubeless, f, r] of pts) {
    const x = T({ rider, bike, width, rim, tubeless });
    assert.ok(Math.abs(x.frontPsi - f) <= 0.5 && Math.abs(x.rearPsi - r) <= 0.5, JSON.stringify({ rider, width, tubeless, f: x.frontPsi, r: x.rearPsi }));
  }
  assert.ok(T({ tubeless: true }).rearPsi < T({}).rearPsi);
});
test('胎壓：前輪約為後輪 0.94，後輪較高', () => {
  assert.equal(TB.TIRE.FRONT_RATIO, 0.94);
  const r = T({});
  assert.ok(r.rearPsi > r.frontPsi);
});
test('胎壓：體重越重越高、胎越寬越低、內寬越寬越低', () => {
  assert.ok(T({ rider: 90 }).rearPsi > T({ rider: 60 }).rearPsi);
  assert.ok(T({ width: 32 }).rearPsi < T({ width: 25 }).rearPsi);
  assert.ok(T({ rim: 25 }).rearPsi < T({ rim: 17 }).rearPsi);
});
test('胎壓：胎寬校正（內寬每 +1 mm，胎寬 +0.4 mm）', () => {
  assert.ok(Math.abs(T({ rim: 19 }).actualWidth - 28) < 1e-9);
  assert.ok(Math.abs(T({ rim: 24 }).actualWidth - 30) < 1e-9);
});
test('胎壓：無勾輪框不超過 5 bar（72.5 psi）', () => {
  const r = T({ rider: 120, bike: 9, width: 25, rim: 19, hookless: true });
  assert.ok(r.frontPsi <= TB.TIRE.HOOKLESS_MAX && r.rearPsi <= TB.TIRE.HOOKLESS_MAX);
  assert.ok(r.capped);
  assert.ok(r.notes.includes('cap_hookless'));
  assert.ok(r.notes.includes('hookless_narrow'));
  assert.equal(r.show.rearPsi, 72, '72.5 psi 不可四捨五入成 73');
  assert.equal(r.show.rearBar, '5.0');
});
test('胎壓：填入標示上限時不超過上限（bar／psi 皆可）', () => {
  const r = T({ rider: 110, maxPsi: 60 });
  assert.ok(r.rearPsi <= 60 && r.notes.includes('cap_label'));
  const b = T({ rider: 110, maxPsi: TB.barToPsi(4) });
  assert.ok(b.rearPsi <= TB.barToPsi(4) + 1e-9);
});
test('胎壓：全範圍掃描，任何組合都不超過安全上限', () => {
  let n = 0;
  for (const rider of [30, 45, 60, 75, 90, 105, 120, 135, 150])
    for (const bike of [4, 8, 14, 25])
      for (const width of TB.TIRE.LIMITS.widths)
        for (const rim of [13, 17, 21, 25, 30])
          for (const hookless of [false, true])
            for (const maxPsi of [null, 45, 72.5, 100]) {
              const r = TB.tire({ rider, bike, width, rim, hookless, maxPsi });
              assert.equal(r.ok, true);
              const cap = Math.min(hookless ? TB.TIRE.HOOKLESS_MAX : Infinity, maxPsi ?? Infinity);
              const top = Math.max(r.frontPsi, r.rearPsi);
              if (cap >= TB.TIRE.FLOOR) {
                assert.ok(top <= cap + 1e-9, `超過上限 ${JSON.stringify({ rider, bike, width, rim, hookless, maxPsi })}`);
                // 畫面顯示的整數 psi 與 0.1 bar 也不可高於上限
                assert.ok(Math.max(r.show.frontPsi, r.show.rearPsi) <= cap, `顯示 psi 超過上限 ${JSON.stringify({ rider, width, hookless, maxPsi })}`);
                assert.ok(Math.max(+r.show.frontBar, +r.show.rearBar) <= TB.psiToBar(cap) + 1e-9, '顯示 bar 超過上限');
              }
              assert.ok(Math.min(r.frontPsi, r.rearPsi) >= TB.TIRE.FLOOR - 1e-9);
              if (!hookless && maxPsi == null && top > 100) assert.ok(r.needCheck && r.notes.includes('check_label'));
              assert.ok(isFinite(r.frontBar) && isFinite(r.rearBar));
              n++;
            }
  assert.ok(n > 2000);
});
test('胎壓：最輕、最寬的輸入仍不低於 25 psi 顯示下限', () => {
  const r = T({ rider: 30, bike: 4, width: 35, rim: 30, tubeless: true });
  assert.ok(r.frontPsi >= TB.TIRE.FLOOR && !r.floored);
});
test('胎壓：輸入邊界值', () => {
  for (const [k, ok, bad] of [['rider', [30, 150], [29.9, 150.1]], ['bike', [4, 25], [3.9, 25.1]], ['rim', [13, 30], [12.9, 30.1]]]) {
    for (const v of ok) assert.equal(T({ [k]: v }).ok, true, `${k}=${v} 應有效`);
    for (const v of bad) { const r = T({ [k]: v }); assert.equal(r.ok, false); assert.ok(r.errors.includes(k)); }
  }
  for (const v of [NaN, null, undefined, '70', Infinity]) assert.equal(T({ rider: v }).ok, false);
  assert.equal(T({ width: 27 }).ok, false);
  assert.equal(T({ maxPsi: 28 }).ok, false);
  assert.equal(T({ maxPsi: 29 }).ok, true);
  assert.equal(T({ maxPsi: 221 }).ok, false);
});

test('胎壓：系統總重超出參考數據範圍（46～120 kg）時提醒，範圍內不提醒', () => {
  for (const [rider, bike, warn] of [[42, 4, false], [41.9, 4, true], [112, 8, false], [112.1, 8, true], [150, 25, true], [30, 4, true]])
    assert.equal(T({ rider, bike }).notes.includes('sys_range'), warn, `${rider}+${bike}`);
});

test('胎壓：外胎寬度與輪框內寬組合不常見時提醒，常見組合不提醒', () => {
  for (const [width, rim, warn] of [[25, 30, true], [28, 30, true], [35, 13, true], [28, 13, true], [25, 17, false], [25, 19, false], [28, 21, false], [28, 22, false], [30, 23, false], [30, 24, false], [32, 25, false], [35, 25, false], [28, 17, false]])
    assert.equal(T({ width, rim }).notes.includes('width_fit'), warn, `${width}c / ${rim}`);
  assert.equal(Math.round(T({ width: 25, rim: 30 }).rearPsi), 66, '提醒不改變計算結果');
});

/* ---------- 胎壓：適用範圍與原廠安全限制 ---------- */
const tirePage = () => readFileSync(new URL('../../calculators/tire-pressure/index.html', import.meta.url), 'utf8');
test('安全：無勾輪框填更高的標示上限，仍以 5 bar 為準；填更低則以標示為準', () => {
  const heavy = { rider: 130, bike: 10, width: 25, rim: 19, hookless: true };
  const hi = T({ ...heavy, maxPsi: 120 });
  assert.ok(Math.max(hi.frontPsi, hi.rearPsi) <= TB.TIRE.HOOKLESS_MAX && hi.notes.includes('cap_hookless'));
  const lo = T({ ...heavy, maxPsi: 60 });
  assert.ok(Math.max(lo.show.frontPsi, lo.show.rearPsi) <= 60 && lo.notes.includes('cap_label'));
});
test('安全：標示上限以 0.1 bar 逐級填入，顯示的 psi 與 bar 都不超過', () => {
  for (let b = 20; b <= 150; b++) for (const hookless of [false, true]) for (const tubeless of [false, true]) {
    const max = TB.barToPsi(b / 10), r = T({ rider: 150, bike: 25, width: 25, rim: 13, hookless, tubeless, maxPsi: max });
    const cap = Math.min(max, hookless ? TB.TIRE.HOOKLESS_MAX : Infinity);
    assert.ok(Math.max(r.show.frontPsi, r.show.rearPsi) <= cap, `${b / 10} bar → ${r.show.rearPsi} psi`);
    assert.ok(Math.max(+r.show.frontBar, +r.show.rearBar) <= TB.psiToBar(cap) + 1e-9, `${b / 10} bar → ${r.show.rearBar} bar`);
  }
});
test('安全：上限不影響未超過的結果，也不會把結果往上調', () => {
  const free = T({}), capped = T({ maxPsi: 100 });
  assert.equal(capped.rearPsi, free.rearPsi);
  assert.equal(capped.capped, false);
  for (const maxPsi of [40, 60, 90]) assert.ok(T({ rider: 110, maxPsi }).rearPsi <= T({ rider: 110 }).rearPsi);
});
test('範圍：系統總重剛好 46、120 kg（含小數相加）不誤報，超過 0.1 kg 就提醒', () => {
  for (let r = 300; r <= 1500; r++) for (const sys of [460, 1200]) {
    const b = sys - r;
    if (b < 40 || b > 250) continue;
    assert.ok(!T({ rider: r / 10, bike: b / 10 }).notes.includes('sys_range'), `${r / 10}+${b / 10}`);
  }
  assert.ok(T({ rider: 112.1, bike: 8 }).notes.includes('sys_range'));
  assert.ok(T({ rider: 41.9, bike: 4 }).notes.includes('sys_range'));
});
test('頁面：每一種安全提醒都有對應文字，不會顯示 undefined', () => {
  const codes = new Set();
  for (const rider of [30, 70, 150]) for (const bike of [4, 25]) for (const width of TB.TIRE.LIMITS.widths) for (const rim of [13, 21, 30])
    for (const hookless of [false, true]) for (const maxPsi of [null, 29, 60, 220]) T({ rider, bike, width, rim, hookless, maxPsi }).notes.forEach((n) => codes.add(n));
  const s = tirePage(), note = s.slice(s.indexOf('var NOTE={'), s.indexOf('function num('));
  assert.ok(codes.size >= 6);
  for (const c of codes) assert.ok(note.includes(`${c}:'`), `缺少 ${c} 的提醒文字`);
});
test('頁面：公開說明的適用範圍與限制，和計算核心一致', () => {
  const s = tirePage(), t = TB.TIRE, L = t.LIMITS;
  for (const x of [`${t.C0} ＋ ${t.C1} × 系統總重`, `<sup>${t.WW}</sup>`, `後輪 × ${t.FRONT_RATIO}`, `適用系統總重約 ${t.SYS_RANGE[0]}～${t.SYS_RANGE[1]} kg`,
    '最高胎壓為 5 bar（72.5 psi）', `低於 ${t.FLOOR} psi`, `超過 ${t.CHECK_ABOVE} psi`, '不得超過外胎側邊與輪框標示的最高胎壓', '兩者中較低', '700C（ETRTO 622）', '其他輪徑不適用'])
    assert.ok(s.includes(x), `頁面缺少：${x}`);
  for (const [id, r] of [['rw', L.rider], ['bw', L.bike], ['rim', L.rim]]) assert.match(s, new RegExp(`id="${id}"[^>]*min="${r[0]}" max="${r[1]}"`));
  assert.deepEqual([...s.matchAll(/<option value="(\d+)"/g)].map((m) => +m[1]), L.widths);
});

/* ---------- 尺寸推估 ---------- */
const F = (h, i) => TB.frame({ height: h, inseam: i });
const sizesOf = (r, id) => r.models.find((m) => m.id === id).sizes;
test('尺寸：基準案例（175 cm／82 cm）結果鎖定', () => {
  const r = F(175, 82);
  assert.deepEqual(sizesOf(r, 'y1rs'), ['M']);
  assert.deepEqual(sizesOf(r, 'v5rs'), ['485']);
  assert.deepEqual(sizesOf(r, 'evo'), ['52', '54']);
  assert.deepEqual(sizesOf(r, 'filante'), ['M']);
  assert.deepEqual(sizesOf(r, 'dogmaf'), ['53', '51.5']);
  assert.equal(r.saddleCm.toFixed(1), '72.4');
});
test('尺寸：原廠尺寸表與網站推估分開標示', () => {
  const r = F(175, 82), off = Object.fromEntries(r.models.map((m) => [m.id, m.official]));
  assert.deepEqual(off, { y1rs: true, v5rs: true, filante: false, dogmaf: false, evo: true });
  for (const m of r.models) assert.match(m.url, /^https:\/\//);
});
test('尺寸：Colnago 官方表每一列都對回原廠尺寸', () => {
  for (const id of ['v5rs', 'y1rs']) {
    const m = TB.FRAME.models.find((x) => x.id === id);
    for (const [h, i, s] of m.chart) assert.deepEqual(sizesOf(F(h, i), id), [s], `${id} ${h}/${i}`);
  }
});
test('尺寸：Cannondale 官方建議身高範圍內必含該尺寸', () => {
  const m = TB.FRAME.models.find((x) => x.id === 'evo');
  for (const [s, lo, hi] of m.range) for (const h of [lo, (lo + hi) / 2, hi]) if (h >= 145) assert.ok(sizesOf(F(h, h * 0.46), 'evo').includes(s), `${s} @ ${h}`);
});
test('尺寸：官方幾何資料完整（stack 隨尺寸遞增）', () => {
  for (const m of TB.FRAME.models.filter((x) => x.geo)) {
    // 依尺寸數值排序（JS 物件會把整數鍵排在前面）
    const order = Object.keys(m.geo).sort((a, b) => (isNaN(a) ? 'XS S M L XL XXL'.split(' ').indexOf(a) - 'XS S M L XL XXL'.split(' ').indexOf(b) : a - b));
    const st = order.map((k) => m.geo[k][0]);
    for (let k = 1; k < st.length; k++) assert.ok(st[k] > st[k - 1], `${m.id} stack`);
  }
});
test('尺寸：全範圍每個車款都有結果', () => {
  for (let h = 145; h <= 205; h += 0.5) {
    const r = F(h, Math.min(105, Math.max(60, h * 0.465)));
    assert.equal(r.ok, true);
    for (const m of r.models) // 身高剛好落在兩列中間、跨下長度又對到另一個尺寸時，最多列出 3 個
    assert.ok(m.sizes.length >= 1 && m.sizes.length <= 3, `${m.id} @ ${h}`);
  }
});
test('尺寸：輸入邊界值與提醒', () => {
  assert.equal(F(145, 70).ok, true); assert.equal(F(205, 95).ok, true);
  assert.deepEqual(F(144.9, 70).errors, ['height']); assert.deepEqual(F(205.1, 95).errors, ['height']);
  assert.equal(F(175, 60).ok, true); assert.equal(F(175, 105).ok, true);
  assert.deepEqual(F(175, 59.9).errors, ['inseam']); assert.deepEqual(F(175, 105.1).errors, ['inseam']);
  assert.equal(F(NaN, 80).ok, false); assert.equal(F(175, null).ok, false);
  assert.ok(F(150, 70).notes.includes('out_of_chart'));
  assert.ok(F(175, 95).notes.includes('ratio'));
  assert.deepEqual(F(175, 82).notes, []);
});

/* ---------- 頁面一致性 ---------- */
test('頁面：顯示的版本號與計算核心一致，且有免責與來源', () => {
  const tp = readFileSync(new URL('../../calculators/tire-pressure/index.html', import.meta.url), 'utf8');
  const fs = readFileSync(new URL('../../calculators/frame-size/index.html', import.meta.url), 'utf8');
  assert.ok(tp.includes(`公式版本 <span id="vt">${TB.VERSION.tire.formula}</span>`));
  assert.ok(tp.includes(`最後更新 ${TB.VERSION.tire.updated}`));
  assert.ok(fs.includes(`資料版本 <span id="vf">${TB.VERSION.frame.data}</span>`));
  assert.ok(fs.includes(`最後核對 ${TB.VERSION.frame.updated}`));
  for (const s of [tp, fs]) {
    assert.ok(s.includes('免責聲明'));
    assert.ok(s.includes('/assets/calc.js'));
    assert.ok(s.includes('"@type":"WebApplication"'));
    assert.ok(s.includes('page_location:location.origin+location.pathname'), 'GA 不可收到 # 後的數值');
    assert.ok(!/gtag\('event'[^)]*(rider|height|inseam|psi)/.test(s), '不得送出身體或胎壓數值');
  }
  for (const m of TB.FRAME.models) assert.ok(fs.includes(m.url), `頁面缺少 ${m.id} 的原廠連結`);
});
