"""Python port of stars/web-scraper/natal-chart.js using Playwright.

Hits ``astro.cafeastrology.com/natal.php`` with the user's birth data, fills the
form, follows the city autocomplete, submits, and parses the result page into
a structured dict (planets, houses, aspects, prediction paragraphs, ...).

Why Playwright: the original Node scraper used Puppeteer because the site uses
client-side JS for the city autocomplete and form submission. Playwright is
the maintained Python equivalent and ships nice ``page.evaluate`` semantics
that map 1:1 to the Node implementation.

Usage
-----
    from astrotwin.scraper import scrape_natal_chart
    chart = scrape_natal_chart(BirthData(...))
    chart["prediction"]["fullText"]   # ← long text fed to Pipeline A stage 1
"""

from __future__ import annotations

import re
from typing import Any

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright

from .inputs import BirthData

CAFE_URL = "https://astro.cafeastrology.com/natal.php"
USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)
SEX_MAP = {"he": "1", "she": "0", "they": "2"}

# JS that runs in the page context to pull structured data out of the result
# tables. Lifted from natal-chart.js so output shape matches the Node version
# and any prior Cafe Astrology output you already have.
_PARSE_JS = r"""
() => {
  const result = {
    planets: [],
    distribution: { gender: {}, modality: {}, element: {} },
    aspects: [],
    aspectSummary: {},
    birthData: {},
    houses: [],
    prediction: { paragraphs: [], fullText: "" },
  };

  const tables = document.querySelectorAll("table");
  for (const table of tables) {
    const rows = Array.from(table.querySelectorAll("tr"));
    if (rows.length === 0) continue;
    const firstRowText = rows[0]?.innerText?.trim() || "";
    const tableText = table.innerText;

    if (firstRowText.includes("Zodiac") && result.planets.length === 0) {
      for (const row of rows) {
        const cells = Array.from(row.querySelectorAll("td"));
        if (cells.length === 6) {
          const planet = cells[1]?.innerText?.trim();
          const sign = cells[3]?.innerText?.trim();
          const degree = cells[4]?.innerText?.trim();
          const retro = cells[5]?.innerText?.trim();
          if (planet && sign && degree) {
            const entry = { planet, sign, degree };
            if (retro === "R") entry.retrograde = true;
            result.planets.push(entry);
          }
        }
      }
      continue;
    }

    if (tableText.includes("masculine") && tableText.includes("feminine")) {
      for (const row of rows) {
        const cells = Array.from(row.querySelectorAll("td"));
        if (cells.length >= 4) {
          const key1 = cells[0]?.innerText?.trim().toLowerCase();
          const val1 = parseInt(cells[1]?.innerText?.trim()) || 0;
          const key2 = cells[3]?.innerText?.trim().toLowerCase();
          const val2 = cells.length >= 5 ? parseInt(cells[4]?.innerText?.trim()) || 0 : 0;
          if (["masculine", "feminine"].includes(key1)) result.distribution.gender[key1] = val1;
          if (["cardinal", "fixed", "mutable"].includes(key1)) result.distribution.modality[key1] = val1;
          if (["fire", "earth", "air", "water"].includes(key2)) result.distribution.element[key2] = val2;
        }
      }
      continue;
    }

    if (firstRowText.includes("Planet") && tableText.includes("Orb")) {
      for (const row of rows) {
        const cells = Array.from(row.querySelectorAll("td"));
        if (cells.length === 8) {
          const planet1 = cells[1]?.innerText?.trim();
          const aspect = cells[3]?.innerText?.trim();
          const planet2 = cells[5]?.innerText?.trim();
          const orb = cells[6]?.innerText?.trim();
          const value = parseInt(cells[7]?.innerText?.trim());
          const aspectTypes = ["Conjunction", "Sextile", "Trine", "Square", "Opposition"];
          if (planet1 && aspectTypes.includes(aspect)) {
            result.aspects.push({ planet1, aspect, planet2, orb, value });
          }
        }
        if (cells.length === 4) {
          const positive = parseInt(cells[1]?.innerText?.trim());
          const negative = parseInt(cells[2]?.innerText?.trim());
          const total = parseInt(cells[3]?.innerText?.trim());
          if (!isNaN(positive) && !isNaN(negative)) {
            result.aspectSummary = { positive, negative, total };
          }
        }
      }
      continue;
    }

    if (tableText.includes("Timezone") || tableText.includes("Julian day")) {
      for (const row of rows) {
        const cells = Array.from(row.querySelectorAll("td"));
        const texts = cells.map((c) => c.innerText.trim());
        if (texts.length >= 2) {
          const key = texts[0].toLowerCase().replace(/\s+/g, "_");
          if (key === "date") {
            result.birthData.date = texts[1];
            if (texts[2]) result.birthData.dayOfWeek = texts[2];
          } else if (key === "timezone") result.birthData.timezone = texts[1];
          else if (key === "lat") result.birthData.latitude = texts.length >= 3 ? texts[2] : texts[1];
          else if (key === "long") result.birthData.longitude = texts.length >= 3 ? texts[2] : texts[1];
          else if (key === "time") result.birthData.time = texts[1];
          else if (key === "julian_day") result.birthData.julianDay = texts[1];
        }
      }
      continue;
    }

    if (tableText.includes("Ascendant") && tableText.includes("Midheaven") && result.houses.length === 0) {
      for (const row of rows) {
        const cells = Array.from(row.querySelectorAll("td"));
        if (cells.length === 6) {
          const house = cells[1]?.innerText?.trim();
          const sign = cells[3]?.innerText?.trim();
          const degree = cells[4]?.innerText?.trim();
          const houseLabels = ["Ascendant","II","III","IV","V","VI","VII","VIII","IX","Midheaven","XI","XII"];
          if (houseLabels.includes(house) && sign && degree) {
            result.houses.push({ house, sign, degree });
          }
        }
      }
      continue;
    }
  }

  const clean = (text) => (text || "")
    .replace(/\r/g, "\n")
    .replace(/[ \t]+/g, " ")
    .replace(/\n{3,}/g, "\n\n")
    .trim();

  const main = document.querySelector("div.main");
  const mainText = clean(main ? main.innerText : document.body.innerText);
  const sunMatch = mainText.match(/The Sun is in [A-Za-z]+/i);
  let reportText = "";
  if (sunMatch && typeof sunMatch.index === "number") {
    reportText = mainText.slice(sunMatch.index);
  }
  if (reportText) {
    reportText = reportText
      .split(/Your Personal Natal Chart|Back to list of charts|More Free Reports based on this Chart|Copyright Cafe Astrology/i)[0]
      .trim();
    const headingRe = /(?:The Sun is in [A-Za-z]+|The Moon is in [A-Za-z]+|Mercury is in [A-Za-z]+|Venus is in [A-Za-z]+|Mars is in [A-Za-z]+|Jupiter is in [A-Za-z]+|Saturn is in [A-Za-z]+|Uranus in [A-Za-z]+|Neptune is in [A-Za-z]+|Pluto is in [A-Za-z]+|Lilith in [A-Za-z]+|True North Node in [A-Za-z]+)/g;
    const matches = Array.from(reportText.matchAll(headingRe));
    const sections = [];
    for (let i = 0; i < matches.length; i++) {
      const start = matches[i].index;
      const end = i + 1 < matches.length ? matches[i + 1].index : reportText.length;
      const chunk = clean(reportText.slice(start, end));
      if (chunk.length >= 120 && !/print-friendly|compatibility for lovers|site menu|sponsored links|free reports home/i.test(chunk)) {
        sections.push(chunk);
      }
    }
    result.prediction.paragraphs = sections;
    result.prediction.fullText = sections.join("\n\n");
  }
  return result;
}
"""


