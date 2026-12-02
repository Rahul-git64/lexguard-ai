import { existsSync, mkdirSync, readFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { chromium } from "playwright-core";

const BASE_URL = process.env.BASE_URL || "http://localhost:3000";
const REPO_ROOT = resolve(process.cwd(), "..");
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

async function analyzeAndScreenshot(page, docFilename, shotName) {
  const text = readFileSync(join(REPO_ROOT, "demo_docs", docFilename), "utf-8");
  await page.goto(`${BASE_URL}/`, { waitUntil: "networkidle" });
  await page.fill("#contract-text", text);
  await page.getByRole("button", { name: /Check these terms/i }).click();
  await page.waitForURL(/\/report\/.+/, { timeout: 15000 });
  await page.waitForSelector('[aria-label^="Risk score"]', { timeout: 10000 });
  await page.waitForTimeout(400);
  await page.screenshot({
    path: join(OUT_DIR, shotName),
    fullPage: true,
  });
  return page.url();
}

async function captureSet(browser, suffix, viewport) {
  const context = await browser.newContext({ viewport });
  const page = await context.newPage();

  // 1. Home
  await page.goto(`${BASE_URL}/`, { waitUntil: "networkidle" });
  await page.waitForTimeout(300);
  await page.screenshot({
    path: join(OUT_DIR, `home-${suffix}.png`),
    fullPage: true,
  });

  // 2. Real Fair, Moderate, and Predatory reports
  await analyzeAndScreenshot(page, "1_fair_streaming_terms.txt", `report-fair-${suffix}.png`);
  await analyzeAndScreenshot(page, "2_moderate_gym_membership.txt", `report-moderate-${suffix}.png`);
  const predatoryUrl = await analyzeAndScreenshot(
    page,
    "3_predatory_bnpl_loan.txt",
    `report-predatory-${suffix}.png`
  );
  // Also keep report-{suffix}.png updated with the predatory real report
  await page.screenshot({
    path: join(OUT_DIR, `report-${suffix}.png`),
    fullPage: true,
  });

  const reportId = predatoryUrl.match(/\/report\/([^/?]+)/)?.[1];

  // 3. Real Finding detail (with sticky section nav + stub guidance badge)
  await page.getByRole("link", { name: /Law, actions/i }).first().click();
  await page.waitForURL(/\/report\/.+\/finding\/.+/, { timeout: 10000 });
  await page.waitForSelector("text=Sample data", { timeout: 10000 });
  await page.waitForTimeout(300);
  await page.screenshot({
    path: join(OUT_DIR, `finding-${suffix}.png`),
    fullPage: true,
  });

  // 4. Similar cases
  await page.goto(`${BASE_URL}/report/${reportId}/cases`, {
    waitUntil: "networkidle",
  });
  await page.waitForTimeout(300);
  await page.screenshot({
    path: join(OUT_DIR, `cases-${suffix}.png`),
    fullPage: true,
  });

  // 5. Case detail (backend stub knows "sample-case")
  await page.goto(
    `${BASE_URL}/cases/sample-case?fromReport=${reportId}`,
    { waitUntil: "networkidle" }
  );
  await page.waitForTimeout(300);
  await page.screenshot({
    path: join(OUT_DIR, `case-detail-${suffix}.png`),
    fullPage: true,
  });

  // 6. Chat (real SSE stub stream)
  await page.goto(`${BASE_URL}/report/${reportId}/chat`, {
    waitUntil: "networkidle",
  });
  await page.fill("#chat-input", "Can I cancel this agreement or challenge the fees?");
  await page.getByRole("button", { name: /Send/i }).click();
  await page.waitForSelector("text=Sample data", { timeout: 15000 });
  await page.waitForTimeout(300);
  await page.screenshot({
    path: join(OUT_DIR, `chat-${suffix}.png`),
    fullPage: true,
  });

  // 7. Draft
  await page.goto(`${BASE_URL}/report/${reportId}/draft`, {
    waitUntil: "networkidle",
  });
  await page.waitForSelector("text=Beta", { timeout: 10000 });
  await page.waitForTimeout(400);
  await page.screenshot({
    path: join(OUT_DIR, `draft-${suffix}.png`),
    fullPage: true,
  });

  // 8. About (16 real clause types)
  await page.goto(`${BASE_URL}/about`, { waitUntil: "networkidle" });
  await page.waitForTimeout(300);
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
  console.log("Captured all real-API screenshots in", OUT_DIR);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
