/* script.js - draws the seven charts and reacts to the menus.
   DATA is the list of results that build_page.py put in the page.
   Plotly is the charting library, also stored inside the page. */

/* The same colour always means the same thing: brass for simple methods, green
   for machine learning. Both have enough contrast, and were tested for
   colour-blind readers. */
const MODELS = ["Logistic Regression", "Random Forest", "AdaBoost"];
const isModel = (method) => MODELS.includes(method);
const colourOf = (method) => isModel(method) ? "#2a8c74" : "#b8821b";
const INK = "#1c2421";                          /* the dark text colour */
const YEARS = DATA.years;                       /* 2019 to 2024, as text */
const PERIOD = YEARS[0] + "-" + YEARS.at(-1);   /* "2019-2024" */

/* -------------------------------------------------------- 1. SMALL HELPERS */
const byId = (id) => document.getElementById(id);
/* On a narrow screen, break long labels over two lines */
const narrow = () => byId("chart-years").clientWidth < 560;
const wrap = (text) => narrow() ? text.replace(" ", "<br>") : text;
/* Write numbers for people: 51.4% */
const percent = (value) => value.toFixed(1) + "%";
/* A dashed line at 50%: what a coin flip scores */
const coin = (place) => ({ type: "line", line: { color: INK, width: 1.5, dash: "dash" }, ...place });

/* ------------------------------------------------- 2. DRAWING AND CLICKING */
/* Draw one chart. Every chart shares these settings. Each trace (one line, or
   one set of marks) has a "text" list: the label for each of its points. */
function draw(chart, traces, height, layout) {
  const box = byId("chart-" + chart);
  for (const trace of traces) trace.hovertemplate = "%{text}<extra></extra>";
  /* Give the box its own height. Without it, a chart can shrink to nothing
     when the window changes size, for example when a phone is turned. */
  box.style.height = height + "px";
  Plotly.react(box, traces, {
    height: height,
    width: box.clientWidth || 700,              /* 700 if the page is not visible yet */
    margin: { l: 8, r: 16, t: 8, b: 48 },
    font: { family: '"Public Sans", system-ui, sans-serif', size: 14, color: "#55605a" },
    paper_bgcolor: "#ffffff", plot_bgcolor: "#ffffff",
    /* The legend only explains the colours; clicking it does nothing */
    legend: { orientation: "h", x: 0, y: 1.02, xanchor: "left", yanchor: "bottom",
              itemclick: false, itemdoubleclick: false },
    hoverlabel: { bgcolor: INK, bordercolor: INK, align: "left", font: { color: "#ffffff" } },
    hovermode: "closest", dragmode: false,      /* so a finger can still scroll */
    annotations: [],                            /* a redraw removes any pinned label */
    ...layout,
  }, { displayModeBar: false });
  box.pinned = null;                            /* nothing is pinned now */
  if (!box.ready) {                             /* connect the clicks only once */
    box.ready = true;
    box.on("plotly_click", (event) => pin(box, event));
  }
}
/* Remove the pinned label from a chart */
function unpin(box) {
  if (!box.pinned) return;
  box.pinned = null;
  Plotly.relayout(box, { annotations: [] });
}
/* Pin a label with the values of the point that was clicked or tapped */
function pin(box, event) {
  const point = event.points[0];
  const key = point.curveNumber + "-" + point.pointNumber;   /* which point */
  if (box.pinned === key) return unpin(box);    /* a second click removes it */
  /* Where in the chart was the click? 0 is the left or top, 1 the far side */
  const area = box.getBoundingClientRect();
  const across = (event.event.clientX - area.left) / area.width;
  const down = (event.event.clientY - area.top) / area.height;
  Plotly.relayout(box, { annotations: [{
    x: point.x, y: point.y, text: point.data.text[point.pointNumber], align: "left",
    showarrow: true, arrowhead: 6, arrowwidth: 1.5, arrowcolor: INK, ax: 0,
    ay: down < 0.45 ? 48 : -48,                 /* lean away from the edges */
    xanchor: across < 0.35 ? "left" : across > 0.65 ? "right" : "center",
    bgcolor: INK, borderpad: 7, font: { color: "#ffffff", size: 13 },
  }] });
  box.pinned = key;
  Plotly.Fx.unhover(box);                       /* the pinned label replaces it */
}
/* Settings shared by every axis. Each chart adds its own title. */
const axis = (title, extra) => ({ title: { text: title, standoff: 12 }, gridcolor: "#e2e5e0",
                                  zeroline: false, automargin: true, fixedrange: true, ...extra });

