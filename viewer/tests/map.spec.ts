import { expect, test, type Page } from '@playwright/test';

test.beforeEach(async ({ page }) => {
  // Exercise map interactions without automated traffic to public OSM tiles.
  await page.route('https://tile.openstreetmap.org/**', route => route.fulfill({
    contentType: 'image/svg+xml',
    body: '<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256"/>',
  }));
});

async function draw(page: Page) {
  await page.getByRole('button', { name: 'Draw rectangle' }).click();
  const drawingMap = page.getByRole('region', { name: 'Draw scene on map' });
  await expect(drawingMap).toHaveCSS('overflow', 'hidden');
  const map = (await drawingMap.boundingBox())!;
  await page.mouse.move(map.x + map.width * .65, map.y + map.height * .65);
  await page.mouse.down();
  await page.mouse.move(map.x + map.width * .35, map.y + map.height * .35, { steps: 5 });
  await page.mouse.up();
  await expect(page.getByLabel('Scene name')).toBeVisible();
  await expect(page.locator('.leaflet-overlay-pane path')).toHaveCount(1);
  await expect(page.getByRole('region', { name: 'Interactive map' })).toHaveCSS('overflow', 'hidden');
}

test('draw, clear, save, confirm replacement and reopen without search', async ({ page }) => {
  const scenes = new Map();
  let posts = 0;
  await page.route('**/api/search/status', route => route.fulfill({ json: { configured: false } }));
  await page.route('**/api/scenes', async route => {
    if (route.request().method() === 'GET') return route.fulfill({ json: [...scenes.values()] });
    const { name, bounds, replace } = route.request().postDataJSON();
    posts++;
    if (scenes.has(name) && !replace) return route.fulfill({ status: 409, json: { detail: 'Duplicate' } });
    const feature = { properties: { name }, bbox: [bounds.west, bounds.south, bounds.east, bounds.north] };
    scenes.set(name, feature);
    await route.fulfill({ json: feature });
  });
  await page.goto('/');
  await expect(page.getByLabel('Find a place')).toBeDisabled();
  await draw(page);
  await page.getByRole('button', { name: 'Clear selection' }).click();
  await expect(page.locator('.leaflet-overlay-pane path')).toHaveCount(0);
  await draw(page);
  await page.getByLabel('Scene name').fill('Paradise');
  await page.getByRole('button', { name: 'Save', exact: true }).click();
  await expect(page.getByRole('button', { name: /Paradise.*Lat.*Lon/ })).toBeVisible();
  await expect(page.locator('.leaflet-overlay-pane path')).toHaveCount(1);
  await draw(page);
  await page.getByLabel('Scene name').fill('Paradise');
  await page.getByRole('button', { name: 'Save', exact: true }).click();
  await expect(page.getByRole('alert')).toContainText('already exists');
  expect(posts).toBe(2);
  await page.getByRole('button', { name: 'Replace existing scene' }).click();
  await expect(page.getByText('Saved Paradise.')).toBeVisible();
  expect(posts).toBe(3);
  await page.reload();
  await expect(page.locator('.leaflet-overlay-pane path')).toHaveCount(0);
  const initial = await page.locator('.leaflet-tile').first().getAttribute('src');
  await page.getByRole('button', { name: /Paradise.*Lat.*Lon/ }).click();
  await expect(page.locator('.leaflet-overlay-pane path')).toHaveCount(1);
  await expect(page.locator('.leaflet-tile').first()).not.toHaveAttribute('src', initial!);
});

test('trailing debounce, stale responses, Enter, Search, and selecting a suggestion', async ({ page }) => {
  await page.route('**/api/search/status', route => route.fulfill({ json: { configured: true } }));
  await page.route('**/api/scenes', route => route.fulfill({ json: [] }));
  // Ignore abort at the transport layer to simulate a response arriving after cancellation.
  await page.addInitScript(() => {
    const fetchImpl = window.fetch;
    window.fetch = (url, init) => fetchImpl(url, String(url).startsWith('/api/search?') ? { ...init, signal: undefined } : init);
  });
  const calls: string[] = [];
  let releaseOld!: () => void;
  const oldPending = new Promise<void>(resolve => { releaseOld = resolve; });
  await page.route('**/api/search?*', async route => {
    const params = new URL(route.request().url()).searchParams;
    const query = params.get('q');
    calls.push(params.get('mode') + ':' + query);
    if (query === 'Para') await oldPending;
    await route.fulfill({ json: [{ label: query + ' result', lat: 40, lon: -122 }] });
  });
  await page.goto('/');
  await page.clock.install();
  const input = page.getByLabel('Find a place');
  await input.fill('p a');
  await page.clock.runFor(350);
  expect(calls).toEqual([]);
  await input.fill('Par');
  await page.clock.runFor(200);
  await input.fill('Para');
  await page.clock.runFor(200);
  expect(calls).toEqual([]);
  await page.clock.runFor(110);
  await expect.poll(() => calls).toEqual(['autocomplete:Para']);
  await input.fill('Chico');
  await page.clock.runFor(310);
  await expect(page.getByRole('button', { name: 'Chico result' })).toBeVisible();
  const oldResponse = page.waitForResponse(response => response.url().includes('q=Para&'));
  releaseOld();
  await oldResponse;
  await expect(page.getByRole('button', { name: 'Chico result' })).toBeVisible();
  await expect(page.getByRole('button', { name: 'Para result' })).toHaveCount(0);
  await page.getByRole('button', { name: 'Chico result' }).click();
  await expect(page.locator('.leaflet-tile').first()).toHaveAttribute('src', /\/16\//);
  await page.clock.runFor(350);
  expect(calls).toEqual(['autocomplete:Para', 'autocomplete:Chico']);
  await input.fill('Oroville');
  await input.press('Enter');
  await expect(input).toHaveValue('Oroville result');
  await page.clock.runFor(350);
  await input.fill('Butte');
  await page.getByRole('button', { name: 'Search', exact: true }).click();
  await expect(input).toHaveValue('Butte result');
  await page.clock.runFor(350);
  expect(calls).toEqual(['autocomplete:Para', 'autocomplete:Chico', 'search:Oroville', 'search:Butte']);
});
