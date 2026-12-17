/* script.js - draws the four charts and reacts to the menus.
   DATA is the list of results that build_page.py put in the page.
   Plotly is the charting library, also stored inside the page. */

/* One fixed colour, line style and marker for each method, in every chart.
   The colours have enough contrast, and were tested for colour-blind readers. */
const LOOK = {
  "Actual":                { color: "#1c2421", dash: "solid",   symbol: "circle" },
  "Seasonal naive":        { color: "#b8821b", dash: "dash",    symbol: "square" },
  "Trend + month":         { color: "#6b7a74", dash: "dot",     symbol: "x" },
  "Naive + latest growth": { color: "#8a3154", dash: "solid",   symbol: "diamond" },
  "Linear Regression":     { color: "#b4452f", dash: "dashdot", symbol: "square" },
  "Random Forest":         { color: "#2a8c74", dash: "solid",   symbol: "circle" },
  "AdaBoost":              { color: "#524285", dash: "dash",    symbol: "diamond" },
};
/* These lines start switched off, so the first view is easy to read */
const START_HIDDEN = ["Trend + month", "Linear Regression", "AdaBoost"];
const MODELS = ["Linear Regression", "Random Forest", "AdaBoost"];
/* The test years go from light to dark grey, and each has its own shape */
const YEARS = {
  2022: { color: "#8a938e", symbol: "circle" },
  2023: { color: "#56605b", symbol: "square" },
  2024: { color: "#1c2421", symbol: "diamond" },
};
const INK = "#1c2421";                          /* the dark text colour */

/* -------------------------------------------------------- 1. SMALL HELPERS */
const byId = (id) => document.getElementById(id);
/* The choice in one chart's own Sector menu: total, commercial or domestic */
const sectorOf = (chart) => byId("sector-" + chart).value;
/* On a narrow screen, break long labels over two lines */
const narrow = () => byId("chart-forecast").clientWidth < 560;
const wrap = (text) => narrow() ? text.replace(", ", ",<br>").replace(" + latest", "<br>+ latest") : text;
/* Write numbers for people: 12,345 MKWh and 5.3% */
const mkwh = (value) => Math.round(value).toLocaleString("en") + " MKWh";
const percent = (value) => value.toFixed(1) + "%";
const signed = (value) => (value > 0 ? "+" : "") + percent(value);   /* +1.2% */
/* Turn 2024-05-01 into May 2024 */
const monthName = (day) => new Date(day + "T00:00").toLocaleDateString("en",
                                                     { month: "long", year: "numeric" });

/* ------------------------------------------------- 2. DRAWING AND CLICKING */
/* Draw one chart. Every chart shares these settings. Each trace (one line, or
   one set of marks) has a "text" list: the label for each of its points. */
