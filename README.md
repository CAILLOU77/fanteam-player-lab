# FanTeam Player Lab

Local-first comparison table for FanTeam Projection and FPL Copilot expected points.

## Scrape the public xPts table

The repository includes an on-demand Playwright scraper for the publicly accessible FPL Copilot page. It opens the rendered page in a browser, reads the visible HTML table, and writes a local JSON snapshot. It does not call private APIs, bypass authentication, or run automatically.

```bash
npm install
npx playwright install chromium
npm run scrape:fplcopilot
```

Output: `data/fplcopilot-expected-points.json`

Then open `index.html` and import that JSON. The page stores imported data only in `localStorage`.

## Scope

The table keeps FanTeam scoring and FPL Copilot xPts separate. FanTeam uses its own scoring and weighted horizon; FPL Copilot uses FPL scoring and direct gameweek values. No misleading delta is calculated between them.
