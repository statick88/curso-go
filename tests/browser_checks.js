async page => {
  const base = new URL('./', page.url()).href;
  const assert = (condition, message) => { if (!condition) throw new Error(message); };
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  const route = ['index.html', 'setup.html', 'lecciones/01-primeros-pasos.html',
    'laboratorios/01-recibo.html', 'lecciones/02-funciones.html',
    'laboratorios/02-pruebas.html', 'lecciones/03-cli.html',
    'laboratorios/03-entradas.html', 'referencias.html', 'about.html', 'license.html'];
  await page.setViewportSize({ width: 1440, height: 1000 });
  let keyboardChecks = 0;
  for (let i = 0; i < route.length; i++) {
    const response = await page.goto(new URL(route[i], base).href);
    assert(response.ok(), `HTTP ${response.status()}: ${route[i]}`);
    assert(await page.locator('main h1').count() === 1, `Título principal: ${route[i]}`);
    if (i < route.length - 1) {
      const href = await page.locator('.nav-page-next a').getAttribute('href');
      assert(new URL(href, page.url()).pathname === new URL(route[i + 1], base).pathname,
        `Siguiente no sigue la ruta: ${route[i]}`);
    }
    for (const summary of await page.locator('main summary').all()) {
      await summary.focus();
      await page.keyboard.press('Enter');
      assert(await summary.evaluate(el => el.parentElement.open), 'No abre con Enter');
      assert(await summary.evaluate(el => getComputedStyle(el).outlineStyle !== 'none'),
        'Foco no visible');
      await page.keyboard.press('Enter');
      assert(!await summary.evaluate(el => el.parentElement.open), 'No cierra con Enter');
      keyboardChecks++;
    }
  }
  assert(keyboardChecks === 6, `Se esperaban seis controles, hubo ${keyboardChecks}`);
  await page.goto(base);
  const search = page.locator('#quarto-search input');
  await search.fill('centavos');
  await page.locator('.aa-Item').first().waitFor({ state: 'visible', timeout: 8000 });
  const searchResults = await page.locator('.aa-Item').count();
  assert(searchResults > 0, 'Búsqueda sin resultados');
  await page.keyboard.press('Escape');
  await search.fill('');
  const theme = page.locator('.quarto-color-scheme-toggle');
  await theme.click();
  assert(await page.locator('body').evaluate(el => el.classList.contains('quarto-dark')),
    'No cambió al tema oscuro');
  await page.waitForFunction(() => getComputedStyle(document.body).backgroundColor === 'rgb(16, 42, 50)');
  await page.screenshot({ path: '.tools/go-desktop-dark.png', fullPage: true });
  await theme.click();
  assert(await page.locator('body').evaluate(el => el.classList.contains('quarto-light')),
    'No restauró el tema claro');
  await page.waitForFunction(() => getComputedStyle(document.body).backgroundColor === 'rgb(251, 253, 252)');
  await page.screenshot({ path: '.tools/go-desktop-light.png', fullPage: true });
  let mobileChecks = 0;
  for (const width of [375, 320]) {
    await page.setViewportSize({ width, height: 844 });
    for (const path of route) {
      await page.goto(new URL(path, base).href);
      const sizes = await page.evaluate(() => ({ viewport: innerWidth,
        page: document.documentElement.scrollWidth }));
      assert(sizes.page <= sizes.viewport + 1, `Desborde ${width}px en ${path}: ${JSON.stringify(sizes)}`);
      mobileChecks++;
    }
  }
  await page.goto(new URL('laboratorios/03-entradas.html', base).href);
  await page.screenshot({ path: '.tools/go-mobile.png', fullPage: true });
  for (const path of ['curso-go.pdf', 'curso-go.epub', 'ejemplos/go.mod',
    'ejemplos/u3/main.go', 'ejemplos/u3/main_test.go']) {
    const response = await page.request.get(new URL(path, page.url()).origin + new URL(path, base).pathname);
    assert(response.ok(), `Descarga no disponible: ${path}`);
  }
  assert(errors.length === 0, `Errores de página: ${errors.join('; ')}`);
  return { pages: route.length, keyboardChecks, searchResults,
    themes: 2, mobileChecks, downloads: 5, errors, base };
}
