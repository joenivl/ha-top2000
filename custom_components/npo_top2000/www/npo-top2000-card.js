/** Dashboard card for the NPO Radio 2 Top 2000 integration. */

// Digits of the logo: [width, path]. Rubik Black, SIL Open Font License 1.1.
const DIGITS = {
  0: [103, "M51 101Q40 101 32 99Q24 96 19 91Q13 86 10 79Q7 73 6 65Q6 61 6 55Q6 50 6 44Q6 39 6 35Q7 27 10 20Q13 14 19 9Q25 4 33 1Q41 -1 51 -1Q61 -1 70 1Q78 4 83 9Q89 14 92 20Q95 27 96 35Q96 39 96 44Q96 50 96 55Q96 61 96 65Q95 73 92 79Q89 86 84 91Q78 96 70 99Q62 101 51 101ZM51 73Q55 73 57 71Q59 68 59 64Q59 60 59 55Q59 50 59 44Q59 39 59 35Q59 32 57 29Q55 26 51 26Q47 26 45 29Q44 32 43 35Q43 39 43 44Q43 50 43 55Q43 60 43 64Q44 68 45 71Q47 73 51 73Z"],
  1: [80, "M40 100Q38 100 37 99Q36 98 36 96V38L20 51Q18 52 17 51Q16 51 14 50L2 33Q1 32 1 30Q2 29 3 28L38 1Q38 0 39 0Q40 0 41 0H68Q69 0 70 1Q72 2 72 4V96Q72 98 70 99Q69 100 68 100Z"],
  2: [101, "M9 100Q7 100 6 99Q5 98 5 96V81Q5 80 5 78Q6 75 9 74L10 72Q25 62 35 54Q45 47 50 41Q55 36 55 32Q55 30 55 28Q54 26 50 26Q47 26 46 28Q44 29 44 31Q43 32 42 33Q42 35 40 36Q39 37 37 37H10Q9 37 8 36Q7 35 7 34Q7 25 10 19Q14 12 19 8Q25 3 33 0Q41 -2 50 -2Q63 -2 73 2Q82 6 88 13Q93 20 93 30Q93 38 89 45Q85 51 78 57Q71 63 62 70L61 71H91Q93 71 94 72Q95 73 95 74V96Q95 98 94 99Q93 100 91 100Z"],
  3: [101, "M50 101Q37 101 28 98Q19 95 14 91Q8 86 6 81Q3 76 3 72Q3 70 4 70Q5 69 6 69H35Q37 69 38 69Q39 70 40 71Q41 72 42 72Q43 73 45 73Q47 74 50 74Q55 74 57 72Q59 69 59 66Q59 63 57 61Q55 60 50 60H32Q30 60 29 59Q28 58 28 56V44Q28 42 29 41Q30 39 31 39L51 28H13Q12 28 11 27Q9 26 9 24V4Q9 2 11 1Q12 0 13 0H86Q88 0 89 1Q90 2 90 4V22Q90 24 89 26Q89 27 87 28L71 39V39Q78 41 84 44Q90 48 93 54Q96 60 96 69Q96 79 90 86Q84 93 74 97Q63 101 50 101Z"],
  4: [105, "M54 100Q53 100 51 99Q50 98 50 96V84H8Q6 84 5 83Q4 82 4 80V60Q4 58 4 57Q5 56 5 55L46 2Q48 0 51 0H81Q82 0 83 1Q85 2 85 4V55H97Q99 55 100 56Q101 57 101 59V80Q101 82 100 83Q99 84 97 84H85V96Q85 98 83 99Q82 100 81 100ZM36 57H51V36Z"],
  5: [99, "M49 102Q34 102 24 97Q14 93 9 86Q4 78 3 70Q3 68 4 68Q5 67 6 67H35Q38 67 39 67Q40 68 40 69Q42 70 43 72Q44 73 46 73Q47 74 49 74Q52 74 54 73Q56 72 57 70Q58 68 58 65Q58 63 57 61Q56 59 54 58Q52 56 49 56Q47 56 46 57Q44 57 43 58Q42 59 42 59Q41 60 40 60H12Q10 60 10 59Q9 58 9 57L14 5Q15 2 16 1Q18 0 20 0H84Q85 0 86 1Q88 2 88 4V24Q88 26 86 27Q85 28 84 28H42L41 38Q45 35 49 34Q53 33 60 33Q67 33 73 36Q79 38 84 42Q89 47 92 53Q95 59 95 66Q95 75 90 84Q85 92 74 97Q64 102 49 102Z"],
  6: [99, "M50 101Q37 101 26 97Q15 93 9 84Q3 76 3 64Q3 60 4 55Q6 50 8 46Q11 42 13 39Q15 35 17 33L40 3Q41 2 42 1Q43 0 46 0H74Q76 0 76 1Q77 2 77 3Q77 4 77 4Q77 5 77 5L59 29Q59 29 59 29Q60 29 60 29Q65 29 71 32Q77 34 83 38Q89 43 92 49Q96 55 96 64Q96 74 90 83Q84 92 74 96Q63 101 50 101ZM50 74Q52 74 54 72Q57 71 58 69Q59 67 59 64Q59 61 58 59Q57 57 55 56Q52 55 50 55Q47 55 45 56Q42 57 41 59Q40 61 40 64Q40 67 41 69Q42 71 45 72Q47 74 50 74Z"],
  7: [89, "M19 100Q18 100 17 99Q16 98 16 97Q16 96 16 96L47 29H8Q6 29 5 28Q4 27 4 25V4Q4 2 5 1Q6 0 8 0H82Q83 0 84 1Q86 2 86 4V23Q86 25 85 27Q84 29 84 30L53 97Q52 97 51 99Q49 100 47 100Z"],
  8: [102, "M51 101Q38 101 29 99Q21 96 15 91Q10 87 8 81Q5 75 5 69Q5 62 9 56Q12 50 18 47Q13 44 11 39Q9 34 9 29Q9 21 13 14Q17 7 26 3Q35 -1 51 -1Q66 -1 75 3Q84 7 88 14Q92 21 92 28Q92 34 90 39Q88 44 84 47Q90 50 93 56Q97 62 97 69Q97 77 92 85Q88 92 78 97Q67 101 51 101ZM51 77Q54 77 56 76Q58 75 59 74Q61 72 61 69Q61 66 59 64Q58 63 56 62Q54 61 51 61Q48 61 46 62Q43 63 42 64Q41 66 41 69Q41 72 42 74Q43 75 46 76Q48 77 51 77ZM51 38Q54 38 56 37Q58 36 59 34Q60 33 60 30Q60 28 59 27Q58 25 56 24Q54 23 51 23Q48 23 46 24Q44 25 43 27Q42 28 42 30Q42 33 43 34Q44 36 46 37Q48 38 51 38Z"],
  9: [98, "M23 100Q21 100 20 99Q19 98 19 97Q19 96 20 96Q20 95 20 95L39 70Q38 70 38 70Q32 69 26 67Q20 65 15 61Q10 57 6 50Q3 44 3 36Q3 29 6 22Q9 15 14 10Q20 5 29 2Q37 -1 48 -1Q59 -1 68 1Q77 4 82 9Q88 13 92 20Q95 26 95 34Q95 41 92 48Q89 54 85 60Q80 66 76 72L57 97Q56 98 55 99Q54 100 51 100ZM49 45Q51 45 53 44Q55 43 57 41Q58 39 58 36Q58 33 57 31Q55 29 53 28Q51 26 49 26Q46 26 44 28Q42 29 41 31Q39 33 39 36Q39 39 41 41Q42 43 44 44Q46 45 49 45Z"],
};