/* --------------------------------------------------------- 3. THE CHARTS */
/* Each chart shows ONE message. The sentence above it says that message in
   words, and changes with the menus. */

/* Write the sentence above a chart */
const say = (chart, sentence) => { byId("say-" + chart).textContent = sentence; };

/* One set of sideways bars, with its value written at the end of each bar */
const bars = (name, colour, names, values, shortText, longText) => ({
  name: name, type: "bar", orientation: "h", y: names, x: values, width: 0.65,
  marker: { color: colour }, text: longText,             /* text = shown on a click */
  customdata: shortText, texttemplate: "%{customdata}",  /* written beside the bar */
  textposition: "outside", cliponaxis: false, textfont: { color: INK, size: 15 },
});

/* Chart 1: one method in every year, against a coin flip */
function drawYears() {
  const method = byId("method-pick").value;
  const row = DATA.scores.find((item) => item.method === method);
  const values = YEARS.map((year) => row[year]);
  /* How many years were above 50%? 50.05 leaves out scores that round to 50.0% */
  const above = values.filter((value) => value >= 50.05).length;
  say("years", `${method} averaged ${percent(row.average)}. It scored above 50% in ${above} of ${YEARS.length} years.`);
  draw("years", [
    { name: method, x: YEARS, y: values, mode: "lines+markers", cliponaxis: false,
      text: values.map((value, i) => `${method}, ${YEARS[i]}<br>Balanced accuracy: ${percent(value)}`),
      line: { color: colourOf(method), width: 3 }, marker: { size: 10, color: colourOf(method) } },
    /* A line with no points, only there to explain the dashes in the legend */
    { name: "Coin flip (50%)", x: [null], y: [null], text: [""], mode: "lines",
      line: { color: INK, width: 1.5, dash: "dash" } },
  ], 400, {
    shapes: [coin({ xref: "paper", x0: 0, x1: 1, y0: 50, y1: 50 })],
    xaxis: axis("Test year", { type: "category", showgrid: false }),
    yaxis: axis("Balanced accuracy", { range: [40, 65], ticksuffix: "%" }),
  });
}

/* Chart 2: one dot per method, from the best score to the worst */
function drawRank() {
  const period = byId("year-rank").value;       /* "average" or one year */
  const when = period === "average" ? PERIOD : period;
  const rows = [...DATA.scores].sort((a, b) => b[period] - a[period]);
  const dots = (name, ml) => {                  /* ml = true for the models */
    const part = rows.filter((row) => isModel(row.method) === ml);
    return { name: name, type: "scatter", mode: "markers+text", cliponaxis: false,
             x: part.map((row) => row[period]), y: part.map((row) => wrap(row.method)),
             marker: { size: 14, color: colourOf(part[0].method) },
             /* Labels point away from the dashed line, so it never crosses them */
             texttemplate: part.map((row) => "  " + percent(row[period]) + "  "),
             textposition: part.map((row) => row[period] < 50 ? "middle left" : "middle right"),
             textfont: { color: INK, size: 15 },
             text: part.map((row) => `${row.method}<br>Balanced accuracy, ${when}: ${percent(row[period])}`) };
  };
  const best = rows[0], bestModel = rows.find((row) => isModel(row.method));
  say("rank", isModel(best.method)
    ? `Best in ${when}: ${best.method}, a machine learning model, with ${percent(best[period])}.`
    : `Best in ${when}: ${best.method}, a simple method, with ${percent(best[period])}. `
      + `Best machine learning model: ${bestModel.method}, ${percent(bestModel[period])}.`);
  draw("rank", [dots("Machine learning", true), dots("Simple methods", false)], 440, {
    shapes: [coin({ yref: "paper", y0: 0, y1: 1, x0: 50, x1: 50, layer: "below" })],
    xaxis: axis(narrow() ? "Balanced accuracy" : "Balanced accuracy (dashed line = coin flip)",
                { range: [40, narrow() ? 70 : 66], ticksuffix: "%", nticks: 6 }),
    yaxis: axis("Method", { categoryorder: "array", autorange: "reversed",
                            categoryarray: rows.map((row) => wrap(row.method)) }),
  });
}

