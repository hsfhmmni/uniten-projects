/* script.js - draws the eight charts and reacts to the menus.
   DATA is the list of results that build_page.py put in the page.
   Plotly is the charting library, also stored inside the page. */

/* The same colour always means the same thing: brass for simple methods, green
   for machine learning. Both have enough contrast, and were tested for
   colour-blind readers. */
const MODELS = ["Linear Regression", "Random Forest", "AdaBoost"];
const isModel = (method) => MODELS.includes(method);
const colourOf = (method) => isModel(method) ? "#2a8c74" : "#b8821b";
const INK = "#1c2421";                          /* the dark text colour */

/* -------------------------------------------------------- 1. SMALL HELPERS */
const byId = (id) => document.getElementById(id);
/* The choice in one chart's own Sector menu: total, commercial or domestic */
const sectorOf = (chart) => byId("sector-" + chart).value;
/* On a narrow screen, break long labels over two lines */
const narrow = () => byId("chart-forecast").clientWidth < 560;
const wrap = (text) => !narrow() ? text
  : text.includes(" + ") ? text.replace(" + ", "<br>+ ") : text.replace(" ", "<br>");
/* Write numbers for people: 12,345 MKWh and 5.3% */
const mkwh = (value) => Math.round(value).toLocaleString("en") + " MKWh";
const percent = (value) => value.toFixed(1) + "%";
/* Turn 2024-05-01 into May 2024 */
const monthName = (day) => new Date(day + "T00:00").toLocaleDateString("en",
                                                     { month: "long", year: "numeric" });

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

/* Chart 1: the real numbers against ONE forecast, with the gap shaded */
function drawForecast() {
  const year = byId("year").value;              /* "all", 2022, 2023 or 2024 */
  const method = byId("method-pick").value;          /* the forecast to compare with */
  const rows = DATA.forecast[sectorOf("forecast")];
  /* Keep only the months of the chosen year */
  const keep = rows.dates.map((day) => year === "all" || day.startsWith(year));
  const pick = (list) => list.filter((_, i) => keep[i]);
  const days = pick(rows.dates), actual = pick(rows.lines["Actual"]), guess = pick(rows.lines[method]);
  const line = (name, values, colour, width) => ({
    name: name, x: days, y: values, mode: "lines+markers", hoveron: "points",
    text: values.map((value, i) => `${name}<br>${monthName(days[i])}: ${mkwh(value)}`),
    line: { color: colour, width: width }, marker: { size: 6, color: colour },
  });
  const traces = [
    line(narrow() ? "Forecast" : "Forecast: " + DATA.names[method], guess, colourOf(method), 2.5),
    /* Shade the space between this line and the one before it: the miss */
    { ...line("Actual", actual, INK, 3), fill: "tonexty", fillcolor: "rgba(28, 36, 33, 0.10)" },
  ];
  /* Zoom in, with the same scale for every method, so they can be compared */
  const all = Object.values(rows.lines).flatMap(pick);
  const step = Math.max(...all) > 6000 ? 500 : 200;         /* round to this */
  const low = Math.floor((Math.min(...all) - step / 4) / step) * step;
  const high = Math.ceil((Math.max(...all) + step / 4) / step) * step;
  byId("zoom").textContent = `The grey area is the miss. The vertical axis starts at ${mkwh(low)}, not at zero.`;
  const error = DATA.errors[sectorOf("forecast")].find((row) => row.method === method);
  const under = guess.filter((value, i) => value < actual[i]).length;
  say("forecast", `${DATA.names[method]} missed by ${percent(error[year === "all" ? "average" : year])} on average. `
      + `It was too low in ${under} of ${days.length} months.`);
  draw("forecast", traces, 440, {
    xaxis: axis("Month", { showgrid: false, tickformat: year === "all" ? "%b\n%Y" : "%b",
                           /* half a month of space on each side */
                           range: [Date.parse(days[0]) - 13e8, Date.parse(days.at(-1)) + 13e8],
                           nticks: narrow() ? 6 : 12 }),
    yaxis: axis("Consumption (MKWh)", { tickformat: ",.0f", range: [low, high] }),
  });
}