const TEXT = {
  nl: {
    now: "Nu op Radio 2",
    next: "Hierna",
    fact: "Wist je dat",
    left: (n) => (n === 0 ? "De nummer 1!" : `Nog ${n.toLocaleString("nl")} te gaan`),
    pauseTitle: "Even geen Top 2000-nummer",
    pauseText: "Zodra er weer een nummer uit de lijst draait, zie je het hier.",
    stalledTitle: "NPO geeft even geen nummers door",
    stalledText: "De Top 2000 draait gewoon door. Zodra NPO weer nummers doorgeeft, zie je ze hier.",
    offTitle: "De Top 2000 komt eraan",
    offText: (y) => `Vanaf 25 december ${y} op NPO Radio 2`,
    units: ["dagen", "uur", "min"],
    unit: ["dag", "uur", "min"],
    missingTitle: "Geen Top 2000-sensor gevonden",
    missingText: "Voeg de integratie NPO Radio 2 Top 2000 toe, of kies de sensoren in de kaartinstellingen.",
    history: "Posities per jaar",
    isNew: "Nieuw",
    isBack: "Terug",
    description: "Het huidige nummer, fun facts en wat er hierna komt",
    startsIn: (time) => `Begint over ${time}`,
    close: "Sluiten",
    layouts: { full: "Normaal", compact: "Klein, met pop-up" },
    form: {
      layout: "Weergave",
      entity: "Sensor huidig nummer",
      upcoming_entity: "Sensor komende nummers",
      upcoming_count: "Aantal komende nummers",
      show_history: "Posities per jaar tonen",
      show_facts: "Fun facts tonen",
      top2000_colors: "Top 2000-kleuren gebruiken",
    },
    auto: "Leeg laten om automatisch te kiezen",
  },
  en: {
    now: "Now on Radio 2",
    next: "Up next",
    fact: "Did you know",
    left: (n) => (n === 0 ? "The number 1!" : `${n.toLocaleString("en")} to go`),
    pauseTitle: "No Top 2000 song right now",
    pauseText: "The next song from the list will show up here.",
    stalledTitle: "NPO is not sending songs right now",
    stalledText: "The Top 2000 is still on air. Songs show up here as soon as NPO sends them again.",
    offTitle: "The Top 2000 is coming",
    offText: (y) => `From 25 December ${y} on NPO Radio 2`,
    units: ["days", "hours", "min"],
    unit: ["day", "hour", "min"],
    missingTitle: "No Top 2000 sensor found",
    missingText: "Add the NPO Radio 2 Top 2000 integration, or pick the sensors in the card settings.",
    history: "Position per year",
    isNew: "New",
    isBack: "Back",
    description: "The current song, fun facts and what comes next",
    startsIn: (time) => `Starts in ${time}`,
    close: "Close",
    layouts: { full: "Normal", compact: "Small, with pop-up" },
    form: {
      layout: "Layout",
      entity: "Current song sensor",
      upcoming_entity: "Upcoming songs sensor",
      upcoming_count: "Number of upcoming songs",
      show_history: "Show position per year",
      show_facts: "Show fun facts",
      top2000_colors: "Use the Top 2000 colours",
    },
    auto: "Leave empty to choose automatically",
  },
};