/* Chart 3: how 100 sets of random numbers scored, and where the real ones sit */
function drawPlacebo() {
  const model = byId("model-placebo").value;
  const row = DATA.placebo[model];
  const starts = [...Array(16).keys()].map((i) => i + 43);   /* 43, 44 ... 58 */
  const counts = starts.map((low) => row.tries.filter((t) => t >= low && t < low + 1).length);
  const most = Math.max(...counts);
  say("placebo", `${model}: ${Math.round(row.as_good)} of 100 random sets scored as well as the real `
      + "indicators, or better.");
  draw("placebo", [
    { name: "Random numbers", type: "bar", x: starts.map((low) => low + 0.5), y: counts, width: 0.92,
      marker: { color: "#8a938e" }, textposition: "none",
      text: counts.map((count, i) => `Scores from ${starts[i]}% to ${starts[i] + 1}%:<br>${count} random ${count === 1 ? "set" : "sets"}`) },
    { name: "Real indicators", x: [row.real, row.real], y: [0, most * 1.1], mode: "lines+markers",
      line: { color: "#1f6f5f", width: 4 }, marker: { size: 9, color: "#1f6f5f" }, cliponaxis: false,
      text: Array(2).fill(`Real indicators: ${percent(row.real)}`) },
  ], 380, {
    xaxis: axis("Balanced accuracy, " + PERIOD, { range: [43, 59], ticksuffix: "%", nticks: 8, showgrid: false }),
    yaxis: axis(narrow() ? "Random sets" : "Number of random sets", { range: [0, most * 1.15] }),
  });
}

/* Chart 4: how a model shared its attention, adding up to 100% */
function drawShap() {
  const model = byId("model-shap").value;
  const period = byId("year-shap").value;       /* "average" or one year */
  const when = period === "average" ? PERIOD : period;
  const all = DATA.shap[model];
  const rows = [...all].sort((a, b) => b[period] - a[period]);
  /* Which input was on top in each year? Shows whether the reasons changed. */
  const top = YEARS.map((year) => all.reduce((a, b) => (b[year] > a[year] ? b : a)).input);
  const kinds = new Set(top).size;              /* how many different ones */
  say("shap", `${rows[0].input} had the largest share in ${when} (${rows[0][period].toFixed(0)}%). `
      + (kinds === 1 ? "It came first in every year."
                     : `Over the six years, ${kinds} different inputs came first.`));
  draw("shap", [bars("", colourOf(model), rows.map((row) => wrap(row.input)),
                     rows.map((row) => row[period]), rows.map((row) => row[period].toFixed(0) + "%"),
                     rows.map((row) => `${row.input}<br>${when}: ${percent(row[period])} of the total`))], 440, {
    showlegend: false,
    xaxis: axis(narrow() ? "Share (%)" : "Share of the model's attention (%)",
                { range: [0, (narrow() ? 1.3 : 1.15) * rows[0][period]], ticksuffix: "%", nticks: 6 }),
    yaxis: axis("Input", { autorange: "reversed", showgrid: false }),
  });
}

/* Chart 5: the score of each method on several criteria together */
function drawFuzzy() {
  const rows = [...DATA.ranking[byId("fuzzy-design").value][byId("fuzzy-group").value]]
    .sort((a, b) => a.rank - b.rank);
  const first = rows[0];
  /* Methods that are not better than a coin flip always carry a warning */
  const warned = rows.filter((row) => row.flag).length;
  const word = ["None", "One", "Two", "Three", "Four", "Five"][warned];   /* easier to read */
  say("fuzzy", `${first.method} ranks first, with a score of ${first.score.toFixed(2)} out of 2. `
      + `${word} of these ${rows.length} methods ${warned === 1 ? "is" : "are"} no better than a coin flip.`);
  const kind = (title, ml) => {                 /* ml = true for the models */
    const part = rows.filter((row) => isModel(row.method) === ml);
    return part.length ? [bars(title, colourOf(part[0].method), part.map((row) => wrap(row.method)),
      part.map((row) => row.score),
      part.map((row) => row.score.toFixed(2) + (row.flag ? (narrow() ? "<br>" : ", ") + row.flag : "")),
      part.map((row) => `${row.method}<br>Rank ${row.rank}, score ${row.score.toFixed(3)}`
        + `${row.flag ? "<br>Warning: " + row.flag : ""}<br>${row.opinions.join("<br>")}`))] : [];
  };
  draw("fuzzy", [...kind("Simple methods", false), ...kind("Machine learning", true)], 90 + 58 * rows.length, {
    xaxis: axis(narrow() ? "Score (0 to 2)" : "Score (0 to 2), longer is better",
                { range: [0, narrow() ? 2.4 : 2], tickvals: [0, 0.5, 1, 1.5, 2] }),
    yaxis: axis("Method", { autorange: "reversed", showgrid: false, categoryorder: "array",
                            categoryarray: rows.map((row) => wrap(row.method)) }),
  });
}