function draw(chart, traces, height, layout) {
  const box = byId("chart-" + chart);
  /* On a narrow screen the legend becomes a list, so make room for it */
  if (narrow()) height += 18 * traces.length;
  for (const trace of traces) trace.hovertemplate = "%{text}<extra></extra>";
  /* Give the box its own height. Without it, a chart can shrink to nothing
     when the window changes size, for example when a phone is turned. */
  box.style.height = height + "px";
  Plotly.react(box, traces, {
    height: height,
    width: box.clientWidth || 700,              /* 700 if the page is not visible yet */
    margin: { l: 8, r: 16, t: 8, b: 48 },
    font: { family: '"Fira Sans", system-ui, sans-serif', size: 14, color: "#55605a" },
    paper_bgcolor: "#ffffff", plot_bgcolor: "#ffffff",
    legend: { orientation: "h", x: 0, y: 1.02, xanchor: "left", yanchor: "bottom" },
    hoverlabel: { bgcolor: INK, bordercolor: INK, align: "left", font: { color: "#ffffff" } },
    hovermode: "closest", dragmode: false,      /* so a finger can still scroll */
    annotations: [],                            /* a redraw removes any pinned label */
    ...layout,
  }, { displayModeBar: false });
  box.pinned = null;                            /* nothing is pinned now */
  if (!box.ready) {                             /* connect the clicks only once */
    box.ready = true;
    box.on("plotly_click", (event) => pin(box, event));
    /* Switching a line on or off in the legend: redraw to fit what is left */
    box.on("plotly_restyle", () => chart === "forecast" ? drawForecast() : unpin(box));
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
/* Chart 1: actual consumption against each forecast, month by month */
function drawForecast() {
  const year = byId("year").value;              /* "all", 2022, 2023 or 2024 */
  const rows = DATA.forecast[sectorOf("forecast")];
  /* Keep only the months of the chosen year */
  const keep = rows.dates.map((day) => year === "all" || day.startsWith(year));
  const pick = (list) => list.filter((_, i) => keep[i]);
  const days = pick(rows.dates);
  /* Remember which lines the reader switched on or off in the legend */
  const before = byId("chart-forecast").data || [];
  const traces = Object.keys(rows.lines).map((name) => {
    const old = before.find((trace) => trace.name === name);
    const values = pick(rows.lines[name]);
    return {
      name: name, x: days, y: values, mode: "lines+markers",
      text: values.map((value, i) => `${name}<br>${monthName(days[i])}: ${mkwh(value)}`),
      line: { color: LOOK[name].color, dash: LOOK[name].dash, width: name === "Actual" ? 3 : 2 },
      marker: { size: name === "Actual" ? 7 : 5, color: LOOK[name].color },
      visible: old ? old.visible : (START_HIDDEN.includes(name) ? "legendonly" : true),
    };
  });
  /* Zoom in on the lines that are showing, and say where the axis starts */
  const shown = traces.filter((t) => t.visible === true || t.visible === undefined).flatMap((t) => t.y);
  const all = shown.length ? shown : rows.lines["Actual"];
  const step = Math.max(...all) > 6000 ? 500 : 200;         /* round to this */
  const low = Math.floor((Math.min(...all) - step / 4) / step) * step;
  const high = Math.ceil((Math.max(...all) + step / 4) / step) * step;
  byId("zoom").textContent = `The vertical axis starts at ${mkwh(low)}, not at zero.`;
  draw("forecast", traces, 460, {
    xaxis: axis("Month", { showgrid: false, tickformat: year === "all" ? "%b\n%Y" : "%b",
                           /* half a month of space on each side */
                           range: [Date.parse(days[0]) - 13e8, Date.parse(days.at(-1)) + 13e8],
                           nticks: narrow() ? 6 : 12 }),
    yaxis: axis("Consumption (MKWh)", { tickformat: ",.0f", range: [low, high] }),
  });
}

/* Chart 2: the error in each test year, one row per method */
function drawErrors() {
  const rows = DATA.errors[sectorOf("errors")];
  const names = rows.map((row) => wrap(row.method));
  const traces = Object.keys(YEARS).map((year) => ({
    name: year, type: "scatter", mode: "markers", y: names, x: rows.map((row) => row[year]),
    text: rows.map((row) => `${row.method}<br>${year}: ${percent(row[year])}`),
    marker: { color: YEARS[year].color, symbol: YEARS[year].symbol, size: 13,
              line: { color: "#ffffff", width: 1 } },
  }));
  traces.push({                                 /* the average, as an upright line */
    name: "Average", type: "scatter", mode: "markers", y: names,
    x: rows.map((row) => row.average),
    text: rows.map((row) => `${row.method}<br>Average: ${percent(row.average)}`),
    marker: { color: INK, symbol: "line-ns", size: 22, line: { color: INK, width: 3 } },
  });
  draw("errors", traces, 440, {
    /* The same scale for every sector, so that they can be compared */
    xaxis: axis("Average miss (MAPE, %)", { range: [0, DATA.error_limit], ticksuffix: "%" }),
    yaxis: axis("Method", { autorange: "reversed" }),        /* first method at the top */
  });
}

/* Chart 3: adding one real indicator, against adding one random series */
function drawIndicators() {
  const rows = DATA.indicators[sectorOf("indicators")][byId("design").value];
  const names = DATA.indicator_names;
  const last = names.length;                    /* the row for random series */
  const traces = MODELS.map((model, m) => {
    const real = rows[model].real, fake = rows[model].random;
    const offset = (m - 1) * 0.22;              /* so the models do not overlap */
    const values = [...real, ...fake];
    const added = [...names, ...fake.map((_, i) => "Random series " + (i + 1))];
    return {
      name: model, type: "scatter", mode: "markers", x: values,
      y: [...real.map((_, i) => i + offset), ...fake.map(() => last + offset)],
      text: values.map((value, i) => `${added[i]}<br>${model}: ${signed(value)} error`),
      marker: {
        color: LOOK[model].color, symbol: LOOK[model].symbol,
        size: [...real.map(() => 12), ...fake.map(() => 8)],       /* small = random */
        opacity: [...real.map(() => 1), ...fake.map(() => 0.6)],
        line: { color: "#ffffff", width: 1 },
      },
    };
  });
  draw("indicators", traces, 480, {
    xaxis: axis("Change in error (%)", { ticksuffix: "%" }),
    yaxis: axis("Added to the model", {
      range: [last + 0.5, -0.5], showgrid: false, tickvals: [...names.map((_, i) => i), last],
      ticktext: [...names.map((name) => name.replace(" ", narrow() ? "<br>" : " ")), "20 random<br>series"] }),
    shapes: [
      /* A line at zero: no change */
      { type: "line", x0: 0, x1: 0, yref: "paper", y0: 0, y1: 1, line: { color: INK, width: 1.5 } },
      /* A grey band behind the random row */
      { type: "rect", xref: "paper", x0: 0, x1: 1, y0: last - 0.5, y1: last + 0.5,
        fillcolor: "#f0f2ee", line: { width: 0 }, layer: "below" },
    ],
  });
}

/* Chart 4: SHAP importance for the Random Forest */
function drawShap() {
  const rows = DATA.shap[sectorOf("shap")];
  const names = rows.map((row) => wrap(row.feature));
  const traces = [{
    name: "Average", type: "bar", orientation: "h", y: names, x: rows.map((row) => row.average),
    text: rows.map((row) => `${row.feature}<br>Average: ${mkwh(row.average)}`),
    textposition: "none",                       /* only show the text on a click */
    marker: { color: LOOK["Random Forest"].color }, width: 0.6,
  }];
  for (const year of Object.keys(YEARS)) {      /* one set of marks per test year */
    traces.push({
      name: year, type: "scatter", mode: "markers", y: names, x: rows.map((row) => row[year]),
      text: rows.map((row) => `${row.feature}<br>${year}: ${mkwh(row[year])}`),
      marker: { color: YEARS[year].color, symbol: YEARS[year].symbol, size: 12,
                line: { color: "#ffffff", width: 2 } },
    });
  }
  draw("shap", traces, 480, {
    xaxis: axis(narrow() ? "Effect (MKWh)" : "Average effect on the forecast (MKWh)",
                { rangemode: "tozero", tickformat: ",.0f" }),
    yaxis: axis("Input", { autorange: "reversed" }),
  });
}

/* ------------------------------------------------------- 4. MENUS AND KEYS */
/* Which function redraws which chart. The results table has no chart. */
const CHARTS = { forecast: drawForecast, errors: drawErrors, indicators: drawIndicators, shap: drawShap };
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
byId("year").addEventListener("change", drawForecast);
byId("design").addEventListener("change", drawIndicators);
/* Reset: every menu back to its first choice, and the first lines again */
byId("reset").addEventListener("click", () => {
  for (const menu of document.querySelectorAll("select")) menu.selectedIndex = 0;
  byId("chart-forecast").data = [];             /* forget the legend choices */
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