const textFor = (hass) => TEXT[(hass?.locale?.language ?? hass?.language ?? "nl").startsWith("nl") ? "nl" : "en"];

const DEFAULTS = { layout: "full", upcoming_count: 3, show_history: true, show_facts: true, top2000_colors: false };
const FACT_SECONDS = 12;
const SVG = "http://www.w3.org/2000/svg";

/** The logo, shown when there is no cover. */
const LOGO = new URL("icon.svg", import.meta.url).href;

const STYLE = `
  :host { display: block; }
  /* Everything follows the theme, unless the Top 2000 colours are turned on */
  ha-card {
    --accent: var(--primary-color); --fill: var(--primary-color);
    --text: var(--primary-text-color); --soft: var(--secondary-text-color);
    --up: var(--success-color, #2e7d32); --down: var(--error-color, #c62828);
    overflow: hidden; container-type: inline-size; height: 100%; color: var(--text);
    font-family: var(--ha-font-family-body, inherit);
  }
  ha-card.top2000 {
    --accent: #ff4b2b; --fill: linear-gradient(90deg, #ff2d78, #ff4b2b, #ffb300);
  }
  [hidden] { display: none !important; }

  .hero {
    display: grid; grid-template-columns: 116px minmax(0, 1fr); gap: 16px;
    padding: 16px; cursor: pointer; text-align: start;
  }
  .hero:focus-visible { outline: 2px solid var(--accent); outline-offset: -2px; border-radius: var(--ha-card-border-radius, 12px); }
  .top2000 .hero, .top2000 .idle {
    --text: #fff; --soft: #e3dcf0; --up: #7df0a5; --down: #ffa3a3; --new: #ffc94d;
    position: relative; isolation: isolate; background: #160a2b; color: #fff;
  }
  .glow { display: none; }
  .top2000 .glow {
    display: block; position: absolute; inset: 0; z-index: -1;
    background: linear-gradient(115deg, #ff2d78 0%, #ff4b2b 45%, #ffb300 100%); opacity: .3;
  }
  .top2000 .hero::before {
    content: ""; position: absolute; inset: 0; z-index: -1;
    background: linear-gradient(90deg, transparent, #160a2b 75%);
  }
  .cover {
    width: 116px; height: 116px; border-radius: 10px; overflow: hidden; background: var(--secondary-background-color);
  }
  .cover img, .thumb img { display: block; width: 100%; height: 100%; object-fit: cover; }
  .cover.logo, .thumb.logo { background: none; border-radius: 0; box-shadow: none; }
  .info { min-width: 0; display: flex; flex-direction: column; justify-content: center; }
  .top { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
  .number { display: block; font-size: 32px; line-height: 1.1; font-weight: 700; font-variant-numeric: tabular-nums; margin-bottom: 4px; }
  svg.number { height: 34px; margin-bottom: 8px; }
  .title {
    margin: 0; font-size: 20px; line-height: 1.2; font-weight: 700; text-wrap: balance;
    display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;
  }
  .artist { margin-top: 4px; font-size: 14px; line-height: 1.35; color: var(--soft); overflow-wrap: anywhere; }

  .trend { font-size: 13px; font-weight: 700; font-variant-numeric: tabular-nums; white-space: nowrap; }
  .hero .trend { align-self: flex-start; padding: 3px 9px; border-radius: 99px; background: color-mix(in srgb, currentColor 14%, transparent); }
  .up { color: var(--up); } .down { color: var(--down); } .same { color: var(--soft); } .new { color: var(--new, var(--accent)); }

  .progress { height: 4px; background: var(--divider-color); }
  .progress div { height: 100%; background: var(--fill); border-radius: 0 4px 4px 0; }

  .body { padding: 14px 16px 16px; display: grid; gap: 16px; }
  .body:not(:has(> :not([hidden]))) { display: none; }
  .label { display: flex; justify-content: space-between; gap: 8px; margin-bottom: 6px; font-size: 12px; color: var(--secondary-text-color); }
  .label b { font-weight: 600; color: var(--primary-text-color); }

  .chart { position: relative; height: 44px; margin: 0 5px; touch-action: pan-y; }
  .chart svg { width: 100%; height: 100%; overflow: visible; display: block; }
  .chart path { fill: none; stroke: var(--accent); stroke-width: 2.5; stroke-linejoin: round; stroke-linecap: round; vector-effect: non-scaling-stroke; }
  .chart path.gap { stroke-width: 2; stroke-dasharray: 1 6; opacity: .7; }
  .dot { position: absolute; width: 6px; height: 6px; margin: -3px; border-radius: 50%; background: var(--accent); box-shadow: 0 0 0 2px var(--ha-card-background, var(--card-background-color, #fff)); transition: transform .15s; pointer-events: none; }
  .dot.now { width: 10px; height: 10px; margin: -5px; }
  .dot.on { transform: scale(1.6); }
  .dot.now.on { transform: scale(1.2); }
  .tip { position: absolute; z-index: 1; margin-top: -12px; padding: 4px 8px; border-radius: 6px; background: var(--primary-text-color); color: var(--ha-card-background, var(--card-background-color, #fff)); font-size: 12px; line-height: 1.3; white-space: nowrap; font-variant-numeric: tabular-nums; opacity: 0; transition: opacity .15s; pointer-events: none; }
  .tip.on { opacity: 1; }
  .years { display: flex; justify-content: space-between; margin-top: 8px; font-size: 12px; font-variant-numeric: tabular-nums; color: var(--secondary-text-color); }
  .years span:last-child { color: var(--primary-text-color); font-weight: 600; }

  .facts { display: grid; }
  .facts p { grid-area: 1 / 1; margin: 0; font-size: 14px; line-height: 1.5; color: var(--primary-text-color); opacity: 0; visibility: hidden; transition: opacity .5s, visibility .5s; }
  .facts p.on { opacity: 1; visibility: visible; }

  ol { list-style: none; margin: 0; padding: 0; }
  li { display: grid; grid-template-columns: 40px minmax(0, 1fr) auto; align-items: center; gap: 12px; padding: 6px 0; }
  .thumb { width: 40px; height: 40px; border-radius: 6px; overflow: hidden; }
  .song { min-width: 0; font-size: 14px; line-height: 1.35; }
  .song div { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .song div:first-child { font-weight: 600; color: var(--primary-text-color); }
  .song div:last-child { font-size: 13px; color: var(--secondary-text-color); }

  .idle { padding: 20px 16px; }
  .idle h2 { margin: 0; font-size: 20px; line-height: 1.25; font-weight: 700; text-wrap: balance; }
  .idle p { margin: 4px 0 0; font-size: 14px; line-height: 1.45; color: var(--soft); }
  .count { display: flex; gap: 22px; margin-top: 18px; }
  .count span { display: block; font-size: 13px; color: var(--soft); }

  .mini {
    display: grid; grid-template-columns: 40px minmax(0, 1fr) auto; align-items: center; gap: 12px;
    width: 100%; height: 100%; min-height: 56px; box-sizing: border-box; padding: 7px 12px; border: 0;
    background: none; color: var(--text); font: inherit; text-align: start; cursor: pointer;
  }
  .mini:focus-visible { outline: 2px solid var(--accent); outline-offset: -2px; border-radius: var(--ha-card-border-radius, 12px); }
  .top2000 .mini {
    --text: #fff; --soft: #e3dcf0; --up: #7df0a5; --down: #ffa3a3; --new: #ffc94d;
    background: linear-gradient(115deg, #4d1645, #5b1c31 45%, #5c3a1f);
  }
  .mini .song div:first-child { color: var(--text); }
  .mini .song div:last-child { color: var(--soft); }

  dialog {
    width: min(460px, calc(100vw - 24px)); max-height: calc(100dvh - 48px); padding: 0; border: 0; overflow: auto;
    background: var(--ha-card-background, var(--card-background-color, #fff)); color: var(--primary-text-color);
    border-radius: var(--ha-card-border-radius, 12px); box-shadow: 0 16px 48px rgb(0 0 0 / .35);
    --ha-card-border-width: 0px; --ha-card-box-shadow: none; overscroll-behavior: contain;
  }
  dialog::backdrop { background: rgb(0 0 0 / .5); }
  .bar { display: flex; align-items: center; justify-content: space-between; padding: 4px 4px 4px 16px; font-family: var(--ha-font-family-body, inherit); font-weight: 600; }
  .bar button { width: 44px; height: 44px; border: 0; border-radius: 50%; background: none; color: inherit; cursor: pointer; }
  .bar button:hover { background: var(--secondary-background-color); }
  .bar button:focus-visible { outline: 2px solid var(--primary-color); outline-offset: -4px; }
  .bar svg { width: 24px; height: 24px; display: block; margin: auto; }

  @container (max-width: 339px) {
    .hero { grid-template-columns: 76px minmax(0, 1fr); gap: 12px; padding: 12px; align-items: center; }
    .cover { width: 76px; height: 76px; }
    .number { font-size: 24px; margin-bottom: 2px; } svg.number { height: 24px; margin-bottom: 6px; }
    .title { font-size: 16px; }
    .artist { font-size: 13px; }
    .body { padding: 12px; }
    .count { gap: 16px; }
  }
  @media (prefers-reduced-motion: reduce) { .facts p { transition: none; } }
`;