/* Chart 6: how far each method's rank moves when the settings change */
function drawSteady() {
  const change = byId("steady-change").value;
  const rows = [...DATA.ranking[byId("steady-design").value][byId("steady-group").value]]
    .sort((a, b) => a.rank - b.rank);
  const names = rows.map((row) => wrap(row.method));
  const lowest = rows.map((row) => row[change][0]), highest = rows.map((row) => row[change][1]);
  const text = rows.map((row, i) => `${row.method}<br>Main rank: ${row.rank}<br>`
    + (lowest[i] === highest[i] ? "Never changes" : `Ranges from ${lowest[i]} to ${highest[i]}`)
    + (row.flag ? `<br>Warning: ${row.flag}` : ""));
  const leader = rows[0], rivals = rows.slice(1).filter((row) => row[change][0] === 1);
  say("steady", leader[change][1] === 1 ? `${leader.method} stays first in every setting.`
    : `${leader.method} is usually first, but ${rivals.map((row) => row.method).join(" and ")} `
      + "is first in at least one setting.");
  draw("steady", [
    /* A thin bar from the best rank to the worst rank */
    { name: "Range of ranks", type: "bar", orientation: "h", y: names, base: lowest,
      x: highest.map((high, i) => high - lowest[i]), width: 0.16, text: text,
      textposition: "none", marker: { color: "#8a938e" } },
    /* A dot for the rank in the main setting */
    { name: "Main rank", type: "scatter", mode: "markers", y: names, x: rows.map((row) => row.rank),
      text: text, marker: { size: 16, color: INK } },
  ], 90 + 50 * rows.length, {
    xaxis: axis("Rank (1 = best)", { range: [0.5, rows.length + 0.5], dtick: 1 }),
    yaxis: axis("Method", { autorange: "reversed", showgrid: false }),
  });
}

/* Chart 7: the score after taking features away and training again */
function drawRemoval() {
  const model = byId("removal-model").value;
  const row = DATA.removal[byId("removal-design").value][model];
  const names = ["All 6 features", "Without its top features", "Without random features"];
  const values = [row.all, row.top, row.random];
  const change = (value) => {                   /* put the difference into words */
    const size = value - row.all;
    return Math.abs(size) < 0.05 ? "hardly changed the score"
      : `${size > 0 ? "raised" : "lowered"} the score by ${Math.abs(size).toFixed(1)} points`;
  };
  say("removal", `${model}: taking away the top features ${change(row.top)}. Taking away random ones `
      + `${change(row.random)}.`);
  const trace = bars("", null, names.map((name) => narrow() ? name.replace(" ", "<br>") : name), values,
                     values.map(percent), values.map((value, i) =>
                       `${names[i]}<br>Balanced accuracy: ${percent(value)}`));
  trace.marker = { color: ["#8a938e", "#1f6f5f", "#b4452f"] };
  draw("removal", [trace], 300, {
    showlegend: false,
    shapes: [coin({ yref: "paper", y0: 0, y1: 1, x0: 50, x1: 50 })],
    xaxis: axis(narrow() ? "Balanced accuracy" : "Balanced accuracy (dashed line = coin flip)",
                { range: [0, narrow() ? 78 : 66], ticksuffix: "%", nticks: 6 }),
    yaxis: axis("Given to the model", { autorange: "reversed", showgrid: false }),
  });
}

