export default function render({ parentElement, data: d, setStateValue }) {
  const root = parentElement.querySelector("#desk");
  const places = [
    ["Wall Street", -74.0113, 40.7074],
    ["Grand Central", -73.9772, 40.7527],
    ["Times Square", -73.9855, 40.758],
    ["JFK Airport", -73.7781, 40.6413],
    ["Brooklyn", -73.9903, 40.6928],
    ["LaGuardia", -73.874, 40.7769],
    ["SoHo", -74.003, 40.7233],
    ["Upper East Side", -73.9566, 40.7736],
    ["Central Park", -73.9819, 40.7681],
    ["Williamsburg", -73.9571, 40.7178],
  ];
  const initial = () => ({
    view: "trip",
    lang: "en",
    hour: 10,
    edit: 0,
    zoom: 1,
    part: 0,
    band: 0,
    metric: 0,
    model: 0,
    scale: 2,
    mode: 0,
    fold: 0,
  });
  const s = (root.deskState ??= {
    ...initial(),
    view: d.activeView,
    lang: d.language,
  });
  const views = ["trip", "density", "explorer", "models", "audit", "error"];
  const tr = (a, b) => (s.lang === "en" ? a : b);
  const usd = (n) => "$" + n.toFixed(2),
    sign = (n) => (n < 0 ? "−" : "+") + usd(Math.abs(n)),
    clock = (h) => String(h).padStart(2, "0") + ":00";
  const num = (x) => x.toLocaleString("en-US");
  const p = d.profile,
    r = d.report,
    trip = d.trip,
    c = trip.coords;
  const btn = (key, t, active, cls = "") =>
    `<button class="${cls}" data-k="${key}" ${active === undefined ? "" : `aria-pressed="${active}"`}>${t}</button>`;
  const group = (key, labels, active) =>
    `<div class="segment">${labels.map((t, i) => btn(key + i, t, i === active)).join("")}</div>`;
  const title = (a, b) =>
    `<div class="intro"><div class="row"><h1>${a}</h1>${btn("reset", tr("Reset", "Atur ulang"), undefined, "link")}</div><p>${b}</p></div>`;
  const stats = (rows) =>
    `<div class="stats">${rows.map(([k, v]) => `<div><small>${k}</small><b class="metric">${v}</b></div>`).join("")}</div>`;
  const bars = (key, rows, active, fmt = usd) => {
    const max = Math.max(...rows.map((e) => Math.abs(e[1])), 0.001);
    return `<div class="chart">${rows.map(([name, x], i) => btn(key + i, `<span>${name}</span><span class="track"><i style="width:${(Math.abs(x) / max) * 100}%"></i></span><span>${fmt(x)}</span>`, i === active, "bar")).join("")}</div>`;
  };
  const explain = (msg) =>
    `<div class="insight" aria-live="polite">${msg}</div>`;
  const header =
    () => `<header><div class="brand"><svg viewBox="0 0 40 40" aria-hidden="true"><rect width="40" height="40" rx="10" fill="#ffca38"/><path fill="#101b28" d="M6 13h7v7H6zM20 13h7v7h-7zM13 20h7v7h-7zM27 20h7v7h-7z"/></svg>NYC Fare Lab</div>
<div class="nav">${views.map((k, i) => btn(k, [tr("Simulator", "Simulasi"), tr("3D pickups", "Peta 3D"), tr("Explorer", "Eksplorasi"), tr("Models", "Model"), tr("Audit", "Audit"), tr("Errors", "Galat")][i], s.view === k)).join("")}</div>${group("lang", ["EN", "ID"], s.lang === "en" ? 0 : 1)}</header>`;
  const point = (i) => c.slice(i * 2, i * 2 + 2);
  const place = (i) =>
    places.findIndex((t) => t[1] === c[i * 2] && t[2] === c[i * 2 + 1]);
  const mapName = (i) =>
    place(i) < 0
      ? point(i)
          .map((x) => x.toFixed(4))
          .join(", ")
      : places[place(i)][0];
  const placeSelect = (i) =>
    `<label>${i ? tr("B · Drop-off", "B · Tujuan") : tr("A · Pickup", "A · Jemput")}<select data-input="place${i}">${place(i) < 0 ? `<option value="-1">${mapName(i)}</option>` : ""}${places.map(([n], k) => `<option value="${k}" ${k === place(i) ? "selected" : ""}>${n}</option>`).join("")}</select></label>`;
  const sel = (id, name, n, start, value, fn) =>
    `<label>${name}<select data-input="${id}">${Array.from({ length: n }, (_, i) => `<option value="${i + start}" ${i + start === value ? "selected" : ""}>${fn(i + start)}</option>`).join("")}</select></label>`;
  function simulator() {
    const h = s.hour,
      prices = p.prices,
      low = Math.min(...prices),
      high = Math.max(...prices),
      current = prices[h],
      minHour = prices.indexOf(low);
    const valid = p.mi >= 0.05 && current >= 2.5 && current <= 250;
    const dist = p.mi.toFixed(2) + " mi";
    const factors = [
      tr("Trip geometry", "Jarak & arah"),
      tr("Location", "Lokasi"),
      tr("Airports", "Bandara"),
      tr("Date & tariff era", "Tanggal & era tarif"),
      tr("Time & weekday", "Jam & hari"),
      tr("Passengers", "Penumpang"),
    ]
      .map((name, i) => [name, p.shap[h][i + 1]])
      .sort((a, b) => Math.abs(b[1]) - Math.abs(a[1]));
    const f = factors[s.part];
    const history = d.errors.filter(
      ([mi, hr, airport]) =>
        Boolean(airport) === p.airport && Math.abs(mi - p.mi) <= 0.5,
    );
    const delta = history
      .map((x) => Math.abs(x[4] - x[3]))
      .sort((a, b) => a - b);
    return (
      title(
        tr("Trip simulator", "Simulasi perjalanan"),
        tr(
          "Choose two points on the map or use the stops below. Historical USD fares, 2009–2015.",
          "Pilih dua titik di peta atau gunakan daftar lokasi. Tarif historis dalam USD, 2009–2015.",
        ),
      ) +
      `
 <section class="grid"><div class="panel mapPanel"><div class="map">
 <svg id="geo" role="img" aria-label="${mapName(0)} → ${mapName(1)}"></svg>
 <div class="pair">${btn("edit0", tr("A  Pickup", "A  Jemput"), s.edit === 0)}${btn("edit1", tr("B  Drop-off", "B  Tujuan"), s.edit === 1)}</div>
 <div class="zoom"><button data-k="in" aria-label="Zoom in">+</button><button data-k="out" aria-label="Zoom out">−</button></div>
 <div class="loc">${dist} · ${tr("Straight line", "Garis lurus")} · NYC DCP</div></div>
 <div class="ride"><div class="endpoints">${placeSelect(0)}<button aria-label="${tr("Swap stops", "Tukar lokasi")}" data-k="swap">⇄</button>${placeSelect(1)}</div>
 <div class="inputs"><label>${tr("Trip date", "Tanggal")}<input type="date" data-input="day" min="2009-01-01" max="2015-06-30" value="${trip.day}"></label>${sel("hour", tr("Time · UTC", "Jam · UTC"), 24, 0, h, clock)}${sel("pax", tr("Riders", "Orang"), 6, 1, trip.pax, String)}</div></div></div>
 <aside class="panel"><div class="row"><h2>${tr("Estimated fare", "Estimasi tarif")}</h2><span class="badge">XGBoost · v3</span></div>
 ${
   valid
     ? `<div aria-live="polite" class="fare gold">${usd(current)}</div><p>${clock(h)} UTC · ${dist} · ${trip.pax} ${tr(trip.pax === 1 ? "rider" : "riders", "orang")}</p>
 ${p.rare || p.airport ? `<div class="warn">${tr("Limited support for long or airport trips.", "Contoh rute jauh atau bandara terbatas.")}</div>` : ""}
 <div class="rule"></div><h2>${tr("When is the estimate lowest?", "Jam berapa estimasinya terendah?")}</h2>
 <div class="hist">${prices.map((v, i) => `<button data-k="hour${i}" aria-pressed="${i === h}" aria-label="${clock(i)} ${usd(v)}" title="${clock(i)} · ${usd(v)}"><span style="height:${(100 * v) / high}%"></span></button>`).join("")}</div><div class="ticks"><span>00</span><span>06</span><span>12</span><span>18</span><span>23</span></div>
 ${explain(`<strong>${clock(minHour)} · ${usd(low)}</strong> ${tr(`is a daily low. The estimate at ${clock(h)} is ${usd(current - low)} above it.`, `adalah salah satu titik terendah. Estimasi pukul ${clock(h)} berselisih ${usd(current - low)}.`)}`)}
 <div class="rule"></div><small>${tr("Choose an hour to compare. Times follow the dataset clock. This model has no live traffic or road routing.", "Klik jam untuk membandingkan. Jam mengikuti data. Model tidak memakai lalu lintas aktual atau rute jalan.")}</small>`
     : `<div class="warn">${tr("Choose distinct stops at least 0.05 mi apart and within the historical fare range.", "Pilih lokasi berbeda minimal 0,05 mil dengan tarif dalam rentang historis.")}</div>`
 }</aside></section>
 ${
   valid
     ? `<section class="grid below"><div class="panel"><div class="row"><h2>${tr("What moved the estimate?", "Apa yang mengubah estimasi?")}</h2><small>TreeSHAP · USD</small></div>${bars("part", factors, s.part, sign)}
 ${explain(tr(`${f[0]} contributes ${sign(f[1])} relative to a ${usd(p.shap[h][0])} model base. Bars show magnitude. These are model associations, not causal effects.`, `${f[0]} menyumbang ${sign(f[1])} dari nilai dasar ${usd(p.shap[h][0])}. Panjang batang menunjukkan besarnya kontribusi. Ini bukan efek kausal.`))}</div>
 <div class="panel"><h2>${tr("How far off could it be?", "Seberapa besar galatnya?")}</h2>
 ${stats([
   [tr("2015 trips", "Trip 2015"), num(delta.length)],
   [
     "MAE",
     delta.length >= 20
       ? usd(delta.reduce((a, b) => a + b, 0) / delta.length)
       : "—",
   ],
   [
     "P90",
     delta.length >= 20 ? usd(delta[Math.ceil(0.9 * delta.length) - 1]) : "—",
   ],
 ])}
 ${explain(tr("2015 trips within half a mile of this straight-line distance and with the same airport flag. P90 is the 90th percentile of absolute error, not a personal prediction interval.", "Trip 2015 dengan selisih jarak maksimal 0,5 mil dan status bandara yang sama. P90 adalah persentil ke-90 galat absolut, bukan interval prediksi individu."))}
 ${delta.length < 20 ? `<p class="warn">${tr("Fewer than 20 trips. Error statistics hidden.", "Kurang dari 20 trip. Statistik galat disembunyikan.")}</p>` : ""}<div class="rule"></div>${btn("error", tr("Inspect all errors →", "Lihat semua galat →"))}</div></section>`
     : ""
 }`
    );
  }
  function errors() {
    const bins = [
      tr("All trips", "Semua trip"),
      "< 1 mi",
      "1 – <2 mi",
      "2 – <4 mi",
      "4 – <8 mi",
      "8+ mi",
      tr("Airports", "Bandara"),
    ];
    const sets = bins.map((_, i) =>
      d.errors.filter(
        ([mi, h, a]) =>
          [
            true,
            mi < 1,
            mi >= 1 && mi < 2,
            mi >= 2 && mi < 4,
            mi >= 4 && mi < 8,
            mi >= 8,
            a === 1,
          ][i],
      ),
    );
    const avg = (arr) => arr.reduce((a, b) => a + b, 0) / arr.length;
    const scores = sets.map((rows) =>
      [4, 5].map((i) => {
        const diff = rows.map((x) => x[i] - x[3]);
        return [
          avg(diff.map(Math.abs)),
          Math.sqrt(avg(diff.map((v) => v ** 2))),
          avg(diff),
        ];
      }),
    );
    const rows = sets[s.band],
      v = scores[s.band],
      delta = v[0][s.mode] - v[1][s.mode];
    const bucket = [0, 1, 2, 5, 10, Infinity];
    const count = bucket
      .slice(0, -1)
      .map((start, i) => [
        i === 4 ? "$10+" : `$${start} – <$${bucket[i + 1]}`,
        rows.filter(
          (x) =>
            Math.abs(x[4] - x[3]) >= start &&
            Math.abs(x[4] - x[3]) < bucket[i + 1],
        ).length,
      ]);
    const top = rows
      .slice()
      .sort((a, b) => Math.abs(b[4] - b[3]) - Math.abs(a[4] - a[3]))[0];
    return (
      title(
        tr("Where does the meter miss?", "Di mana model meleset?"),
        tr(
          "January–June 2015 · Choose a distance band. Airport trips also appear in the distance bands.",
          "Januari–Juni 2015 · Pilih kelompok jarak. Trip bandara juga termasuk dalam kelompok jarak.",
        ),
      ) +
      `
 <section class="grid"><div class="panel"><div class="row"><h2>${tr("Error by trip length", "Galat menurut jarak")}</h2>${group("mode", ["MAE", "RMSE"], s.mode)}</div>
 ${bars(
   "band",
   bins.map((name, i) => [name, scores[i][0][s.mode]]),
   s.band,
 )}
 ${explain(`${bins[s.band]} · ${num(rows.length)} ${tr("trips", "trip")}. ${["MAE", "RMSE"][s.mode]} ${usd(v[0][s.mode])} vs ${usd(v[1][s.mode])} (${tr("local reference", "acuan lokal")}). Δ ${sign(delta)}. ${tr("Lower is better.", "Lebih rendah lebih baik.")}`)}
 <div class="rule"></div><small>${tr("MAE averages absolute misses. RMSE penalizes large misses more. The reference is the 40-feature CPU reproduction.", "MAE merata-ratakan galat absolut. RMSE memberi bobot lebih besar pada galat besar. Acuan menggunakan 40 fitur di CPU.")}</small></div>
 <div class="panel"><h2>${tr("Absolute error", "Galat absolut")} · ${bins[s.band]}</h2>${bars("bucket", count, s.bucket || 0, num)}
 ${explain(`${count[s.bucket || 0][0]} · <strong>${((100 * count[s.bucket || 0][1]) / rows.length).toFixed(1)}%</strong> ${tr("of selected trips", "dari trip terpilih")}. ${tr("Mean signed error", "Rata-rata prediksi dikurangi aktual")} ${sign(v[0][2])}.`)}
 <div class="rule"></div><h2>${tr("Largest miss", "Galat terbesar")}</h2>${stats(
   [
     [tr("Distance", "Jarak"), top[0].toFixed(1) + " mi"],
     [tr("Actual", "Aktual"), usd(top[3])],
     [tr("Estimate", "Estimasi"), usd(top[4])],
   ],
 )}
 <small>${tr("One extreme example. Its cause is unknown.", "Satu contoh ekstrem. Penyebabnya tidak diketahui.")}</small></div></section>`
    );
  }
  function models() {
    const fmt = (x) => (s.metric === 2 ? x.toFixed(4) : "$" + x.toFixed(4));
    const key = ["rmse", "mae", "r2"][s.metric];
    const live = [
      ["Grid XGB · v3", r.holdout[key]],
      ["CPU · 40", r.reference[key]],
      ...d.chronological.map((x) => [x[0], x[1 + s.metric]]),
    ];
    const bench = d.bench.map((x) => [x[0], x[1 + s.metric]]);
    const rows = s.fold ? bench : live;
    const [name, val] = rows[s.model];
    const best = (s.metric === 2 ? Math.max : Math.min)(
      ...rows.map((x) => x[1]),
    );
    const ci = r.delta95[key];
    const sc = d.scale[s.scale];
    const valrows = Object.entries(r.folds).sort(
      (a, b) => a[1].mean_rmse - b[1].mean_rmse,
    );
    const fold = valrows[s.candidate || 0];
    return (
      title(
        tr("Model laboratory", "Laboratorium model"),
        tr(
          "Compare models within one split. Changing the split changes the trips and the training period.",
          "Bandingkan model pada satu pembagian data. Tiap pembagian memakai perjalanan dan periode pelatihan berbeda.",
        ),
      ) +
      `
 <section class="grid"><div class="panel"><div class="row">${group("fold", ["2015 · 3,382", tr("Random", "Acak") + " · 7,174"], s.fold)}${group("metric", ["RMSE", "MAE", "R²"], s.metric)}</div>
 ${bars("model", rows, s.model, fmt)}${explain(`<strong>${name} · ${fmt(val)}</strong> · ${s.metric === 2 ? tr("Higher is better", "Lebih tinggi lebih baik") : tr("Lower is better", "Lebih rendah lebih baik")}. ${tr("Best in this split", "Terbaik di kelompok ini")} ${fmt(best)}.`)}
 <div class="rule"></div><small>${s.fold ? tr("Archived PySpark results. Grid XGB has no score on this random holdout.", "Hasil arsip PySpark. Grid XGB tidak dinilai pada sampel acak ini.") : tr("Both CPU models trained on 45,393 trips through 2014. Spark figures are notebook exports on the same date window.", "Kedua model CPU dilatih pada 45.393 trip hingga 2014. Angka Spark dari notebook untuk periode yang sama.")}</small></div>
 <div class="panel"><h2>${tr("Grid XGB vs CPU · 40", "Grid XGB vs CPU · 40")}</h2><p>${tr("Paired comparison · 2015 only", "Perbandingan berpasangan · hanya 2015")}</p>
 ${stats([
   ["Δ RMSE", sign(r.holdout.rmse - r.reference.rmse)],
   ["Δ MAE", sign(r.holdout.mae - r.reference.mae)],
   ["Δ R²", (r.holdout.r2 - r.reference.r2).toFixed(4)],
 ])}
 ${ci ? explain(`${key.toUpperCase()} · 95% ${tr("bootstrap interval", "interval bootstrap")} <strong>${sign(ci[0])} … ${sign(ci[1])}</strong>. ${ci[0] <= 0 && ci[1] >= 0 ? tr("Includes zero. A reduction is uncertain.", "Mencakup nol. Penurunan belum pasti.") : tr("Excludes zero on this sample.", "Tidak mencakup nol pada sampel ini.")}`) : explain(tr("R² is the proportion of variance explained relative to predicting the test mean.", "R² mengukur variasi yang dijelaskan relatif terhadap rata-rata data uji."))}
 <div class="rule"></div><small>${tr("2,000 paired bootstrap samples of trips. No adjustment for temporal dependence or refitting. The 2015 check was reported before this project, so it is not a blind test.", "2.000 sampel bootstrap berpasangan tanpa koreksi waktu atau pelatihan ulang. Hasil 2015 sebelumnya sudah dilaporkan sehingga ini bukan uji buta.")}</small></div></section>
 <section class="grid below"><div class="panel"><h2>${tr("How we picked the model", "Pemilihan model")}</h2><p>${tr("Mean RMSE across two forward validation folds", "Rerata RMSE pada dua validasi berurutan")}</p>
 ${bars(
   "candidate",
   valrows.map(([n, z]) => [n, z.mean_rmse]),
   s.candidate || 0,
   (x) => "$" + x.toFixed(3),
 )}
 ${explain(`${fold[0]} · 2013 ${usd(fold[1].folds[0].rmse)} · 2014 ${usd(fold[1].folds[1].rmse)}. ${tr("Lowest mean", "Rerata terendah")} <strong>${r.selected}</strong>.`)}</div>
 <div class="panel"><h2>${tr("Spark scaling", "Skala Spark")}</h2><p>${tr("Random holdout RMSE by training fraction", "RMSE uji acak berdasarkan porsi pelatihan")}</p>
 ${bars(
   "scale",
   d.scale.map((row) => [row[0], row[3]]),
   s.scale,
 )}
 ${explain(`${num(sc[1])} ${tr("training rows", "baris latih")} · ${sc[2].toFixed(2)} s · MAE ${usd(sc[4])}. ${tr("One recorded run per size. Runtime depends on the machine and cache.", "Satu eksekusi per ukuran. Durasi bergantung pada perangkat dan cache.")}`)}
 <div class="rule"></div><small>${tr("All experiments use the Kaggle 50K sample. No claim about full-scale throughput.", "Semua eksperimen memakai sampel Kaggle 50 ribu baris. Kecepatan pada skala penuh belum diukur.")}</small></div></section>`
    );
  }
  function drawMap() {
    const svg = root.querySelector("#geo");
    if (!svg) return;
    const w = svg.clientWidth,
      h = svg.clientHeight;
    if (!w || !h) return;
    const lon = (c[0] + c[2]) / 2,
      lat = (c[1] + c[3]) / 2;
    const k =
      Math.min(
        (w - 102) / Math.max(0.082, Math.abs(c[0] - c[2]) * 0.758),
        (h - 142) / Math.max(0.064, Math.abs(c[1] - c[3])),
      ) * s.zoom;
    const xy = ([x, y]) => [
      w / 2 + (x - lon) * k * 0.758,
      h / 2 + 4 - (y - lat) * k,
    ];
    const [x, y] = xy(point(0)),
      [u, v] = xy(point(1));
    const land = d.shore
      .map(
        (ring) =>
          "M" +
          ring
            .map((t) =>
              xy(t)
                .map((a) => a.toFixed(1))
                .join(","),
            )
            .join("L") +
          "Z",
      )
      .join("");
    const labels = [
      ["Manhattan", -73.979, 40.77],
      ["Brooklyn", -73.968, 40.688],
      ["Queens", -73.86, 40.735],
      ["East River", -73.965, 40.737],
      ["Hudson", -74.019, 40.748],
      ["SoHo", -74.002, 40.723],
      ["Midtown", -73.988, 40.75],
      ["Long Island City", -73.939, 40.749],
      ["Williamsburg", -73.95, 40.71],
      ["Greenpoint", -73.949, 40.731],
      ["Chelsea", -74.001, 40.744],
      ["JFK", -73.7781, 40.6413],
      ["LGA", -73.874, 40.7769],
    ];
    const used = [
      [x, y],
      [u, v],
    ];
    svg.innerHTML = `<defs><pattern id="net" width="36" height="36" patternUnits="userSpaceOnUse"><path d="M36 0H0V36" stroke="#213145" fill="none" stroke-width=".8"/></pattern></defs>
 <rect width="100%" height="100%" fill="url(#net)"/><path d="${land}" fill="#20364a" stroke="#466780" stroke-width="1.2"/>
 ${d.cells
   .map((cell) => {
     const [a, b] = xy([cell.lon, cell.lat]);
     return `<circle cx="${a}" cy="${b}" fill="#7daecb" opacity="${0.19 + Math.min(cell.size, 900) / 1700}" r="${Math.min(9, 1 + Math.sqrt(cell.size) / 4)}"/>`;
   })
   .join("")}
 ${labels
   .map(([name, xx, yy]) => {
     const [a, b] = xy([xx, yy]);
     if (
       a < 36 ||
       a > w - 36 ||
       b < 42 ||
       b > h - 28 ||
       (b < 68 && a < 246) ||
       (b < 120 && a > w - 90) ||
       used.some(([x, y]) => Math.abs(x - a) < 82 && Math.abs(y - b) < 30)
     )
       return "";
     used.push([a, b]);
     return `<text x="${a}" y="${b}" font-size="12" text-anchor="middle" fill="#c3d7e7">${name}</text>`;
   })
   .join("")}
 <path d="M${x} ${y}L${u} ${v}" stroke="#0e1a28" stroke-width="8"/><path d="M${x} ${y}L${u} ${v}" stroke="#ffca38" stroke-width="4" stroke-dasharray="10 4"/>
 ${[
   [x, y],
   [u, v],
 ]
   .map(
     ([a, b], i) =>
       `<g transform="translate(${a} ${b})"><circle r="16" fill="${i ? "#fff" : "#ffca38"}" stroke="#0b1724" stroke-width="3"/><text y="5" style="stroke:none" font-size="15" font-weight="600" text-anchor="middle" fill="#101a29">${i ? "B" : "A"}</text></g>`,
   )
   .join("")}`;
    svg.onclick = (e) => {
      const box = svg.getBoundingClientRect(),
        target = [
          lon + (e.clientX - box.left - w / 2) / (0.758 * k),
          lat - (e.clientY - box.top - h / 2 - 4) / k,
        ];
      const inLand = (ring) => {
        let inside = false;
        for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
          const [a, b] = ring[i],
            [q, l] = ring[j];
          if (
            b > target[1] !== l > target[1] &&
            target[0] < ((q - a) * (target[1] - b)) / (l - b) + a
          )
            inside = !inside;
        }
        return inside;
      };
      if (!d.shore.some(inLand)) {
        root.querySelector(".loc").textContent = tr(
          "Pick a point on NYC land",
          "Pilih titik di daratan NYC",
        );
        return;
      }
      replace(
        s.edit,
        target.map((n) => +n.toFixed(5)),
      );
      s.edit = 1 - s.edit;
    };
  }
  function send(next) {
    if (JSON.stringify(next) === JSON.stringify(trip)) {
      paint();
      return;
    }
    root
      .querySelectorAll("input,select,button")
      .forEach((el) => (el.disabled = true));
    const estimate = root.querySelector(".fare");
    if (estimate) estimate.textContent = "…";
    setStateValue("trip", next);
  }
  function replace(i, a) {
    const coords = c.slice();
    coords.splice(2 * i, 2, ...a);
    s.zoom = 1;
    send({ ...trip, coords });
  }
  let ro;
  function paint() {
    ro?.disconnect();
    const focus = root.getRootNode().activeElement;
    const key = focus?.dataset?.k,
      input = focus?.dataset?.input;
    const native = ["explorer", "audit"].includes(s.view);
    root.innerHTML = native
      ? header()
      : header() +
        (s.view === "trip"
          ? simulator()
          : s.view === "error"
            ? errors()
            : s.view === "models"
              ? models()
              : title(
                  tr("Pickup density", "Kepadatan penjemputan"),
                  tr(
                    "2009–2015 · Zoom into the sample. Column height shows the selected metric.",
                    "2009–2015 · Perbesar peta. Tinggi kolom menunjukkan metrik pilihan.",
                  ),
                )) +
        `<footer><span>${s.view === "trip" ? tr("Blue dots show pickup counts · ", "Titik biru menunjukkan jumlah penjemputan · ") : ""}Kaggle 50K · NYC DCP</span><a href="?view=classic" target="_self">${tr("Original dashboard", "Dashboard lama")} ↗</a><a href="https://github.com/kavinhibrizy/taxi-price-prediction" target="_blank" rel="noopener">GitHub ↗</a></footer>`;
    if (s.view === "density") root.querySelector("footer").remove();
    if (s.view === "trip") {
      drawMap();
      ro = new ResizeObserver(drawMap);
      ro.observe(root.querySelector(".map"));
    }
    if (key || input)
      root
        .querySelector(key ? `[data-k="${key}"]` : `[data-input="${input}"]`)
        ?.focus({ preventScroll: true });
  }
  root.onclick = (e) => {
    const key = e.target.closest("button")?.dataset.k;
    if (!key) return;
    if (views.includes(key)) {
      s.view = key;
      setStateValue("view", key);
      root.scrollIntoView({ block: "start" });
    } else if (key === "reset") {
      const view = s.view,
        lang = s.lang;
      Object.assign(s, initial(), { view, lang, bucket: 0, candidate: 0 });
      if (view === "trip") return send(d.start);
      if (view === "density") {
        setStateValue("reset", Date.now());
      }
    } else if (key === "swap")
      return send({ ...trip, coords: [...point(1), ...point(0)] });
    else if (key === "in" || key === "out") {
      s.zoom = Math.max(
        0.4,
        Math.min(1.14, s.zoom * (key === "in" ? 1.2 : 1 / 1.2)),
      );
    } else {
      const [, name, n] = key.match(/^([a-z]+)(\d+)$/);
      if (name === "lang") {
        s.lang = +n ? "id" : "en";
        setStateValue("lang", s.lang);
      } else {
        s[name] = +n;
        if (name === "fold") s.model = 0;
      }
    }
    paint();
  };
  root.onchange = (e) => {
    const el = e.target,
      k = el.dataset.input,
      v = el.value;
    if (k === "hour") {
      s.hour = +v;
      paint();
    } else if (k === "pax") send({ ...trip, pax: +v });
    else if (k === "day") {
      if (el.validity.valid && v) send({ ...trip, day: v });
      else el.value = trip.day;
    } else if (k?.startsWith("place") && +v >= 0)
      replace(+k.at(-1), places[+v].slice(1));
  };
  paint();
  return () => {
    ro?.disconnect();
    root.onclick = null;
    root.onchange = null;
  };
}
