const { createRequire } = require('node:module');
const { resolve } = require('node:path');

async function checkHeaderFit(page, { header, groups, breakpoints = [], scroll }) {
  const widths = new Set([320, 375, 390, 768, 1024, 1440, 1600, 1920]);
  for (const breakpoint of breakpoints) {
    for (let width = breakpoint - 80; width <= breakpoint + 160; width += 4) {
      widths.add(width);
    }
    widths.add(breakpoint - 1).add(breakpoint).add(breakpoint + 1);
  }

  const failures = [];
  for (const width of [...widths].sort((a, b) => a - b)) {
    await page.setViewportSize({ width, height: 900 });
    const check = await page.evaluate(inspectHeader, { header, groups });
    if (check.length) failures.push({ width, problems: check });
  }
  if (scroll) {
    const {
      mode = 'sticky',
      top = 0,
      initialTop = top,
      pinnedAfter = 0,
      settleMs = 350,
      offsets = [0, 64, 128, 240, 640, 960, 640, 240, 128, 64, 0],
      widths: scrollWidths = [390, 768, 1440, ...breakpoints.flatMap((width) => [width - 1, width, width + 1])],
    } = scroll;
    for (const width of new Set(scrollWidths)) {
      await page.setViewportSize({ width, height: 900 });
      let previousOffset = 0;
      let checkedBelowTop = false;
      for (const offset of offsets) {
        const actualOffset = await page.evaluate((y) => {
          window.scrollTo({ top: y, behavior: 'instant' });
          return window.scrollY;
        }, offset);
        if (actualOffset >= pinnedAfter || offset === 0) {
          const direction = actualOffset > previousOffset ? 'down' : 'up';
          const scrollState = {
            top: actualOffset === 0 ? initialTop : top,
            allowHidden: mode === 'reveal' && direction === 'down',
          };
          await page.waitForTimeout(settleMs);
          const check = await page.evaluate(inspectHeader, { header, groups, scrollState });
          if (check.length) failures.push({ width, scrollY: actualOffset, direction, problems: check });
          checkedBelowTop ||= actualOffset > 0;
        }
        previousOffset = actualOffset;
      }
      if (!checkedBelowTop) failures.push({ width, problems: ['Page did not reach the configured sticky scroll range'] });
    }
  }

  return { widths: widths.size, failures };
}

async function inspectHeader({ header, groups, scrollState }) {
  await document.fonts.ready;
  await new Promise(requestAnimationFrame);
  const root = document.querySelector(header);
  if (!root) return ['Header is missing'];

  const bounds = root.getBoundingClientRect();
  const problems = [];
  const viewport = window.visualViewport;
  const viewportTop = viewport?.offsetTop ?? 0;
  const viewportBottom = viewportTop + (viewport?.height ?? innerHeight);
  if (scrollState?.allowHidden && bounds.bottom <= viewportTop + 1) return problems;
  if (scrollState) {
    const expectedTop = viewportTop + scrollState.top;
    if (Math.abs(bounds.top - expectedTop) > 2 || bounds.bottom > viewportBottom + 1) {
      problems.push(`Header outside its pinned position (top ${Math.round(bounds.top)}, bottom ${Math.round(bounds.bottom)}, expected top ${expectedTop})`);
    }
  }

  const visible = new Map();
  for (const selector of groups) {
    const row = [...root.querySelectorAll(selector)].flatMap((element) => {
      const box = element.getBoundingClientRect();
      if (!box.width || !box.height || getComputedStyle(element).visibility !== 'visible') return [];
      const label = element.getAttribute('aria-label') || element.textContent.trim() || element.className;
      const item = { element, box, label };
      visible.set(element, item);
      return [item];
    });
    const hasTwoRows = row.some(({ box }) => row.some(({ box: other }) => box.bottom <= other.top + 1));
    if (hasTwoRows) problems.push(`Wrapped row: ${selector}`);
  }

  if (visible.size === 0) problems.push('No visible header controls matched');
  const items = [...visible.values()];
  for (const [index, { element, box, label }] of items.entries()) {
    if (box.left < Math.max(0, bounds.left) - 1 || box.right > Math.min(document.documentElement.clientWidth, bounds.right) + 1) {
      problems.push(`Clipped control: ${label}`);
    }
    if (scrollState && (box.top < Math.max(viewportTop, bounds.top) - 1 || box.bottom > Math.min(viewportBottom, bounds.bottom) + 1)) {
      problems.push(`Vertically clipped control: ${label}`);
    } else if (scrollState && element.matches('a[href], button, [role="button"]')) {
      const hit = document.elementFromPoint(box.x + box.width / 2, box.y + box.height / 2);
      if (!element.contains(hit)) problems.push(`Obscured control: ${label}`);
    }
    for (const { box: other, label: otherLabel } of items.slice(index + 1)) {
      const overlapX = Math.min(box.right, other.right) - Math.max(box.left, other.left);
      const overlapY = Math.min(box.bottom, other.bottom) - Math.max(box.top, other.top);
      if (overlapX > 1 && overlapY > 1) problems.push(`Overlapping controls: ${label}, ${otherLabel}`);
    }
  }
  if (document.documentElement.scrollWidth > document.documentElement.clientWidth + 1) problems.push('Document overflows horizontally');
  return problems;
}

async function main() {
  const [url, configurationPath] = process.argv.slice(2);
  if (!url || !configurationPath) throw new Error('Usage: node check-header-fit.cjs <preview URL> <configuration.json>');
  const projectRequire = createRequire(resolve('package.json'));
  const { chromium } = projectRequire('playwright');
  const config = require(resolve(configurationPath));
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    await page.goto(url, { waitUntil: 'domcontentloaded' });
    await page.locator(config.ready ?? config.header).first().waitFor();
    await page.evaluate(() => document.fonts.ready.then(() => true));
    const report = await checkHeaderFit(page, config);
    console.log(JSON.stringify(report, null, 2));
    if (report.failures.length) process.exitCode = 1;
  } finally {
    await browser.close();
  }
}

module.exports = { checkHeaderFit };
if (require.main === module) main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
