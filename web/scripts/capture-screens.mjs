import { existsSync, mkdirSync } from "node:fs";
import { join } from "node:path";
import { chromium } from "playwright-core";

const BASE_URL = process.env.BASE_URL || "http://localhost:3005";
const OUT_DIR = join(process.cwd(), "docs", "screens");
mkdirSync(OUT_DIR, { recursive: true });

function findBrowserExecutable() {
  const candidates = [
    "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
    "C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe",
    "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe",
    "C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe",
  ];
  for (const c of candidates) {
    if (existsSync(c)) return c;
  }
  return undefined;
}

async function captureSet(browser, suffix, viewport) {
  const context = await browser.newContext({ viewport });
  const page = await context.newPage();

  // 1. Home
  await page.goto(`${BASE_URL}/`, { waitUntil: "networkidle" });
  await page.screenshot({
    path: join(OUT_DIR, `home-${suffix}.png`),
    fullPage: true,
  });

  // 2. Click "Try a sample document" to populate sessionStorage & visit Report
  await page.getByRole("button", { name: /Try a sample document/i }).click();
  await page.waitForURL(/\/report\/sample-example-streaming-001/);
  await page.waitForLoadState("networkidle");
  await page.waitForTimeout(300);
  await page.screenshot({
    path: join(OUT_DIR, `report-${suffix}.png`),
    fullPage: true,
  });

  // 3. Finding detail
  await page.goto(
    `${BASE_URL}/report/sample-example-streaming-001/finding/f-auto-renewal`,
    { waitUntil: "networkidle" }
  );
  await page.waitForTimeout(300);
  await page.screenshot({
    path: join(OUT_DIR, `finding-${suffix}.png`),
    fullPage: true,
  });

  // 4. Similar cases
  await page.goto(`${BASE_URL}/report/sample-example-streaming-001/cases`, {
    waitUntil: "networkidle",
  });
  await page.waitForTimeout(300);
  await page.screenshot({
    path: join(OUT_DIR, `cases-${suffix}.png`),
    fullPage: true,
  });

  // 5. Case detail
  await page.goto(
    `${BASE_URL}/cases/sample-case-1?fromReport=sample-example-streaming-001`,
    { waitUntil: "networkidle" }
  );
  await page.waitForTimeout(300);
  await page.screenshot({
    path: join(OUT_DIR, `case-detail-${suffix}.png`),
    fullPage: true,
  });

  // 6. Chat — trigger one suggested question to show streamed reply & citation chips
  await page.goto(`${BASE_URL}/report/sample-example-streaming-001/chat`, {
    waitUntil: "networkidle",
  });
  const firstSuggestion = page
    .locator("button", { hasText: "Can I turn off auto-renewal" })
    .first();
  if (await firstSuggestion.isVisible()) {
    await firstSuggestion.click();
    await page.waitForSelector("text=Sources cited", { timeout: 10000 });
    await page.waitForTimeout(200);
  }
  await page.screenshot({
    path: join(OUT_DIR, `chat-${suffix}.png`),
    fullPage: true,
  });

  // 7. Draft
  await page.goto(
    `${BASE_URL}/report/sample-example-streaming-001/draft?finding=f-auto-renewal`,
    { waitUntil: "networkidle" }
  );
  await page.waitForSelector("text=Fields to fill before sending", {
    timeout: 10000,
  });
  await page.waitForTimeout(200);
  await page.screenshot({
    path: join(OUT_DIR, `draft-${suffix}.png`),
    fullPage: true,
  });

  // 8. About
  await page.goto(`${BASE_URL}/about`, { waitUntil: "networkidle" });
  await page.waitForTimeout(200);
  await page.screenshot({
    path: join(OUT_DIR, `about-${suffix}.png`),
    fullPage: true,
  });

  await context.close();
}

async function main() {
  const executablePath = findBrowserExecutable();
  if (!executablePath) {
    throw new Error("Could not find Chrome or Edge executable for Playwright.");
  }
  const browser = await chromium.launch({
    executablePath,
    headless: true,
  });
  try {
    await captureSet(browser, "desktop", { width: 1440, height: 900 });
    await captureSet(browser, "mobile", { width: 390, height: 844 });
  } finally {
    await browser.close();
  }
  console.log("Captured all 16 screenshots in", OUT_DIR);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