/** Create an element. Text is always set as text, never as HTML. */
const el = (tag, className, text) => {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
};

/** A number in the font of the theme, or in the digits of the logo. */
const numberFor = (value, logo, prefix = "") => {
  if (!logo) return el("div", "number", prefix + value);
  const svg = document.createElementNS(SVG, "svg");
  svg.setAttribute("class", "number");
  let x = 0;
  for (const char of String(value)) {
    const digit = DIGITS[char];
    if (!digit) continue;
    const path = document.createElementNS(SVG, "path");
    path.setAttribute("d", digit[1]);
    path.setAttribute("transform", `translate(${x} 0)`);
    path.setAttribute("fill", "#fff");
    svg.append(path);
    x += digit[0];
  }
  svg.setAttribute("viewBox", `0 -2 ${x} 104`);
  svg.setAttribute("role", "img");
  svg.setAttribute("aria-label", String(value));
  return svg;
};

/** Show a cover, or the logo when there is none or it does not load. */
const setCover = (box, url) => {
  const img = el("img");
  img.alt = "";
  img.referrerPolicy = "no-referrer";
  const showLogo = () => {
    img.onerror = null;
    img.src = LOGO;
    box.classList.add("logo");
  };
  img.onerror = showLogo;
  box.classList.remove("logo");
  if (typeof url === "string" && url.startsWith("https://")) img.src = url;
  else showLogo();
  box.replaceChildren(img);
};