def scrape_natal_chart(birth: BirthData, headless: bool = True, timeout_ms: int = 30000) -> dict[str, Any]:
    """Scrape Cafe Astrology and return the structured chart dict.

    Raises ``RuntimeError`` with a human-readable message on any scrape failure
    (timeout, missing city, etc.) so the pipeline can record it in the CSV
    instead of crashing the whole run.
    """
    sex = SEX_MAP.get(birth.pronoun.lower(), "2")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless, args=["--no-sandbox"])
        try:
            page = browser.new_page(user_agent=USER_AGENT)
            try:
                page.goto(CAFE_URL, wait_until="networkidle", timeout=timeout_ms)

                page.fill('input[name="name"]', birth.name)
                page.click(f'input[name="sex"][value="{sex}"]')
                page.select_option('select[name="d1month"]', str(birth.month))
                page.select_option('select[name="d1day"]', str(birth.day))
                page.select_option('select[name="d1year"]', str(birth.year))
                page.select_option('select[name="d1hour"]', str(birth.hour))
                page.select_option('select[name="d1min"]', str(birth.minute))

                if birth.unknownTime:
                    page.click('input[name="nohouses"]')

                # Trigger city autocomplete by typing slowly.
                page.click("#cityid")
                page.type("#cityid", birth.city, delay=80)

                try:
                    page.wait_for_function(
                        """() => {
                          const sel = document.querySelector('select[name="citylist"]');
                          return sel && sel.options.length > 1;
                        }""",
                        timeout=10000,
                    )
                except PlaywrightTimeoutError:
                    pass  # fall through; we'll error if no city was found

                city_options = page.evaluate(
                    """() => {
                      const sel = document.querySelector('select[name="citylist"]');
                      if (!sel) return [];
                      return Array.from(sel.options).filter(o => o.value).map(o => o.text);
                    }"""
                )
                if not city_options:
                    raise RuntimeError(f'No cities found matching "{birth.city}"')

                # Pick the first match (parity with the Node version).
                page.evaluate(
                    """() => {
                      const sel = document.querySelector('select[name="citylist"]');
                      if (sel && sel.options.length > 1) {
                        sel.selectedIndex = 1;
                        sel.dispatchEvent(new Event('change', { bubbles: true }));
                      }
                    }"""
                )
                page.wait_for_timeout(1500)

                with page.expect_navigation(wait_until="networkidle", timeout=timeout_ms):
                    page.click('input[type="submit"]')

                data = page.evaluate(_PARSE_JS)
                data["input"] = {
                    "name": birth.name,
                    "pronoun": birth.pronoun,
                    "birthDate": f"{birth.month}/{birth.day}/{birth.year}",
                    "birthTime": "unknown" if birth.unknownTime else f"{birth.hour}:{birth.minute:02d}",
                    "city": city_options[0],
                }
                return data
            finally:
                page.close()
        finally:
            browser.close()


