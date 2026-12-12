// THPHat front end: clock, live readings over Socket.IO and a rolling Plotly chart.
(function () {
  "use strict";

  const MAX_POINTS = 200;
  const COLORS = { temperature: "#ff4d4d", humidity: "#4d7cff", pressure: "#71e632" };

  // ----- Clock -------------------------------------------------------------
  const clock = document.getElementById("clock");
  const clockFormat = new Intl.DateTimeFormat(navigator.language, {
    weekday: "short",
    day: "numeric",
    month: "short",
    hour: "2-digit",
    minute: "2-digit",
  });
  const tick = () => {
    clock.textContent = clockFormat.format(new Date());
  };
  tick();
  setInterval(tick, 1000);

  // ----- Chart -------------------------------------------------------------
  const chart = document.getElementById("chart");

  function initChart() {
    const unit = chart.dataset.temperatureUnit;
    const trace = (name, color, yaxis) => ({
      x: [],
      y: [],
      name,
      mode: "lines",
      line: { color },
      yaxis,
    });
    const data = [
      trace(`Temperature (${unit})`, COLORS.temperature, "y"),
      trace("Humidity (%)", COLORS.humidity, "y"),
      // Pressure (~1000 hPa) would flatten the other lines: give it its own axis.
      trace("Pressure (hPa)", COLORS.pressure, "y2"),
    ];
    const layout = {
      paper_bgcolor: "rgba(0,0,0,0)",
      plot_bgcolor: "rgba(0,0,0,0)",
      font: { color: "#ccc" },
      margin: { l: 40, r: 50, t: 10, b: 40 },
      legend: { orientation: "h", y: -0.2 },
      xaxis: { type: "date", showgrid: false },
      yaxis: { gridcolor: "#444" },
      yaxis2: { overlaying: "y", side: "right", showgrid: false },
    };
    Plotly.newPlot(chart, data, layout, { displayModeBar: false, responsive: true });
  }

  if (chart) {
    initChart();
  }

  // ----- Live readings -----------------------------------------------------
  const socket = io();

  socket.on("measurement", (m) => {
    document.getElementById("simulated").hidden = !m.simulated;
    if (!chart) {
      return; // not on the dashboard
    }
    document.getElementById("temperature").textContent = m.temperature.toFixed(1);
    document.getElementById("humidity").textContent = Math.round(m.humidity);
    document.getElementById("pressure").textContent = Math.round(m.pressure);
    const lastUpdate = document.getElementById("last-update");
    if (lastUpdate) {
      lastUpdate.textContent = new Date(m.timestamp).toLocaleTimeString();
    }
    const time = new Date(m.timestamp);
    Plotly.extendTraces(
      chart,
      { x: [[time], [time], [time]], y: [[m.temperature], [m.humidity], [m.pressure]] },
      [0, 1, 2],
      MAX_POINTS,
    );
  });
})();
