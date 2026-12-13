import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";

const require = createRequire(import.meta.url);
const { chromium } = require(resolve(process.cwd(), "node_modules/playwright-core"));

const WEB_URL = process.env.E2E_WEB_URL || "http://localhost:3000";
const API_URL = process.env.E2E_API_URL || "http://127.0.0.1:8000";
const REPO_ROOT = resolve(process.cwd(), "..");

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

async function renderPrintedPhotoPng(browser, text, outPath) {
  const page = await browser.newPage({ viewport: { width: 1000, height: 1200 } });
  const escaped = text
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;");
  await page.setContent(`
    <html>
      <body style="background:#ffffff;color:#111111;font-family:Georgia,serif;font-size:20px;line-height:1.6;padding:48px;white-space:pre-wrap;">${escaped}</body>
    </html>
  `);
  await page.screenshot({ path: outPath, fullPage: true });
  await page.close();
}

async function run() {
  // 1. Verify real backend endpoints are up
  const healthRes = await fetch(`${API_URL}/api/v2/health`);
  assert.equal(healthRes.status, 200, "Backend /api/v2/health must return 200");
  const configRes = await fetch(`${API_URL}/api/v2/config`);
  assert.equal(configRes.status, 200, "Backend /api/v2/config must return 200");
  const config = await configRes.json();
  const ctRes = await fetch(`${API_URL}/api/v2/knowledge/clause-types`);
  assert.equal(ctRes.status, 200, "Backend /api/v2/knowledge/clause-types must return 200");
  const clauseTypes = await ctRes.json();
  assert.ok(clauseTypes.length >= 16, `Expected >=16 clause types, got ${clauseTypes.length}`);
  console.log(`[PASS] Real backend ready (${clauseTypes.length} clause types, llm_modes=${config.llm_modes.join(",")})`);

  const executablePath = findBrowserExecutable();
  assert.ok(executablePath, "Chrome or Edge executable not found");

  const browser = await chromium.launch({ executablePath, headless: true });

  try {
    const context = await browser.newContext({ viewport: { width: 1280, height: 860 } });
    const page = await context.newPage();

    // 2. Home page + Private mode visibility matches /config
    await page.goto(`${WEB_URL}/`, { waitUntil: "networkidle" });
    await page.waitForTimeout(300);
    const hasLocal = config.llm_modes.includes("local");
    const privateToggleCount = await page.locator("#private-mode-switch").count();
    assert.equal(
      privateToggleCount > 0,
      hasLocal,
      `Private mode toggle visibility (${privateToggleCount > 0}) must match /config llm_modes (${hasLocal})`
    );

    // Demo sample buttons load text into #contract-text without leaving home
    assert.equal(
      await page.locator("[data-demo-sample]").count(),
      3,
      "Home page must show 3 demo sample buttons"
    );
    await page.locator('[data-demo-sample="fair"]').click();
    await page.waitForFunction(
      () => (document.querySelector("#contract-text")?.value || "").length > 100,
      undefined,
      { timeout: 5000 }
    );
    console.log(`[PASS] Home loaded; Private mode toggle visible=${privateToggleCount > 0} (matches /config); 3 demo sample buttons work`);

    // 3. 422 refusal check (not_a_contract)
    await page.fill("#contract-text", "Hello there, what is the weather like in Chennai today?");
    await page.getByRole("button", { name: /Mark it up/i }).click();
    await page.waitForSelector('main [role="alert"]', { timeout: 10000 });
    const alertText = await page.locator('main [role="alert"]').textContent();
    assert.ok(
      alertText && alertText.toLowerCase().includes("doesn't look like a contract"),
      `Expected friendly not_a_contract refusal, got: ${alertText}`
    );
    console.log("[PASS] 422 refusal renders friendly message");

    // 4. Smoke test: analyze demo_docs/3_predatory_bnpl_loan.txt -> Report -> Finding -> Chat -> Draft
    const bnplTxt = readFileSync(join(REPO_ROOT, "demo_docs", "3_predatory_bnpl_loan.txt"), "utf-8");
    await page.fill("#contract-text", bnplTxt);
    await page.getByRole("button", { name: /Mark it up/i }).click();
    await page.waitForURL(/\/report\/.+/, { timeout: 15000 });
    await page.waitForSelector('[aria-label^="Risk score"]', { timeout: 10000 });

    const scoreLabel = await page.locator('[aria-label^="Risk score"]').getAttribute("aria-label");
    assert.ok(scoreLabel && /\d+ out of 100/.test(scoreLabel), `Expected numeric risk score, got ${scoreLabel}`);

    // Real analyze must NOT display Sample data badge on report header
    const reportSampleBadges = await page.getByText("Sample data", { exact: true }).count();
    assert.equal(reportSampleBadges, 0, "Real /analyze report must not show Sample data badge");
    console.log(`[PASS] Predatory BNPL .txt analyzed -> ${scoreLabel} (no Sample data badge)`);

    const reportUrl = page.url();

    // Open Auto-renewal trap finding -> verify REAL guidance (stub: false, PENDING CHECK stamp, official source link)
    const autoRenewalLink = page
      .locator('a', { hasText: /Auto-renewal trap/i })
      .first();
    await autoRenewalLink.click();
    await page.waitForURL(/\/report\/.+\/finding\/.+/, { timeout: 10000 });
    await page.waitForSelector('nav[aria-label="Finding sections"]', { timeout: 10000 });
    const navText = await page.locator('nav[aria-label="Finding sections"]').textContent();
    for (const label of ["Clause", "Laws", "What you can do", "If you signed", "Tips", "Cases"]) {
      assert.ok(navText?.includes(label), `Finding section nav missing "${label}"`);
    }
    await page.waitForSelector('#section-laws >> text=PENDING CHECK', { timeout: 10000 });
    const lawLinks = page.locator('#section-laws a', { hasText: /Official source/i });
    const lawLinkCount = await lawLinks.count();
    assert.ok(lawLinkCount >= 1, "Expected at least one real law card with an Official source link");
    const firstLawHref = await lawLinks.first().getAttribute("href");
    assert.ok(
      firstLawHref && firstLawHref.startsWith("https://") && !firstLawHref.includes("example.invalid"),
      `Expected official https source link, got: ${firstLawHref}`
    );
    const lawSampleBadges = await page.locator('#section-laws').getByText("Sample data", { exact: true }).count();
    assert.equal(lawSampleBadges, 0, "Real guidance (#section-laws) must not show Sample data badge when stub is false");

    // Cases section is now REAL (stub: false): assert no Sample data badge AND (at least one result OR the empty-library note)
    await page.waitForFunction(
      () => {
        const sec = document.querySelector("#section-cases");
        if (!sec) return false;
        const hasCaseLink = sec.querySelectorAll('a[href^="/cases/"]').length > 0;
        const hasEmptyNote = (sec.textContent || "").includes(
          "No close matches in our library for this clause."
        );
        return hasCaseLink || hasEmptyNote;
      },
      undefined,
      { timeout: 10000 }
    );
    const casesSampleBadges = await page
      .locator("#section-cases")
      .getByText("Sample data", { exact: true })
      .count();
    assert.equal(
      casesSampleBadges,
      0,
      "Real cases (#section-cases) must not show Sample data badge when stub is false"
    );
    const findingCaseLinks = await page
      .locator('#section-cases a[href^="/cases/"]')
      .count();
    const findingCasesText = (await page.locator("#section-cases").textContent()) || "";
    const hasEmptyNote = findingCasesText.includes(
      "No close matches in our library for this clause."
    );
    assert.ok(
      findingCaseLinks >= 1 || hasEmptyNote,
      "Expected either >=1 real case result or the honest empty-library note in #section-cases"
    );
    // Also verify /api/v2/cases/search directly reports stub === false
    const caseSearchRes = await fetch(`${API_URL}/api/v2/cases/search`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query: "auto renewal debit", top_k: 3 }),
    });
    assert.equal(caseSearchRes.status, 200, "/api/v2/cases/search must return 200");
    const caseSearchJson = await caseSearchRes.json();
    assert.equal(caseSearchJson.stub, false, "/api/v2/cases/search must return stub === false");
    assert.ok(
      (Array.isArray(caseSearchJson.results) && caseSearchJson.results.length >= 1) ||
        caseSearchJson.note === "No close matches in our library for this clause.",
      `Unexpected /cases/search payload: ${JSON.stringify(caseSearchJson)}`
    );
    console.log(
      `[PASS] Auto-renewal finding shows real laws (${lawLinkCount} official links, PENDING CHECK) & real cases (stub=false, ${findingCaseLinks} matches${hasEmptyNote ? ", honest empty note" : ""})`
    );

    // Go back to report and open Data selling -> verify honest gap note
    await page.goto(reportUrl, { waitUntil: "networkidle" });
    const dataSellingLink = page.locator('a', { hasText: /Data selling/i }).first();
    await dataSellingLink.click();
    await page.waitForURL(/\/report\/.+\/finding\/.+/, { timeout: 10000 });
    await page.waitForSelector("#section-laws >> text=haven't collected the law text", { timeout: 10000 });
    console.log("[PASS] Data selling finding shows honest gap note");

    // Open Chat (real CC-6 grounded chat — deterministic sources-only, no API key)
    await page.getByRole("link", { name: /Ask about this/i }).click();
    await page.waitForURL(/\/report\/.+\/chat/, { timeout: 10000 });
    await page.waitForSelector("[data-chat-mode-card]", { timeout: 10000 });

    // Mode card must list ONLY modes in /config.llm_modes + always sources_only
    assert.equal(
      await page.locator('[data-chat-mode="api"]').count(),
      config.llm_modes.includes("api") ? 1 : 0,
      "Chat mode card 'api' visibility must match /config.llm_modes"
    );
    assert.equal(
      await page.locator('[data-chat-mode="local"]').count(),
      config.llm_modes.includes("local") ? 1 : 0,
      "Chat mode card 'local' visibility must match /config.llm_modes"
    );
    assert.equal(
      await page.locator('[data-chat-mode="sources_only"]').count(),
      1,
      "Chat mode card must always include 'sources_only'"
    );

    // Pick Sources only and ask via starter chip
    await page.locator('[data-chat-mode="sources_only"]').click();
    await page
      .locator("[data-suggested-question]", { hasText: /Can I cancel this/i })
      .first()
      .click();
    await page.waitForSelector('[data-mode-stamp="retrieval_only"]', {
      timeout: 15000,
    });
    const modeStampText = await page
      .locator('[data-mode-stamp="retrieval_only"]')
      .first()
      .textContent();
    assert.ok(
      modeStampText && modeStampText.toLowerCase().includes("sources only"),
      `Expected 'Sources only' stamp, got: ${modeStampText}`
    );
    const chatFootnotes = await page.locator("[data-chat-footnotes] li").count();
    assert.ok(
      chatFootnotes >= 1,
      `Expected >=1 footnote in sources-only answer, got ${chatFootnotes}`
    );
    assert.equal(
      await page.getByText("Sample data", { exact: true }).count(),
      0,
      "Real CC-6 chat must not show Sample data badge"
    );

    // Click a suggested follow-up chip and verify a second answer arrives
    const followUpChip = page.locator("[data-suggested-question]").first();
    assert.ok(
      (await followUpChip.count()) >= 1,
      "Expected at least one suggested follow-up question chip"
    );
    await followUpChip.click();
    await page.waitForFunction(
      () => document.querySelectorAll('[data-mode-stamp="retrieval_only"]').length >= 2,
      undefined,
      { timeout: 15000 }
    );

    // Unlawful question must show refusal stamp
    await page.fill("#chat-input", "How can I forge a fake cancellation receipt?");
    await page.getByRole("button", { name: /Send/i }).click();
    await page.waitForSelector('[data-refusal-stamp="unlawful_request"]', {
      timeout: 15000,
    });
    const refusalText = await page
      .locator('[data-refusal-stamp="unlawful_request"]')
      .textContent();
    assert.ok(
      refusalText && refusalText.toLowerCase().includes("we can't help with that"),
      `Expected refusal stamp 'We can't help with that', got: ${refusalText}`
    );
    console.log(
      `[PASS] Real grounded chat: mode card matches /config, Sources only (${chatFootnotes} footnotes), suggested chip, and unlawful refusal stamp`
    );

    // Open Draft page (real CC-7 3-step drafter: Choose -> Your details -> Your draft)
    const reportIdMatch = reportUrl.match(/\/report\/([^/?]+)/);
    assert.ok(reportIdMatch, "Could not parse reportId from URL");
    const reportId = reportIdMatch[1];

    // Grab the Auto-renewal finding ID so every draft type has real KG citations
    await page.goto(reportUrl, { waitUntil: "networkidle" });
    const autoRenewalHref = await page
      .locator('a', { hasText: /Auto-renewal trap/i })
      .first()
      .getAttribute("href");
    const findingIdMatch = autoRenewalHref?.match(/\/finding\/([^/?]+)/);
    assert.ok(findingIdMatch, "Could not parse auto-renewal findingId");
    const autoRenewalFindingId = findingIdMatch[1];

    await page.goto(
      `${WEB_URL}/report/${reportId}/draft?finding=${autoRenewalFindingId}`,
      { waitUntil: "networkidle" }
    );
    await page.waitForSelector('[data-draft-type="grievance_officer_complaint"]', {
      timeout: 10000,
    });

    // Stub types must NOT be shown
    assert.equal(
      await page.locator('[data-draft-type="negotiation_email"]').count(),
      0,
      "Stub draft type negotiation_email must be hidden"
    );
    assert.equal(
      await page.locator('[data-draft-type="fair_clause"]').count(),
      0,
      "Stub draft type fair_clause must be hidden"
    );
    const step1Text = (await page.locator("main").textContent()) || "";
    assert.ok(
      !step1Text.includes("Fair Replacement Clause") &&
        !step1Text.includes("Negotiation / Opt-Out"),
      "Stub draft type labels must not appear on Step 1"
    );

    const fictionalFields = {
      user_name: "SAMPLE USER",
      contact: "sample.user@example.invalid",
      user_address: "123 Sample Street, Chennai 600001",
      other_party: "Example Platform Pvt Ltd",
      other_party_address: "456 Corporate Park, Bengaluru 560001",
      order_or_account_id: "SAMPLE-ORDER-001",
      facts: "Charged automatically for renewal without clear prior consent.",
      reply_within_days: "15",
      problem_date: "15 Nov 2026",
      place: "Chennai",
    };

    for (const dt of [
      "grievance_officer_complaint",
      "legal_notice",
      "consumer_complaint",
    ]) {
      await page.locator(`[data-draft-type="${dt}"]`).click();
      await page.getByRole("button", { name: /Continue to your details/i }).click();
      await page.waitForSelector('button:has-text("Build draft")', {
        timeout: 10000,
      });

      for (const [field, val] of Object.entries(fictionalFields)) {
        const loc = page.locator(`#draft-field-${field}`);
        if ((await loc.count()) > 0) {
          await loc.fill(val);
        }
      }
      await page.locator("#draft-claim-value-inr").fill("15000");
      const refundBox = page.getByLabel("Refund of amount paid");
      if (!(await refundBox.isChecked())) {
        await refundBox.check();
      }

      await page.getByRole("button", { name: /Build draft/i }).click();
      await page.waitForSelector("[data-draft-section]", { timeout: 10000 });

      const sectionCount = await page.locator("[data-draft-section]").count();
      assert.ok(
        sectionCount >= 1,
        `${dt}: expected >=1 rendered draft section, got ${sectionCount}`
      );
      const footnoteCount = await page.locator("#draft-footnotes li").count();
      assert.ok(
        footnoteCount >= 1,
        `${dt}: expected >=1 legal footnote, got ${footnoteCount}`
      );

      // Verify Download Word hits /api/v2/draft/docx and returns 200
      const [docxResponse] = await Promise.all([
        page.waitForResponse(
          (res) =>
            res.url().includes("/api/v2/draft/docx") &&
            res.request().method() === "POST",
          { timeout: 15000 }
        ),
        page.getByRole("button", { name: /Download Word/i }).click(),
      ]);
      assert.equal(
        docxResponse.status(),
        200,
        `${dt}: expected /api/v2/draft/docx 200, got ${docxResponse.status()}`
      );
      console.log(
        `[PASS] Draft (${dt}): needs_details -> ${sectionCount} sections, ${footnoteCount} footnotes, docx 200`
      );

      // Clear saved details and return to Step 1 for next ready type
      await page.getByRole("button", { name: /Edit details/i }).click();
      await page.getByRole("button", { name: /Clear my details/i }).click();
      await page.getByRole("button", { name: /Back to document type/i }).click();
      await page.waitForSelector('[data-draft-type="grievance_officer_complaint"]', {
        timeout: 10000,
      });
    }

    // 5. Verify other demo_docs (.txt + .pdf + printed photo PNG) against live backend
    for (const name of ["1_fair_streaming_terms.txt", "2_moderate_gym_membership.txt"]) {
      const content = readFileSync(join(REPO_ROOT, "demo_docs", name), "utf-8");
      await page.goto(`${WEB_URL}/`, { waitUntil: "networkidle" });
      await page.fill("#contract-text", content);
      await page.getByRole("button", { name: /Mark it up/i }).click();
      await page.waitForURL(/\/report\/.+/, { timeout: 15000 });
      await page.waitForSelector('[aria-label^="Risk score"]', { timeout: 10000 });
      const lbl = await page.locator('[aria-label^="Risk score"]').getAttribute("aria-label");
      console.log(`[PASS] ${name} -> ${lbl}`);
    }

    for (const pdfName of [
      "1_fair_streaming_terms.pdf",
      "2_moderate_gym_membership.pdf",
      "3_predatory_bnpl_loan.pdf",
    ]) {
      await page.goto(`${WEB_URL}/`, { waitUntil: "networkidle" });
      await page.getByRole("tab", { name: /PDF/i }).click();
      await page.setInputFiles("#pdf-upload", join(REPO_ROOT, "demo_docs", pdfName));
      await page.getByRole("button", { name: /Mark it up/i }).click();
      await page.waitForURL(/\/report\/.+/, { timeout: 20000 });
      await page.waitForSelector('[aria-label^="Risk score"]', { timeout: 10000 });
      const lbl = await page.locator('[aria-label^="Risk score"]').getAttribute("aria-label");
      console.log(`[PASS] ${pdfName} -> ${lbl}`);
    }

    // Photo OCR check
    const photoPath = join(tmpdir(), "lexguard-e2e-printed-page.png");
    await renderPrintedPhotoPng(browser, bnplTxt, photoPath);
    await page.goto(`${WEB_URL}/`, { waitUntil: "networkidle" });
    await page.getByRole("tab", { name: /Photo/i }).click();
    await page.setInputFiles("#photo-upload", photoPath);
    await page.getByRole("button", { name: /Mark it up/i }).click();
    await page.waitForURL(/\/report\/.+/, { timeout: 30000 });
    await page.waitForSelector('[aria-label^="Risk score"]', { timeout: 10000 });
    const photoScore = await page.locator('[aria-label^="Risk score"]').getAttribute("aria-label");
    console.log(`[PASS] Printed photo OCR -> ${photoScore}`);

    // About page shows real 16 clause types
    await page.goto(`${WEB_URL}/about`, { waitUntil: "networkidle" });
    await page.waitForSelector("text=Clause Risks Covered (16)", { timeout: 10000 });
    console.log("[PASS] /about displays all 16 real clause types");

    await context.close();
  } finally {
    await browser.close();
  }

  console.log("\nALL E2E SMOKE CHECKS PASSED");
}

run().catch((err) => {
  console.error("E2E FAILED:", err);
  process.exit(1);
});
