// Optional offline UI regression test. Resolve Playwright from the caller's environment.
const assert = require('node:assert/strict');
const { mkdtemp, readFile, rm, writeFile } = require('node:fs/promises');
const { tmpdir } = require('node:os');
const { join } = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium, webkit } = require('playwright');

async function check(engine) {
  const browser = await engine.launch(engine === chromium && process.env.CHROME_CHANNEL
    ? { channel: process.env.CHROME_CHANNEL } : {});
  const dir = await mkdtemp(join(tmpdir(), 'flex-review-'));
  try {
    const page = await browser.newPage({ viewport: { width: 1220, height: 900 }, offline: true });
    page.setDefaultTimeout(10000);
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    async function load(file) {
      await page.goto(pathToFileURL(file).href);
      await page.evaluate(() => document.fonts.ready);
      assert.equal(await page.evaluate(() => [...document.fonts].some(f => f.status === 'error')), false);
    }
    async function save(selector, file) {
      const download = page.waitForEvent('download');
      await page.click(selector);
      await (await download).saveAs(file);
    }
    await load(join(__dirname, '..', 'One UI Sans Flex.html'));
    assert.equal(await page.getAttribute('#wdth', 'min'), '60');
    assert.equal(await page.getAttribute('#wdth', 'max'), '151');
    const presetWidths = await page.evaluate(() => presets.map(([, values]) => values[1]));
    assert(presetWidths.every(w => w >= 60 && w <= 151));
    await page.click('#prev');
    assert.equal(await page.textContent('#specimen'), 'Followers +68\nacges 23569');
    for (const [label, width, weight] of [['Narrow text', '60', '400'], ['Narrow Black', '60', '900'], ['Condensed', '80', '420'], ['Classic wide', '125', '400'], ['Expanded', '151', '540']]) {
      await page.getByRole('button', { name: label, exact: true }).click();
      assert.equal(await page.inputValue('#wdth'), width);
      assert.equal(await page.inputValue('#wght'), weight);
      assert.equal(await page.inputValue('#ROND'), '0');
    }
    await page.click('#prev');
    assert.equal(await page.textContent('#specimen'), 'Open a new\nwindow ·\n1234567890');
    await page.click('#prev');
    assert.equal(await page.textContent('#specimen'), 'Θα ρσ φθ\nФ б в ю Л');
    await page.click('#prev');
    assert.equal(await page.textContent('#specimen'), '½ 3/16 x² H₂O');
    for (const text of ['← → ↔ ✓ ✗\n★ ☆ ♥ ⋯', '1/32 3/32 1/1000', '1 234 · 1 234 · 1 234', 'Œuvre · Æsir · § 12']) {
      await page.click('#prev');
      assert.equal(await page.textContent('#specimen'), text);
    }
    for (let i = 0; i < 8; i++) await page.click('#next');
    await page.click('#reset');
    const latin = await readFile(join(__dirname, '../fonts/OneUISansFlex-Latin.woff2'));
    await page.evaluate(async data => {
      const face = new FontFace('FlexLatin', 'url(data:font/woff2;base64,' + data + ')');
      await face.load();
      document.fonts.add(face);
      const sample = document.createElement('span');
      sample.style.cssText = 'font:48px FlexLatin;white-space:nowrap;position:absolute';
      document.body.append(sample);
      function width(text, features) {
        sample.textContent = text;
        sample.style.fontFeatureSettings = features;
        return sample.getBoundingClientRect().width;
      }
      if (width('office', '"smcp"') !== width('oﬃce', '"smcp"')) throw Error('Small caps');
      if (width('IlIl', '"ss01"') <= width('IlIl', 'normal')) throw Error('Distinct letters');
      const lengths = [60, 62.5, 65, 69, 80, 90, 100, 112, 124, 125, 126, 140, 151].map(value => {
        sample.style.fontVariationSettings = "'wdth' " + value;
        return width('Followers +68', 'normal');
      });
      if (lengths.some((n, i) => i && n <= lengths[i - 1])) throw Error('Width interpolation');
      for (const [legacy, limit] of [[25, lengths[0]], [175, lengths.at(-1)]]) {
        sample.style.fontVariationSettings = "'wdth' " + legacy;
        if (width('Followers +68', 'normal') !== limit) throw Error('Width clamping');
      }
      for (const text of ['½', '⅖', '3/16', '²', '₂']) {
        const advances = [125, 138, 151].map(value => {
          sample.style.fontVariationSettings = "'wdth' " + value;
          return width(text.repeat(4), "'frac' 1");
        });
        if (!(advances[0] < advances[1] && advances[1] < advances[2])) {
          throw Error('Reduced figures ' + text + ' ' + advances);
        }
      }
      for (const wdth of [60, 100, 125, 151]) {
        sample.style.fontVariationSettings = "'wdth' " + wdth;
        const measure = text => width(text, '"frac" 1');
        // At display optical sizes 1 and 3 have different advances. Swap
        // the numerators with a control fraction to compare the same ink.
        for (const sizing of ['auto', 'none']) {
          sample.style.fontOpticalSizing = sizing;
          for (const den of ['32', '1000']) {
            if (measure('1/' + den + ' 3/12') !== measure('3/' + den + ' 1/12')) {
              throw Error('Partial fraction ligature at ' + wdth + ' ' + sizing);
            }
          }
        }
        if (measure('1 234') !== measure('1 234') || measure('1 234') <= measure('1 234')) {
          throw Error('Space widths at ' + wdth);
        }
      }
      sample.remove();
    }, latin.toString('base64'));
    await page.selectOption('#group', 'symbols');
    assert.equal(await page.locator('#atlasGrid button').count(), 9);
    await page.locator('#atlasGrid button').first().click();
    assert.equal(await page.locator('#zoomArt svg').count(), 1);
    assert.equal(await page.textContent('#zoomArt small'), 'New in 1.121');
    assert.match(await page.locator('#zoomArt text').evaluate(e => getComputedStyle(e).fontFamily), /ProofAtlas/);
    await page.click('#closeZoom');
    await page.selectOption('#group', 'all');
    await page.click('#featuresToggle');
    await page.click('#featureSample');
    await page.selectOption('#figures', 'tnum');
    await page.selectOption('#styleFigures', 'onum');
    for (const id of ['smallCaps', 'fractions', 'ligatures', 'zero', 'ss01', 'caps']) await page.click('#' + id);
    await page.evaluate(() => Object.defineProperty(navigator, 'clipboard', {
      value: { writeText: text => { window.cssCopied = text; } }
    }));
    await page.click('#copy');
    const css = await page.evaluate(() => window.cssCopied);
    for (const feature of ['tnum', 'onum', 'smcp', 'case', 'zero', 'ss01', 'frac', 'liga']) {
      assert(css.includes("'" + feature + "' " + (feature === 'liga' ? 0 : 1)));
    }
    await page.click('#auto');
    const settings = selector => page.locator(selector).first().evaluate(e => getComputedStyle(e).fontVariationSettings);
    assert.notEqual(await settings('.clock'), await settings('.setting small'));
    await page.fill('#specimen', 'Office 3/4 · Αθήνα · їі');
    const saved = join(dir, 'copy.html');
    await save('#save', saved);
    // Exercise a saved width below the new limit in the current template.
    const legacy = (await readFile(saved, 'utf8')).replace(/"values":\[([\d.]+),[\d.]+,/, (_, weight) => `"values":[${weight},25,`);
    await writeFile(saved, legacy);
    await load(saved);
    assert.equal(await page.evaluate(() => state.values[1]), 60);
    assert.equal(await page.inputValue('#wdth'), '60');
    assert.equal(await page.innerText('#specimen'), 'Office 3/4 · Αθήνα · їі');
    assert.equal(await page.inputValue('#figures'), 'tnum');
    assert.equal(await page.inputValue('#styleFigures'), 'onum');
    for (const key of ['smallCaps', 'fractions', 'ligatures', 'zero', 'ss01', 'caps', 'auto']) {
      assert.equal(await page.getAttribute('#' + key, 'aria-pressed'), String(key !== 'ligatures'));
    }
    await page.click('#motion');
    await page.waitForFunction(() => document.querySelector('#wght').value === '850');
    await page.click('#motion');
    assert.equal(await page.getAttribute('#motion', 'aria-pressed'), 'false');
    await page.click('#reset');
    for (const width of [1220, 530, 390, 375, 320]) {
      await page.setViewportSize({ width, height: 830 });
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width);
    }
    const copy = join(dir, 'font.woff2');
    await save('#download', copy);
    assert.deepEqual(await readFile(copy), await readFile(join(__dirname, '../fonts/OneUISansFlex-VF.woff2')));
    await load(join(__dirname, '..', 'Private specimen.html'));
    assert.equal(await page.locator('input[type=range]').count(), 6);
    const width = page.locator('input[type=range]').nth(1);
    assert.equal(await width.getAttribute('min'), '60');
    assert.equal(await width.getAttribute('max'), '151');
    await page.click('[data-preset=text]');
    assert.equal(await width.inputValue(), '60');
    await page.click('[data-preset=expanded]');
    assert.equal(await width.inputValue(), '151');
    await page.click('[data-preset=classic]');
    assert.equal(await width.inputValue(), '125');
    await page.click('[data-preset=narrow]');
    assert.equal(await width.inputValue(), '60');
    assert.deepEqual(errors, []);
    console.log(engine.name(), 'passed');
  } finally {
    await browser.close();
    await rm(dir, { recursive: true, force: true });
  }
}
(async () => {
  for (const engine of [chromium, webkit]) await check(engine);
})();