/* Chart 8: how each model changed as the data errors grew */
function drawRobust() {
  const kind = byId("robust-kind").value;
  const measure = byId("robust-measure").value;            /* "delta" or "overlap" */
  const part = DATA.robust[kind];
  const isDelta = measure === "delta";
  /* Each model keeps one colour and one line style, as in the picture chart */
  const looks = { "Random Forest": ["#1f6f5f", "solid", "circle"],
                  "Logistic Regression": ["#2a8c74", "dash", "square"],
                  "AdaBoost": ["#8a6a1b", "dot", "triangle-up"] };
  const traces = MODELS.map((model) => {
    const values = part.models[model][measure];
    return { name: model, x: part.sizes, y: values, mode: "lines+markers", cliponaxis: false,
             line: { color: looks[model][0], width: 3, dash: looks[model][1] },
             marker: { size: 10, color: looks[model][0], symbol: looks[model][2] },
             text: values.map((v, i) => `${model}<br>${part.label}: ${part.sizes[i]}<br>`
               + (isDelta ? `Change in balanced accuracy: ${v > 0 ? "+" : ""}${v.toFixed(2)} points`
                          : `Top 3 SHAP features still the same: ${v.toFixed(2)} of 3`)) };
  });
  const last = (model) => part.models[model][measure].at(-1);
  const worst = MODELS.reduce((a, b) => (isDelta ? Math.abs(last(b)) > Math.abs(last(a))
                                                 : last(b) < last(a)) ? b : a);
  say("robust", isDelta
    ? `At the largest size, ${worst} changed most, by ${last(worst) > 0 ? "+" : ""}${last(worst).toFixed(2)} points.`
    : `At the largest size, ${worst} kept the fewest of its top 3 features (${last(worst).toFixed(2)} of 3).`);
  draw("robust", traces, 380, {
    shapes: [{ type: "line", xref: "paper", x0: 0, x1: 1, y0: isDelta ? 0 : 3, y1: isDelta ? 0 : 3,
               line: { color: INK, width: 1.5 } }],
    /* On a phone, the long axis titles are shortened so they are not cut off */
    xaxis: axis(narrow() ? part.short : part.label, { type: "category", showgrid: false }),
    yaxis: axis(isDelta ? "Change in balanced accuracy (points)" : "Top 3 features the same (of 3)",
                isDelta ? { range: [-4, 3] } : { range: [0, 3.2] }),
  });
}

/* ------------------------------------------------------- 4. MENUS AND KEYS */
/* Redraw everything */
function update() {
  for (const redraw of [drawYears, drawRank, drawFuzzy, drawSteady, drawPlacebo, drawShap,
                        drawRemoval, drawRobust]) redraw();
}
/* Each menu redraws only its own chart */
byId("method-pick").addEventListener("change", drawYears);
byId("year-rank").addEventListener("change", drawRank);
byId("model-placebo").addEventListener("change", drawPlacebo);
byId("model-shap").addEventListener("change", drawShap);
byId("year-shap").addEventListener("change", drawShap);
byId("fuzzy-group").addEventListener("change", drawFuzzy);
byId("fuzzy-design").addEventListener("change", drawFuzzy);
byId("steady-group").addEventListener("change", drawSteady);
byId("steady-design").addEventListener("change", drawSteady);
byId("steady-change").addEventListener("change", drawSteady);
byId("removal-model").addEventListener("change", drawRemoval);
byId("removal-design").addEventListener("change", drawRemoval);
byId("robust-kind").addEventListener("change", drawRobust);
byId("robust-measure").addEventListener("change", drawRobust);
/* Reset: every menu back to its first choice */
byId("reset").addEventListener("click", () => {
  for (const menu of document.querySelectorAll("select")) menu.selectedIndex = 0;
  update();
});
/* The Escape key removes every pinned label */
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") document.querySelectorAll(".chart").forEach(unpin);
});

/* ------------------------------------------------------ 5. SIZE AND PAPER */
/* Before printing, fit the charts to the paper. Afterwards, put them back. */
window.addEventListener("beforeprint", () => {
  for (const chart of document.querySelectorAll(".chart")) Plotly.relayout(chart, { width: 630 });
});
window.addEventListener("afterprint", update);

update();                                       /* draw the first view */
/* Redraw when the space for the charts changes, for example when a phone is
   turned. The observer watches one chart box, as they are all equally wide. */
let drawnWidth = byId("chart-years").clientWidth;
new ResizeObserver(() => {
  const width = byId("chart-years").clientWidth;
  if (width && width !== drawnWidth) { drawnWidth = width; update(); }
}).observe(byId("chart-years"));
/* The font may finish loading after the first drawing, so measure again */
document.fonts.ready.then(update);
