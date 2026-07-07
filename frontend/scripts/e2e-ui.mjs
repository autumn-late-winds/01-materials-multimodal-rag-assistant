import { chromium } from "playwright";

const url = process.env.E2E_URL ?? "http://127.0.0.1:5173";
const pdfPath = process.env.E2E_PDF_PATH;

if (!pdfPath) {
  throw new Error("Set E2E_PDF_PATH to a local PDF path before running this script.");
}

const browser = await chromium.launch({ headless: true });
const page = await browser.newPage();

try {
  await page.goto(url, { waitUntil: "networkidle" });
  await page.setInputFiles('input[type="file"]', pdfPath);
  await page.waitForSelector("text=materials_rag_ui_e2e.pdf", { timeout: 15000 });

  await page.locator('button[title="Index document"]').first().click();
  await page.waitForSelector("text=indexed", { timeout: 30000 });

  await page.fill("textarea", "What synthesis method was used?");
  await page.getByRole("button", { name: /Ask/i }).click();
  await page.waitForSelector("text=[materials_rag_ui_e2e.pdf, p. 1]", { timeout: 30000 });

  const answer = await page.locator(".answer-panel").innerText();
  const evidence = await page.locator(".evidence-card").first().innerText();
  console.log("UI E2E passed");
  console.log(answer);
  console.log(evidence);
} finally {
  await browser.close();
}
