import { chromium } from 'playwright';
import { mkdir, writeFile } from 'node:fs/promises';

const SOURCE_URL = 'https://fplcopilot.com/expected-points';
const OUTPUT = process.env.OUTPUT || 'data/fplcopilot-expected-points.json';

const clean = (value) => String(value ?? '').replace(/\\s+/g, ' ').trim();
const key = (value, index) => {
  const normalized = clean(value).toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_|_$/g, '');
  return normalized || `column_${index + 1}`;
};

async function extractTable(page) {
  return page.evaluate(() => {
    const candidates = [...document.querySelectorAll('table')].map((table) => ({
      table,
      rows: table.querySelectorAll('tbody tr').length,
      text: table.innerText.length
    })).sort((a, b) => (b.rows - a.rows) || (b.text - a.text));
    const table = candidates[0]?.table;
    if (!table) return { headers: [], rows: [] };
    const headers = [...table.querySelectorAll('thead th')].map((cell) => cell.innerText);
    const rows = [...table.querySelectorAll('tbody tr')].map((row) => [...row.querySelectorAll('th,td')].map((cell) => cell.innerText));
    return { headers, rows };
  });
}

async function clickMore(page) {
  const labels = /^(next|previous|load more|show more|more|siguiente|cargar más|ver más)$/i;
  const buttons = page.getByRole('button');
  for (let index = 0; index < await buttons.count(); index += 1) {
    const button = buttons.nth(index);
    const text = clean(await button.innerText().catch(() => ''));
    const disabled = await button.isDisabled().catch(() => true);
    if (!disabled && labels.test(text)) {
      await button.click().catch(() => {});
      await page.waitForTimeout(500);
      return true;
    }
  }
  return false;
}

const browser = await chromium.launch({ headless: true });
try {
  const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
  await page.goto(SOURCE_URL, { waitUntil: 'networkidle', timeout: 60000 });
  await page.waitForTimeout(1500);

  let previous = 0;
  for (let round = 0; round < 80; round += 1) {
    await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
    await page.waitForTimeout(300);
    const current = (await extractTable(page)).rows.length;
    const clicked = await clickMore(page);
    if (!clicked && current === previous) break;
    previous = current;
  }

  const extracted = await extractTable(page);
  if (!extracted.headers.length || !extracted.rows.length) {
    throw new Error('No se encontró una tabla HTML renderizada en la página pública.');
  }

  const headers = extracted.headers.map(key);
  const records = extracted.rows
    .filter((row) => row.some((cell) => clean(cell)))
    .map((row) => Object.fromEntries(headers.map((header, index) => [header, clean(row[index])])))
    .filter((record) => Object.values(record).some(Boolean));

  await mkdir(OUTPUT.substring(0, OUTPUT.lastIndexOf('/')) || '.', { recursive: true });
  await writeFile(OUTPUT, JSON.stringify({
    source: SOURCE_URL,
    scrapedAt: new Date().toISOString(),
    count: records.length,
    records
  }, null, 2) + '\\n');
  console.log(`Saved ${records.length} rows to ${OUTPUT}`);
} finally {
  await browser.close();
}