/** The change since last year. A song that was not in that list has nothing to compare with. */
const trendOf = (song, text) => {
  if (!song.position) return null;
  const last = song.position_history?.[0];
  if (!last) return ["new", text.isNew];
  if (last.year < new Date().getFullYear() - 1) return ["new", text.isBack];
  const diff = last.position - song.position;
  if (diff > 0) return ["up", `↑ ${diff}`];
  return diff < 0 ? ["down", `↓ ${-diff}`] : ["same", "→"];
};

const setTrend = (node, song, text) => {
  const trend = trendOf(song, text);
  node.hidden = !trend;
  if (trend) [node.className, node.textContent] = [`trend ${trend[0]}`, trend[1]];
};

/** The broadcast runs from 25 December 0:00 to 1 January 0:00, Dutch time (UTC+1). */
const broadcast = (now) => {
  const year = new Date(now + 3600e3).getUTCFullYear();
  const start = Date.UTC(year, 11, 24, 23);
  return { year, start, onAir: now >= start };
};

/** Days, hours and minutes until the start. */
const timeParts = (start) => {
  const minutes = Math.ceil((start - Date.now()) / 60e3);
  return [Math.floor(minutes / 1440), Math.floor(minutes / 60) % 24, minutes % 60];
};

const findSensors = (hass) => {
  const ids = Object.values(hass.entities ?? {})
    .filter((entity) => entity.platform === "npo_top2000")
    .map((entity) => entity.entity_id);
  const upcoming = ids.find((id) => Array.isArray(hass.states[id]?.attributes.songs)) ?? ids.find((id) => id.includes("upcoming"));
  return { current: ids.find((id) => id !== upcoming), upcoming };
};

/** Return the pieces of a smooth line through the points, that never goes above or below them. */
function curve(points) {
  const slopes = points.slice(1).map(([x, y], i) => (y - points[i][1]) / (x - points[i][0]));
  const tangents = points.map((_, i) => {
    const [before, after] = [slopes[i - 1], slopes[i]];
    if (before === undefined || after === undefined) return before ?? after ?? 0;
    return before * after <= 0 ? 0 : (2 * before * after) / (before + after);
  });
  return points
    .slice(1)
    .map(([x, y], before) => {
      const i = before + 1;
      const [fromX, fromY] = points[before];
      const third = (x - fromX) / 3;
      return `M${fromX},${fromY} C${fromX + third},${fromY + tangents[i - 1] * third} ${x - third},${y - tangents[i] * third} ${x},${y}`;
    });
}

class NpoTop2000Card extends HTMLElement {
  static getStubConfig() {
    return { ...DEFAULTS };
  }

