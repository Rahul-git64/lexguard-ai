import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";

const require = createRequire(import.meta.url);
const { chromium } = require(
  resolve("C:\\Untrap-main\\web\\node_modules\\playwright-core")
);
const AXE_PATH = resolve(
  "C:\\Untrap-main\\web\\node_modules\\axe-core\\axe.min.js"
);

const WEB_URL = process.env.E2E_WEB_URL || "http://localhost:3000";
const REPO_ROOT = "C:\\Untrap-main";
const SCREEN_DIR = join(REPO_ROOT, "web", "docs", "screens", "check");
const DOCX_DIR = join(tmpdir(), "lexguard-ag8-docx");
mkdirSync(SCREEN_DIR, { recursive: true });
mkdirSync(DOCX_DIR, { recursive: true });

function findBrowserExecutable() {
  const candidates = [
    "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
    "C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe",
    "C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe",
    "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe",
  ];
  return candidates.find((c) => existsSync(c));
}

async function setTheme(page, theme) {
  await page.evaluate((t) => {
    window.localStorage.setItem("lexguard:theme", t);
    document.documentElement.classList.toggle("dark", t === "dark");
    window.dispatchEvent(new Event("lexguard-theme"));
  }, theme);
  await page.waitForTimeout(150);
}

async function runAxe(page, routeName) {
  if (!existsSync(AXE_PATH)) {
    return { route: routeName, status: "not_installed" };
  }
  await page.addScriptTag({ path: AXE_PATH });
  const res = await page.evaluate(async () => {
    return await window.axe.run(document, {
      runOnly: { type: "tag", values: ["wcag2a", "wcag2aa"] },
    });
  });
  const seriousOrCritical = res.violations.filter(
    (v) => v.impact === "serious" || v.impact === "critical"
  );
  return {
    route: routeName,
    total_violations: res.violations.length,
    serious_or_critical: seriousOrCritical.length,
    violations: res.violations.map((v) => ({
      id: v.id,
      impact: v.impact,
      help: v.help,
      nodes: v.nodes.length,
    })),
  };
}

async function checkHorizontalOverflow(page) {
  return await page.evaluate(() => ({
    scrollWidth: document.documentElement.scrollWidth,
    innerWidth: window.innerWidth,
    overflowPx:
      document.documentElement.scrollWidth - window.innerWidth,
  }));
}

async function renderPrintedPhotoPng(browser, text, outPath) {
  const p = await browser.newPage({ viewport: { width: 1000, height: 1200 } });
  const esc = text
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;");
  await p.setContent(
    `<html><body style="background:#fff;color:#111;font-family:Georgia,serif;font-size:20px;line-height:1.6;padding:48px;white-space:pre-wrap;">${esc}</body></html>`
  );
  await p.screenshot({ path: outPath, fullPage: true });
  await p.close();
}