/* Chart 2: one bar per method, from the smallest miss to the largest */
function drawErrors() {
  const period = byId("year-errors").value;     /* "average" or one year */
  const rows = [...DATA.errors[sectorOf("errors")]].sort((a, b) => a[period] - b[period]);
  const when = period === "average" ? "2022-2024" : period;
  /* Simple methods in brass, machine learning in green */
  const kind = (title, test) => {
    const part = rows.filter((row) => test(isModel(row.method)));
    return bars(title, colourOf(part[0].method), part.map((row) => wrap(DATA.names[row.method])),
                part.map((row) => row[period]), part.map((row) => percent(row[period])),
                part.map((row) => `${DATA.names[row.method]}<br>Average miss, ${when}: ${percent(row[period])}`));
  };
  const best = rows[0], bestModel = rows.find((row) => isModel(row.method));
  say("errors", `Smallest miss: ${DATA.names[best.method]}, ${percent(best[period])}. `
      + `Best machine learning model: ${bestModel.method}, ${percent(bestModel[period])}.`);
  draw("errors", [kind("Simple methods", (ml) => !ml), kind("Machine learning", (ml) => ml)], 420, {
    xaxis: axis(narrow() ? "Average miss (%)" : "Average miss (%), shorter is better",
                { range: [0, (narrow() ? 1.35 : 1.15) * rows.at(-1)[period]], ticksuffix: "%" }),
    yaxis: axis("Method", { autorange: "reversed", showgrid: false, categoryorder: "array",
                            categoryarray: rows.map((row) => wrap(DATA.names[row.method])) }),
  });
}

/* Chart 3: the miss without economic data, with it, and with random numbers */
function drawEconomy() {
  const model = byId("model").value;
  const row = DATA.economy[sectorOf("economy")][model];
  const names = ["No economic data", "Real economic data", "Random numbers"].map((n) =>
    narrow() ? n.replace(" ", "<br>") : n);
  const values = [row.without, row.real, row.random];
  /* Say how much the miss changed, compared with the first bar */
  const change = (value) => {
    const size = 100 * (value / row.without - 1);
    if (Math.abs(size) < 1) return "barely changed the miss";
    return `${size < 0 ? "cut" : "raised"} the miss by ${Math.abs(size).toFixed(0)}%`;
  };
  say("economy", `Real economic data ${change(row.real)}. Random numbers ${change(row.random)}.`
      /* Only where real data helped: how often was pure luck just as good? */
      + (row.real < 0.99 * row.without
         ? ` In ${Math.round(row.tries_as_good)} of 20 tries, random numbers did at least as well.` : ""));
  const trace = bars("", null, names, values, values.map(mkwh),
                     values.map((value, i) => `${["No economic data", "Real economic data", "Random numbers"][i]}`
                                              + `<br>Average miss: ${mkwh(value)}`));
  trace.marker = { color: ["#8a938e", "#1f6f5f", "#b4452f"] };   /* grey, green, red */
  draw("economy", [trace], 300, {
    showlegend: false,
    xaxis: axis(narrow() ? "Average miss (MKWh)" : "Average miss (MKWh), shorter is better",
                { range: [0, (narrow() ? 1.6 : 1.2) * Math.max(...values)], tickformat: ",.0f", nticks: narrow() ? 4 : 8 }),
    yaxis: axis("Given to the model", { autorange: "reversed", showgrid: false }),
  });
}

/* Chart 4: how the Random Forest shared its attention, adding up to 100% */
function drawShap() {
  const period = byId("year-shap").value;       /* "average" or one year */
  const rows = [...DATA.shap[sectorOf("shap")]].sort((a, b) => b[period] - a[period]);
  /* Which input was on top in each year? Shows whether the reasons changed. */
  const top = ["2022", "2023", "2024"].map((year) =>
    DATA.shap[sectorOf("shap")].reduce((a, b) => (b[year] > a[year] ? b : a)));
  const same = top.every((row) => row.input === top[0].input);   /* same every year? */
  say("shap", same ? `${top[0].input} mattered most in all three years.` : "What mattered most changed, with " + top.map((row, i) =>
    `${row.input.toLowerCase()} in ${2022 + i} (${row[2022 + i].toFixed(0)}%)`).join(", ") + ".");
  const whole = (value) => value.toFixed(0) + "%";
  draw("shap", [bars("", colourOf("Random Forest"), rows.map((row) => wrap(row.input)),
                     rows.map((row) => row[period]), rows.map((row) => whole(row[period])),
                     rows.map((row) => `${row.input}<br>${period === "average" ? "2022-2024" : period}: `
                                       + `${percent(row[period])} of the total`))], 420, {
    showlegend: false,
    xaxis: axis(narrow() ? "Share (%)" : "Share of the model's attention (%)",
                { range: [0, (narrow() ? 1.3 : 1.15) * rows[0][period]], ticksuffix: "%" }),
    yaxis: axis("Input", { autorange: "reversed", showgrid: false }),
  });
}