  static getConfigForm() {
    const label = (key) => textFor(document.querySelector("home-assistant")?.hass).form[key];
    const sensor = { entity: { filter: { integration: "npo_top2000", domain: "sensor" } } };
    return {
      schema: [
        {
          name: "layout",
          default: "full",
          selector: {
            select: {
              mode: "dropdown",
              options: Object.entries(textFor(document.querySelector("home-assistant")?.hass).layouts).map(
                ([value, name]) => ({ value, label: name })
              ),
            },
          },
        },
        { name: "entity", selector: sensor },
        { name: "upcoming_entity", selector: sensor },
        { name: "upcoming_count", default: DEFAULTS.upcoming_count, selector: { number: { min: 0, max: 20, mode: "slider" } } },
        { name: "show_history", default: true, selector: { boolean: {} } },
        { name: "show_facts", default: true, selector: { boolean: {} } },
        { name: "top2000_colors", default: false, selector: { boolean: {} } },
      ],
      computeLabel: (field) => label(field.name),
      computeHelper: (field) =>
        field.name.endsWith("entity") ? textFor(document.querySelector("home-assistant")?.hass).auto : undefined,
    };
  }

  setConfig(config) {
    const count = Number(config.upcoming_count ?? DEFAULTS.upcoming_count);
    if (!Number.isInteger(count) || count < 0 || count > 20) {
      throw new Error("upcoming_count: 0 - 20");
    }
    if (!["full", "compact", undefined].includes(config.layout)) throw new Error("layout: full, compact");
    this._config = { ...DEFAULTS, ...config, upcoming_count: count };
    this._seen = undefined;
    this._update();
  }

  set hass(hass) {
    this._hass = hass;
    this._update();
  }

  getCardSize() {
    return this._compact ? 1 : 5 + (this._config?.upcoming_count ?? 0);
  }

  getGridOptions() {
    return this._compact
      ? { columns: 6, min_columns: 6, rows: 1, min_rows: 1 }
      : { columns: 12, min_columns: 6, rows: "auto" };
  }

  get _compact() {
    return this._config?.layout === "compact";
  }

  connectedCallback() {
    this._timer = setInterval(() => this._tick(), 1000);
    this._seconds = 0;
  }

  disconnectedCallback() {
    clearInterval(this._timer);
  }

  _tick() {
    if (document.hidden) return;
    this._seconds += 1;
    if (this._seconds % FACT_SECONDS === 0) this._nextFact();
    if (this._seconds % 15 === 0 && this._hass && !this._song) this._compact ? this._renderMini() : this._renderIdle();
  }