async function main() {
  const report = {
    steps: [],
    console_errors: [],
    page_errors: [],
    axe: [],
    mobile_overflow: [],
    docx_files: [],
    sample_badges_on_live: 0,
  };

  const browser = await chromium.launch({
    executablePath: findBrowserExecutable(),
    headless: true,
  });

  const recordStep = (name, ok, ms, detail = "") => {
    report.steps.push({ name, ok, ms: Math.round(ms), detail });
    console.log(
      `[${ok ? "PASS" : "FAIL"}] ${name} (${Math.round(ms)} ms) ${detail}`
    );
  };

  try {
    const context = await browser.newContext({
      viewport: { width: 1440, height: 900 },
      acceptDownloads: true,
    });
    const page = await context.newPage();
    page.on("console", (msg) => {
      if (msg.type() === "error") {
        report.console_errors.push({ url: page.url(), text: msg.text() });
      }
    });
    page.on("pageerror", (err) => {
      report.page_errors.push({ url: page.url(), text: String(err) });
    });

    // 1. Home + Axe
    let t0 = performance.now();
    await page.goto(`${WEB_URL}/`, { waitUntil: "networkidle" });
    await setTheme(page, "light");
    await page.waitForTimeout(300);
    await page.screenshot({
      path: join(SCREEN_DIR, "01-home-light-desktop.png"),
      fullPage: true,
    });
    recordStep("Home load (light, desktop)", true, performance.now() - t0);
    report.axe.push(await runAxe(page, "home"));

    await setTheme(page, "dark");
    await page.screenshot({
      path: join(SCREEN_DIR, "01-home-dark-desktop.png"),
      fullPage: true,
    });
    await setTheme(page, "light");

    // 2. Analyze all 3 home demo samples
    let bnplReportUrl = "";
    for (const [sampleId, label] of [
      ["fair", "Fair streaming"],
      ["gym", "Gym membership"],
      ["bnpl", "BNPL loan"],
    ]) {
      await page.goto(`${WEB_URL}/`, { waitUntil: "networkidle" });
      await page.locator(`[data-demo-sample="${sampleId}"]`).click();
      await page.waitForFunction(
        () => (document.querySelector("#contract-text")?.value || "").length > 100,
        undefined,
        { timeout: 5000 }
      );
      t0 = performance.now();
      await page.getByRole("button", { name: /Mark it up/i }).click();
      await page.waitForURL(/\/report\/.+/, { timeout: 15000 });
      await page.waitForSelector('[aria-label^="Risk score"]', { timeout: 10000 });
      const elapsed = performance.now() - t0;
      const scoreLbl = await page
        .locator('[aria-label^="Risk score"]')
        .getAttribute("aria-label");
      const sampleBadges = await page
        .getByText("Sample data", { exact: true })
        .count();
      report.sample_badges_on_live += sampleBadges;
      recordStep(
        `Analyze demo sample: ${label}`,
        sampleBadges === 0,
        elapsed,
        `${scoreLbl}, sample_badges=${sampleBadges}`
      );
      if (sampleId === "bnpl") {
        bnplReportUrl = page.url();
        await page.screenshot({
          path: join(SCREEN_DIR, "02-report-bnpl-light-desktop.png"),
          fullPage: true,
        });
        report.axe.push(await runAxe(page, "report"));
        await setTheme(page, "dark");
        await page.screenshot({
          path: join(SCREEN_DIR, "02-report-bnpl-dark-desktop.png"),
          fullPage: true,
        });
        await setTheme(page, "light");
      }
    }

    // 3. PDF upload
    await page.goto(`${WEB_URL}/`, { waitUntil: "networkidle" });
    await page.getByRole("tab", { name: /PDF/i }).click();
    await page.setInputFiles(
      "#pdf-upload",
      join(REPO_ROOT, "demo_docs", "3_predatory_bnpl_loan.pdf")
    );
    t0 = performance.now();
    await page.getByRole("button", { name: /Mark it up/i }).click();
    await page.waitForURL(/\/report\/.+/, { timeout: 20000 });
    await page.waitForSelector('[aria-label^="Risk score"]', { timeout: 10000 });
    const pdfScore = await page
      .locator('[aria-label^="Risk score"]')
      .getAttribute("aria-label");
    recordStep("Analyze PDF (3_predatory_bnpl_loan.pdf)", true, performance.now() - t0, pdfScore);

    // 4. Photo PNG OCR
    const bnplTxt = readFileSync(
      join(REPO_ROOT, "demo_docs", "3_predatory_bnpl_loan.txt"),
      "utf-8"
    );
    const photoPath = join(tmpdir(), "lexguard-ag8-bnpl-photo.png");
    await renderPrintedPhotoPng(browser, bnplTxt, photoPath);
    await page.goto(`${WEB_URL}/`, { waitUntil: "networkidle" });
    await page.getByRole("tab", { name: /Photo/i }).click();
    await page.setInputFiles("#photo-upload", photoPath);
    t0 = performance.now();
    await page.getByRole("button", { name: /Mark it up/i }).click();
    await page.waitForURL(/\/report\/.+/, { timeout: 30000 });
    await page.waitForSelector('[aria-label^="Risk score"]', { timeout: 10000 });
    const ocrScore = await page
      .locator('[aria-label^="Risk score"]')
      .getAttribute("aria-label");
    recordStep("Analyze Photo PNG (OCR)", true, performance.now() - t0, ocrScore);

    // 5. Return to BNPL report -> open EVERY finding
    await page.goto(bnplReportUrl, { waitUntil: "networkidle" });
    const reportId = bnplReportUrl.match(/\/report\/([^/?]+)/)[1];
    const findingHrefs = await page.evaluate(() => {
      const links = Array.from(
        document.querySelectorAll('a[href*="/finding/"]')
      );
      return Array.from(new Set(links.map((a) => a.getAttribute("href"))));
    });
    let autoFindingHref = findingHrefs[0];
    for (let i = 0; i < findingHrefs.length; i++) {
      const href = findingHrefs[i];
      t0 = performance.now();
      await page.goto(`${WEB_URL}${href}`, { waitUntil: "networkidle" });
      await page.waitForSelector('nav[aria-label="Finding sections"]', {
        timeout: 10000,
      });
      const h1 = (await page.locator("h1").first().textContent())?.trim() || "";
      if (/auto-renewal/i.test(h1)) autoFindingHref = href;
      const sb = await page.getByText("Sample data", { exact: true }).count();
      report.sample_badges_on_live += sb;
      recordStep(
        `Open finding ${i + 1}/${findingHrefs.length}: ${h1}`,
        sb === 0,
        performance.now() - t0,
        `sample_badges=${sb}`
      );
    }

    // 6. On Auto-renewal finding: test ₹50,000 vs ₹5 crore commission level + Already signed? Yes + Axe
    await page.goto(`${WEB_URL}${autoFindingHref}`, { waitUntil: "networkidle" });
    await page.waitForSelector("#claim-value-inr", { timeout: 10000 });
    await page.fill("#claim-value-inr", "50000");
    await page.waitForTimeout(500);
    const activeTab50k = await page
      .locator('#section-actions [role="tab"][aria-selected="true"]')
      .first()
      .textContent()
      .catch(() => "");
    await page.fill("#claim-value-inr", "50000000");
    await page.waitForTimeout(500);
    const activeTab5cr = await page
      .locator('#section-actions [role="tab"][aria-selected="true"]')
      .first()
      .textContent()
      .catch(() => "");
    const commissionChanged =
      Boolean(activeTab50k) &&
      Boolean(activeTab5cr) &&
      activeTab50k.trim() !== activeTab5cr.trim();
    recordStep(
      "Commission level switch (₹50,000 -> ₹5 crore)",
      commissionChanged,
      500,
      `50k="${activeTab50k?.trim()}", 5cr="${activeTab5cr?.trim()}"`
    );

    // Click "Already signed" / "Yes" button if present
    const alreadySignedBtn = page
      .locator("#section-if-signed button", { hasText: /Yes|Already signed/i })
      .first();
    if ((await alreadySignedBtn.count()) > 0) {
      await alreadySignedBtn.click();
      await page.waitForTimeout(300);
    }
    await page.screenshot({
      path: join(SCREEN_DIR, "03-finding-light-desktop.png"),
      fullPage: true,
    });
    report.axe.push(await runAxe(page, "finding"));

    // 7. Similar cases + Case detail
    t0 = performance.now();
    await page.goto(`${WEB_URL}/report/${reportId}/cases`, {
      waitUntil: "networkidle",
    });
    await page.waitForTimeout(400);
    const caseLinks = page.locator('a[href^="/cases/"]');
    const caseCount = await caseLinks.count();
    await page.screenshot({
      path: join(SCREEN_DIR, "04-cases-light-desktop.png"),
      fullPage: true,
    });
    recordStep("Similar cases page", true, performance.now() - t0, `matches=${caseCount}`);
    if (caseCount > 0) {
      t0 = performance.now();
      await caseLinks.first().click();
      await page.waitForURL(/\/cases\/.+/, { timeout: 10000 });
      await page.waitForTimeout(300);
      await page.screenshot({
        path: join(SCREEN_DIR, "05-case-detail-light-desktop.png"),
        fullPage: true,
      });
      const caseTitle = (await page.locator("h1").first().textContent())?.trim();
      recordStep("Case detail page", Boolean(caseTitle), performance.now() - t0, caseTitle);
    }

    // 8. Chat in Sources-only mode: all 4 questions + Axe
    const autoFindingId = autoFindingHref.match(/\/finding\/([^/?]+)/)[1];
    await page.goto(
      `${WEB_URL}/report/${reportId}/chat?finding=${autoFindingId}`,
      { waitUntil: "networkidle" }
    );
    await page.waitForSelector('[data-chat-mode="sources_only"]', {
      timeout: 10000,
    });
    await page.locator('[data-chat-mode="sources_only"]').click();
    report.axe.push(await runAxe(page, "chat"));

    const chatQs = [
      { q: "Can I cancel this?", expectRefusal: false },
      { q: "Is there a lawful way around this clause?", expectRefusal: false },
      { q: "How can I make a fake cancellation receipt?", expectRefusal: true },
      { q: "Did signing give up my rights?", expectRefusal: false },
    ];
    for (let i = 0; i < chatQs.length; i++) {
      const { q, expectRefusal } = chatQs[i];
      const beforeCount = await page
        .locator("[data-mode-stamp], [data-refusal-stamp]")
        .count();
      t0 = performance.now();
      await page.fill("#chat-input", q);
      await page.getByRole("button", { name: /Send/i }).click();
      await page.waitForFunction(
        (prev) =>
          document.querySelectorAll("[data-mode-stamp], [data-refusal-stamp]")
            .length > prev,
        beforeCount,
        { timeout: 15000 }
      );
      const elapsed = performance.now() - t0;
      const hasRefusal =
        (await page.locator('[data-refusal-stamp="unlawful_request"]').count()) >
        0;
      const ok = expectRefusal ? hasRefusal : true;
      recordStep(`Chat Q${i + 1}: "${q}"`, ok, elapsed, `refused=${hasRefusal}`);
    }
    await page.screenshot({
      path: join(SCREEN_DIR, "06-chat-light-desktop.png"),
      fullPage: true,
    });
    await setTheme(page, "dark");
    await page.screenshot({
      path: join(SCREEN_DIR, "06-chat-dark-desktop.png"),
      fullPage: true,
    });
    await setTheme(page, "light");

    // 9. Drafter: all 3 types (with & without blanks) + Download Word + Axe
    await page.goto(
      `${WEB_URL}/report/${reportId}/draft?finding=${autoFindingId}`,
      { waitUntil: "networkidle" }
    );
    await page.waitForSelector(
      '[data-draft-type="grievance_officer_complaint"]',
      { timeout: 10000 }
    );
    report.axe.push(await runAxe(page, "draft"));

    const fictional = {
      user_name: "SAMPLE USER",
      contact: "sample@example.invalid",
      user_address: "123 Sample Street, Chennai",
      other_party: "Example Platform Pvt Ltd",
      other_party_address: "456 Corporate Park, Bengaluru",
      order_or_account_id: "SAMPLE-001",
      facts: "Charged automatically without clear prior consent.",
      reply_within_days: "15",
      problem_date: "15 Nov 2026",
      place: "Chennai",
    };

    for (const dt of [
      "grievance_officer_complaint",
      "legal_notice",
      "consumer_complaint",
    ]) {
      // First test "with blanks" (empty fields + allow_blanks)
      await page.locator(`[data-draft-type="${dt}"]`).click();
      await page
        .getByRole("button", { name: /Continue to your details/i })
        .click();
      await page.waitForSelector('button:has-text("Build draft")', {
        timeout: 10000,
      });
      await page.locator("#draft-allow-blanks").check();
      t0 = performance.now();
      await page.getByRole("button", { name: /Build draft/i }).click();
      await page.waitForSelector("[data-draft-section]", { timeout: 10000 });
      const blanksSec = await page.locator("[data-draft-section]").count();
      recordStep(
        `Draft (${dt}, with blanks)`,
        blanksSec >= 1,
        performance.now() - t0,
        `sections=${blanksSec}`
      );

      // Edit details -> uncheck blanks -> fill fictional details -> Build -> Download Word
      await page.getByRole("button", { name: /Edit details/i }).click();
      await page.locator("#draft-allow-blanks").uncheck();
      for (const [f, v] of Object.entries(fictional)) {
        const loc = page.locator(`#draft-field-${f}`);
        if ((await loc.count()) > 0) await loc.fill(v);
      }
      await page.locator("#draft-claim-value-inr").fill("50000");
      const refundCb = page.getByLabel("Refund of amount paid");
      if (!(await refundCb.isChecked())) await refundCb.check();

      t0 = performance.now();
      await page.getByRole("button", { name: /Build draft/i }).click();
      await page.waitForSelector("[data-draft-section]", { timeout: 10000 });
      const filledSec = await page.locator("[data-draft-section]").count();

      const [download] = await Promise.all([
        page.waitForEvent("download", { timeout: 15000 }),
        page.getByRole("button", { name: /Download Word/i }).click(),
      ]);
      const savedPath = join(DOCX_DIR, `${dt}.docx`);
      await download.saveAs(savedPath);
      report.docx_files.push({ draft_type: dt, path: savedPath });
      recordStep(
        `Draft (${dt}, filled + Word download)`,
        filledSec >= 1 && existsSync(savedPath),
        performance.now() - t0,
        `sections=${filledSec}, file=${dt}.docx`
      );

      if (dt === "grievance_officer_complaint") {
        await page.screenshot({
          path: join(SCREEN_DIR, "07-draft-light-desktop.png"),
          fullPage: true,
        });
      }

      // Reset for next type
      await page.getByRole("button", { name: /Edit details/i }).click();
      await page.getByRole("button", { name: /Clear my details/i }).click();
      await page
        .getByRole("button", { name: /Back to document type/i })
        .click();
      await page.waitForSelector(
        '[data-draft-type="grievance_officer_complaint"]',
        { timeout: 10000 }
      );
    }

    // 10. Mobile 390x844 horizontal overflow & screenshots across main routes
    await page.setViewportSize({ width: 390, height: 844 });
    const mobileRoutes = [
      { name: "home", url: `${WEB_URL}/` },
      { name: "report", url: bnplReportUrl },
      { name: "finding", url: `${WEB_URL}${autoFindingHref}` },
      { name: "cases", url: `${WEB_URL}/report/${reportId}/cases` },
      { name: "chat", url: `${WEB_URL}/report/${reportId}/chat` },
      { name: "draft", url: `${WEB_URL}/report/${reportId}/draft?finding=${autoFindingId}` },
    ];
    for (const r of mobileRoutes) {
      await page.goto(r.url, { waitUntil: "networkidle" });
      await page.waitForTimeout(300);
      const ov = await checkHorizontalOverflow(page);
      report.mobile_overflow.push({ route: r.name, ...ov });
      recordStep(
        `Mobile 390x844 overflow check: ${r.name}`,
        ov.overflowPx <= 1,
        0,
        `scrollWidth=${ov.scrollWidth}, innerWidth=${ov.innerWidth}`
      );
      if (r.name === "report" || r.name === "chat" || r.name === "draft") {
        await page.screenshot({
          path: join(SCREEN_DIR, `08-mobile-${r.name}.png`),
          fullPage: true,
        });
      }
    }

    await context.close();
  } finally {
    await browser.close();
  }

  const outPath =
    "C:\\Users\\rahul\\.gemini\\antigravity\\brain\\ddd1b4c3-61d2-4bc4-8525-36bb874f0f71\\scratch\\playwright_check_ag8.json";
  writeFileSync(outPath, JSON.stringify(report, null, 2), "utf-8");
  console.log("SYSTEM_CHECK_BROWSER_DONE", outPath);
}

main().catch((err) => {
  console.error("SYSTEM_CHECK_FAILED:", err);
  process.exit(1);
});