def chart_to_prompt_text(chart: dict[str, Any]) -> str:
    """Flatten the scraped chart into a single text block for the LLM.

    Pipeline A stage 1 expects one user message; we assemble it here so the
    pipeline code stays tiny.
    """
    lines: list[str] = []
    inp = chart.get("input", {})
    if inp:
        lines.append("=== Birth input ===")
        for k, v in inp.items():
            lines.append(f"{k}: {v}")
        lines.append("")
    bd = chart.get("birthData", {})
    if bd:
        lines.append("=== Birth metadata ===")
        for k, v in bd.items():
            lines.append(f"{k}: {v}")
        lines.append("")
    if chart.get("planets"):
        lines.append("=== Planets ===")
        for p in chart["planets"]:
            r = " (R)" if p.get("retrograde") else ""
            lines.append(f"{p['planet']}: {p['sign']} {p['degree']}{r}")
        lines.append("")
    if chart.get("houses"):
        lines.append("=== Houses ===")
        for h in chart["houses"]:
            lines.append(f"{h['house']}: {h['sign']} {h['degree']}")
        lines.append("")
    dist = chart.get("distribution", {})
    if dist:
        lines.append("=== Distribution ===")
        for group_name, group in dist.items():
            if group:
                lines.append(f"{group_name}: " + ", ".join(f"{k}={v}" for k, v in group.items()))
        lines.append("")
    if chart.get("aspects"):
        lines.append("=== Aspects ===")
        for a in chart["aspects"]:
            lines.append(f"{a['planet1']} {a['aspect']} {a['planet2']} (orb {a['orb']}, value {a['value']})")
        lines.append("")
    summary = chart.get("aspectSummary", {})
    if summary:
        lines.append(f"Aspect summary: positive={summary.get('positive')}, "
                     f"negative={summary.get('negative')}, total={summary.get('total')}")
        lines.append("")
    pred_text = (chart.get("prediction") or {}).get("fullText", "")
    if pred_text:
        lines.append("=== Cafe Astrology interpretive report ===")
        lines.append(pred_text)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()