  _build() {
    const root = this.attachShadow({ mode: "open" });
    root.innerHTML = `<style>${STYLE}</style><ha-card>
      <button class="mini" type="button" aria-haspopup="dialog" hidden><div class="thumb"></div>
        <div class="song"><div></div><div></div></div><div class="trend"></div></button>
      <div class="full"><div class="hero" role="button" tabindex="0" hidden>
        <div class="glow"></div><div class="cover"></div>
        <div class="info"><div class="top"><div class="place"></div><div class="trend"></div></div>
          <h2 class="title"></h2><div class="artist"></div></div>
      </div>
      <div class="progress" hidden><div></div></div>
      <div class="idle" hidden><div class="glow"></div><h2></h2><p></p><div class="count"></div></div>
      <div class="body">
        <section class="history" hidden><div class="label"><b></b><span class="left"></span></div>
          <div class="chart"></div><div class="years"></div></section>
        <section class="fact" hidden><div class="label"><b></b></div><div class="facts"></div></section>
        <section class="next" hidden><div class="label"><b></b></div><ol></ol></section>
      </div></div></ha-card>
      <dialog><div class="bar"><span>Top 2000</span><button type="button">
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
      </button></div></dialog>`;
    this._ = (selector) => root.querySelector(selector);

    const dialog = this._("dialog");
    this._(".mini").addEventListener("click", () => this._openPopup());
    this._(".bar button").addEventListener("click", () => dialog.close());
    dialog.addEventListener("click", (event) => event.target === dialog && dialog.close());
    // The details of Home Assistant would open behind the pop-up
    dialog.addEventListener("hass-more-info", () => dialog.close());
    dialog.addEventListener("close", () => {
      this._popup?.remove();
      this._popup = undefined;
    });

    const hero = this._(".hero");
    const open = () =>
      this.dispatchEvent(
        new CustomEvent("hass-more-info", { bubbles: true, composed: true, detail: { entityId: this._ids.current } })
      );
    hero.addEventListener("click", open);
    hero.addEventListener("keydown", (event) => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        open();
      }
    });
  }

  _update() {
    if (!this._hass || !this._config) return;
    if (!this.shadowRoot) this._build();

    const found = this._config.entity && this._config.upcoming_entity ? {} : findSensors(this._hass);
    this._ids = {
      current: this._config.entity || found.current,
      upcoming: this._config.upcoming_entity || found.upcoming,
    };
    const current = this._hass.states[this._ids.current];
    const upcoming = this._hass.states[this._ids.upcoming];

    // Home Assistant calls this for every state change, so only draw our own
    const seen = [current, upcoming, textFor(this._hass)];
    if (this._seen?.every((item, index) => item === seen[index])) return;
    this._seen = seen;

    this._("ha-card").classList.toggle("top2000", Boolean(this._config.top2000_colors));
    this._song = current?.attributes.position ? current.attributes : null;
    // What comes next is outdated when NPO stopped sending songs
    this._stalled = Boolean(current?.attributes.stalled);
    this._(".mini").hidden = !this._compact;
    this._(".full").hidden = this._compact;
    if (this._compact) {
      this._renderMini();
      if (this._popup) this._popup.hass = this._hass;
      return;
    }
    this._renderSong();
    this._renderIdle();
    this._renderNext(upcoming?.attributes);
  }

  _openPopup() {
    this._popup = document.createElement("npo-top2000-card");
    this._popup.setConfig({ ...this._config, layout: "full" });
    this._popup.hass = this._hass;
    this._("dialog").append(this._popup);
    this._("dialog").setAttribute("aria-label", "Top 2000");
    this._(".bar button").setAttribute("aria-label", textFor(this._hass).close);
    this._("dialog").showModal();
  }

  _renderMini() {
    const song = this._song;
    const text = textFor(this._hass);
    const [title, details] = this._(".mini .song").children;
    const thumb = this._(".mini .thumb");
    const cover = song?.cover_art_url;
    if (this._miniCover !== cover || !thumb.firstChild) {
      this._miniCover = cover;
      setCover(thumb, cover);
    }
    setTrend(this._(".mini .trend"), song ?? {}, textFor(this._hass));
    if (song) {
      title.textContent = song.title;
      details.textContent = `#${song.position} · ${song.artist}`;
      return;
    }
    const { start, onAir } = broadcast(Date.now());
    const missing = !this._hass.states[this._ids.current];
    title.textContent = missing ? text.missingTitle : onAir ? (this._stalled ? text.stalledTitle : text.pauseTitle) : text.offTitle;
    const next = !this._stalled && this._hass.states[this._ids.upcoming]?.attributes.songs?.[0];
    if (!missing && !onAir) details.textContent = text.startsIn(this._timeLeft(start));
    else if (!missing && next) details.textContent = `${text.next}: #${next.position} ${next.title}`;
    else details.textContent = "NPO Radio 2";
  }

  /** The two largest parts of the time until the start, like "13 uur 5 min". */
  _timeLeft(start) {
    const text = textFor(this._hass);
    const parts = timeParts(start);
    const first = Math.min(parts.findIndex(Boolean), 1);
    return parts
      .map((value, index) => `${value} ${(value === 1 ? text.unit : text.units)[index]}`)
      .slice(first, first + 2)
      .join(" ");
  }

  _renderSong() {
    const song = this._song;
    const text = textFor(this._hass);
    for (const part of [".hero", ".progress"]) this._(part).hidden = !song;
    this._(".history").hidden = !song || !this._config.show_history || !song.position_history?.length;
    this._(".fact").hidden = !song || !this._config.show_facts || !song.fun_fact_1;
    if (!song) return;

    this._(".hero").setAttribute("aria-label", `${text.now}: ${song.position}, ${song.title}, ${song.artist}`);
    this._(".place").replaceChildren(numberFor(song.position, this._config.top2000_colors, "#"));
    this._(".title").textContent = song.title;
    this._(".artist").textContent = [song.artist, song.year].filter(Boolean).join(" · ");
    setTrend(this._(".hero .trend"), song, text);
    if (this._cover !== song.cover_art_url || !this._(".cover").firstChild) {
      this._cover = song.cover_art_url;
      setCover(this._(".cover"), song.cover_art_url);
    }
    this._(".progress div").style.width = `${((2001 - song.position) / 2000) * 100}%`;

    if (!this._(".history").hidden) this._renderHistory(song, text);
    if (!this._(".fact").hidden) {
      this._(".fact b").textContent = text.fact;
      const facts = [song.fun_fact_1, song.fun_fact_2, song.fun_fact_3].filter(Boolean);
      this._(".facts").replaceChildren(...facts.map((fact, index) => el("p", index ? "" : "on", fact)));
      this._seconds = 0;
    }
  }

  _renderHistory(song, text) {
    const year = new Date(song.detected_at ?? Date.now()).getFullYear();
    const points = [...song.position_history].reverse().filter((point) => point.year < year);
    points.push({ year, position: song.position });
    const places = points.map((point) => point.position);
    const [best, worst] = [Math.min(...places), Math.max(...places)];
    const first = points[0].year;
    const x = (point) => (year === first ? 100 : ((point.year - first) / (year - first)) * 100);
    // A few places up or down should not look like a big jump
    const range = Math.max(worst - best, 20);
    const y = (point) => 50 + ((point.position - (best + worst) / 2) / range) * 100;

    const svg = document.createElementNS(SVG, "svg");
    svg.setAttribute("viewBox", "0 0 100 100");
    svg.setAttribute("preserveAspectRatio", "none");
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", points.map((point) => `${point.year}: ${point.position}`).join(", "));
    curve(points.map((point) => [x(point), y(point)])).forEach((d, index) => {
      const line = document.createElementNS(SVG, "path");
      line.setAttribute("d", d);
      // Not in the list for one or more years
      if (points[index + 1].year - points[index].year > 1) line.setAttribute("class", "gap");
      svg.append(line);
    });

    const dots = points.map((point) => {
      const dot = el("div", point === points.at(-1) ? "dot now" : "dot");
      dot.style.left = `${x(point)}%`;
      dot.style.top = `${y(point)}%`;
      return dot;
    });
    const tip = el("div", "tip");
    const chart = this._(".chart");
    const show = (index) => {
      dots.forEach((dot, other) => dot.classList.toggle("on", other === index));
      tip.classList.toggle("on", index >= 0);
      if (index < 0) return;
      const point = points[index];
      tip.textContent = `${point.year}: #${point.position}`;
      tip.style.left = `${x(point)}%`;
      tip.style.top = `${y(point)}%`;
      tip.style.transform = `translate(-${x(point)}%, -100%)`;
    };
    chart.onpointermove = chart.onpointerdown = (event) => {
      const box = chart.getBoundingClientRect();
      const at = ((event.clientX - box.left) / box.width) * 100;
      const distances = points.map((point) => Math.abs(x(point) - at));
      show(distances.indexOf(Math.min(...distances)));
      clearTimeout(this._tipTimer);
    };
    chart.onpointerleave = chart.onpointercancel = (event) => {
      // After a tap there is no pointer left, so give some time to read
      clearTimeout(this._tipTimer);
      this._tipTimer = setTimeout(() => show(-1), event.pointerType === "mouse" ? 0 : 2500);
    };

    this._(".history b").textContent = text.history;
    this._(".left").textContent = text.left(song.position - 1);
    chart.replaceChildren(svg, ...dots, tip);
    this._(".years").replaceChildren(
      ...[points[0], points.at(-1)].map((point) => el("span", "", `${point.year}: #${point.position}`))
    );
  }

  _nextFact() {
    const facts = [...this.shadowRoot?.querySelectorAll(".facts p") ?? []];
    if (facts.length < 2) return;
    const index = facts.findIndex((fact) => fact.classList.contains("on"));
    facts.forEach((fact, other) => fact.classList.toggle("on", other === (index + 1) % facts.length));
  }

  _renderIdle() {
    const idle = this._?.(".idle");
    if (!idle) return;
    idle.hidden = Boolean(this._song);
    if (this._song) return;

    const text = textFor(this._hass);
    const { year, start, onAir } = broadcast(Date.now());
    const missing = !this._hass.states[this._ids.current];
    const counting = !missing && !onAir;
    this._(".idle h2").textContent = missing ? text.missingTitle : onAir ? (this._stalled ? text.stalledTitle : text.pauseTitle) : text.offTitle;
    this._(".idle p").textContent = missing ? text.missingText : onAir ? (this._stalled ? text.stalledText : text.pauseText) : text.offText(year);
    this._(".count").hidden = !counting;
    if (!counting) return;

    const parts = timeParts(start);
    this._(".count").replaceChildren(
      ...parts.map((value, index) => {
        const part = el("div");
        part.hidden = index === 0 && value === 0;
        part.append(numberFor(value, this._config.top2000_colors), el("span", "", (value === 1 ? text.unit : text.units)[index]));
        return part;
      })
    );
  }

  _renderNext(attributes) {
    const songs = this._song || (broadcast(Date.now()).onAir && !this._stalled) ? attributes?.songs ?? [] : [];
    const shown = songs.slice(0, this._config.upcoming_count);
    this._(".next").hidden = !shown.length;
    this._(".next b").textContent = textFor(this._hass).next;
    this._("ol").replaceChildren(
      ...shown.map((song) => {
        const row = el("li");
        const thumb = el("div", "thumb");
        setCover(thumb, song.cover_art_url);
        const names = el("div", "song");
        names.append(el("div", "", `#${song.position} ${song.title}`), el("div", "", song.artist));
        const trend = el("div");
        setTrend(trend, song, textFor(this._hass));
        row.append(thumb, names, trend);
        return row;
      })
    );
  }
}

if (!customElements.get("npo-top2000-card")) {
  customElements.define("npo-top2000-card", NpoTop2000Card);
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: "npo-top2000-card",
    name: "NPO Radio 2 Top 2000",
    description: TEXT[(navigator.language || "nl").startsWith("nl") ? "nl" : "en"].description,
    preview: true,
    documentationURL: "https://github.com/joenivl/ha-top2000",
    getEntitySuggestion: (hass, entityId) =>
      hass.entities?.[entityId]?.platform === "npo_top2000" ? { config: { type: "custom:npo-top2000-card" } } : null,
  });
}
