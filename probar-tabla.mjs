import { chromium } from 'playwright';
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';

const browser = await chromium.launch();
try {
  const page = await browser.newPage();
  const errors = [];
  page.on('pageerror', err => errors.push(err.message));
  await page.goto(new URL('./index.html', import.meta.url).href);
  const input = page.locator('#file');
  const rows = page.locator('#fanBody tr');
  const csv = async text => {
    await input.setInputFiles({name:'prueba.csv', mimeType:'text/csv', buffer:Buffer.from(text)});
    await page.waitForFunction(() => document.querySelector('#file').value === '');
  };

  // La misma persona tiene una proyección diferente en cada modelo.
  await input.setInputFiles(fileURLToPath(new URL('./ejemplo.json', import.meta.url)));
  await rows.first().waitFor();
  await page.locator('#search').fill('Luna');
  assert.equal(await rows.count(), 1);
  assert.equal(await rows.locator('.score').first().textContent(), '5.2');
  await page.locator('#copilotTab').click();
  assert.equal(await page.locator('#copilotBody .score').first().textContent(), '4.8');
  assert.equal(await page.locator('#copilotTab').getAttribute('aria-controls'), 'copilotPanel');
  assert.equal(await page.locator('#copilotPanel').isVisible(), true);
  await page.locator('#copilotTab').press('ArrowLeft');
  assert.equal(await page.locator('#fanTab').getAttribute('aria-selected'), 'true');
  assert.equal(await page.evaluate(() => document.activeElement.id), 'fanTab');
  await page.locator('#fanTab').click();
  console.log('OK · modelos separados');

  // Una importación nueva debe eliminar los filtros anteriores.
  await page.locator('#club').selectOption({label:'Puerto'});
  await csv('name,club,gw1,gw3,xpts\n"Reyes, Sol",Costa,0,,');
  assert.equal(await page.locator('#club').inputValue(), '');
  assert.equal(await page.locator('#search').inputValue(), '');
  assert.equal(await rows.count(), 1);
  assert.equal(await rows.locator('.player').textContent(), 'Reyes, Sol');
  assert.deepEqual(await rows.locator('.score').allTextContents(), ['0.0','—','—']);
  assert.equal(await page.locator('#fanEmpty').isVisible(), false);
  console.log('OK · filtros reiniciados, cero y campos vacíos');

  await page.locator('#price').fill('9');
  assert.equal(await rows.count(), 0);
  assert.equal(await page.locator('#fanEmpty').isVisible(), true);
  await page.getByRole('button', {name:'Limpiar filtros'}).click();
  assert.equal(await rows.count(), 1);
  console.log('OK · un precio desconocido no equivale a cero');

  await csv('name,club,gw1');
  assert.match(await page.locator('#status').textContent(), /Importación rechazada/);
  await page.reload();
  assert.equal(await rows.locator('.player').textContent(), 'Reyes, Sol');
  assert.deepEqual(errors, []);
  console.log('OK · un archivo sin filas no sustituye los datos guardados');
} finally {
  await browser.close();
}