/* Split a list of methods into two sets of bars: simple in brass, ML in green.
   rows need a method name; value() gives the number and label() its text. */
function twoKinds(rows, value, label, longLabel) {
  const kind = (title, ml) => {
    const part = rows.filter((row) => isModel(row.method) === ml);
    return part.length ? [bars(title, colourOf(part[0].method),
      part.map((row) => wrap(DATA.names[row.method])), part.map(value),
      part.map(label), part.map(longLabel))] : [];
  };
  return [...kind("Simple methods", false), ...kind("Machine learning", true)];
}
/* The side axis of a chart with one row per method, best at the top */
const methodAxis = (rows) => axis("Method", {
  autorange: "reversed", showgrid: false, categoryorder: "array",
  categoryarray: rows.map((row) => wrap(DATA.names[row.method])) });

/* Chart 5: the score of each method on several criteria together */
function drawRanking() {
  const rows = [...DATA.ranking[byId("group").value][sectorOf("ranking")]]
    .sort((a, b) => a.rank - b.rank);
  const first = rows.filter((row) => row.rank === 1).map((row) => DATA.names[row.method]);
  say("ranking", `${first.join(" and ")} ranks first, with a score of ${rows[0].score.toFixed(2)} out of 2.`);
  const traces = twoKinds(rows, (row) => row.score, (row) => row.score.toFixed(2), (row) =>
    /* A click shows the rank, the score and the opinion on each criterion */
    `${DATA.names[row.method]}<br>Rank ${row.rank}, score ${row.score.toFixed(3)}<br>${row.opinions.join("<br>")}`);
  draw("ranking", traces, 90 + 55 * rows.length, {
    xaxis: axis(narrow() ? "Score (0 to 2)" : "Score (0 to 2), longer is better", { range: [0, 2] }),
    yaxis: methodAxis(rows),
  });
}

/* Chart 6: how far each method's rank moves when the settings change */
function drawSteady() {
  const group = byId("steady-group").value, change = byId("change").value;
  const rows = [...DATA.ranking[group][sectorOf("steady")]].sort((a, b) => a.rank - b.rank);
  const names = rows.map((row) => wrap(DATA.names[row.method]));
  const lowest = rows.map((row) => row[change][0]), highest = rows.map((row) => row[change][1]);
  const text = rows.map((row, i) => `${DATA.names[row.method]}<br>Main rank: ${row.rank}<br>`
    + (lowest[i] === highest[i] ? "Never changes" : `Ranges from ${lowest[i]} to ${highest[i]}`));
  const fixed = rows.filter((row, i) => lowest[i] === highest[i]).length;
  const leader = rows[0];
  say("steady", (leader[change][1] === 1 ? `${DATA.names[leader.method]} stays first in every setting. `
                                         : `${DATA.names[leader.method]} is usually first, but not always. `)
      + `${fixed} of ${rows.length} methods always keep the same rank.`);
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

/* Chart 7: the same comparison 1, 3 and 12 months ahead */
function drawHorizons() {
  const ahead = byId("ahead").value;            /* "1", "3" or "12" */
  const all = DATA.horizons[sectorOf("horizons")];
  const best = (months) => all.reduce((a, b) => (b[months] < a[months] ? b : a));
  /* Join neighbouring horizons that have the same winner into one sentence */
  const winners = [];
  for (const months of ["1", "3", "12"]) {
    const row = best(months), last = winners.at(-1);
    if (last && last.row === row) last.months.push(months);
    else winners.push({ row: row, months: [months] });
  }
  say("horizons", winners.map(({ row, months }) =>
    `${DATA.names[row.method]} is best ${months.join(" and ")} month${months.at(-1) === "1" ? "" : "s"} ahead.`).join(" "));
  const rows = [...all].sort((a, b) => a[ahead] - b[ahead]);
  draw("horizons", twoKinds(rows, (row) => row[ahead], (row) => percent(row[ahead]), (row) =>
    `${DATA.names[row.method]}<br>Average miss, ${ahead} month${ahead === "1" ? "" : "s"} ahead: ${percent(row[ahead])}`),
  420, {
    xaxis: axis(narrow() ? "Average miss (%)" : "Average miss (%), shorter is better",
                { range: [0, (narrow() ? 1.35 : 1.15) * rows.at(-1)[ahead]], ticksuffix: "%" }),
    yaxis: methodAxis(rows),
  });
}

/* Chart 8: the miss after taking features away and training again */
function drawRemoval() {
  const row = DATA.removal[sectorOf("removal")][byId("removal-model").value];
  const names = ["All 8 features", "Without its top features", "Without random features"];
  const values = [row.all, row.top, row.random];
  const change = (value) => {                   /* put the difference into words */
    const size = value - row.all;
    return Math.abs(size) < 0.05 ? "hardly changed the miss"
      : `${size < 0 ? "cut" : "raised"} the miss by ${Math.abs(size).toFixed(1)} points`;
  };
  say("removal", `Taking away the top features ${change(row.top)}. Taking away random ones ${change(row.random)}.`);
  const trace = bars("", null, names.map((name) => narrow() ? name.replace(" ", "<br>") : name), values,
                     values.map((value) => value.toFixed(2) + "%"),
                     values.map((value, i) => `${names[i]}<br>Average miss: ${value.toFixed(2)}%`));
  trace.marker = { color: ["#8a938e", "#1f6f5f", "#b4452f"] };   /* same as chart 3 */
  draw("removal", [trace], 300, {
    showlegend: false,
    xaxis: axis(narrow() ? "Average miss (%)" : "Average miss (%), shorter is better",
                { range: [0, (narrow() ? 1.4 : 1.15) * Math.max(...values)], ticksuffix: "%" }),
    yaxis: axis("Given to the model", { autorange: "reversed", showgrid: false }),
  });
}

/* ------------------------------------------------------- 4. MENUS AND KEYS */
/* Which function redraws which chart. The results table has no chart. */
const CHARTS = { forecast: drawForecast, errors: drawErrors, economy: drawEconomy, shap: drawShap,
                 ranking: drawRanking, steady: drawSteady, horizons: drawHorizons, removal: drawRemoval };
const SECTOR_MENUS = [...document.querySelectorAll(".sector-menu")];

/* In one card, show only the table that matches its Sector menu */
function showTable(menu) {
  for (const part of menu.closest(".card").querySelectorAll("[data-sector]")) {
    part.hidden = part.dataset.sector !== menu.value;
  }
}
/* Redraw everything */
function update() {
  SECTOR_MENUS.forEach(showTable);
  for (const redraw of Object.values(CHARTS)) redraw();
}
for (const menu of SECTOR_MENUS) {              /* each menu changes its own card */
  menu.addEventListener("change", () => {
    showTable(menu);
    const redraw = CHARTS[menu.id.replace("sector-", "")];
    if (redraw) redraw();
  });
}
byId("method-pick").addEventListener("change", drawForecast);
byId("year").addEventListener("change", drawForecast);
byId("year-errors").addEventListener("change", drawErrors);
byId("model").addEventListener("change", drawEconomy);
byId("year-shap").addEventListener("change", drawShap);
byId("group").addEventListener("change", drawRanking);
byId("steady-group").addEventListener("change", drawSteady);
byId("change").addEventListener("change", drawSteady);
byId("ahead").addEventListener("change", drawHorizons);
byId("removal-model").addEventListener("change", drawRemoval);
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
let drawnWidth = byId("chart-forecast").clientWidth;
new ResizeObserver(() => {
  const width = byId("chart-forecast").clientWidth;
  if (width && width !== drawnWidth) { drawnWidth = width; update(); }
}).observe(byId("chart-forecast"));
/* The font may finish loading after the first drawing, so measure again */
document.fonts.ready.then(update);
