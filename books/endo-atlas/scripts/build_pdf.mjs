// node build_pdf.mjs <html> <pdf> [pngDir]  — A4 print PDF (+ optional page previews)
import { createRequire } from "node:module";
const { chromium } = createRequire(import.meta.url)("playwright");
import path from "node:path";
const [html, pdf, pngDir] = process.argv.slice(2);
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 794, height: 1123 }, deviceScaleFactor: 2 });
await page.goto("file://" + path.resolve(html), { waitUntil: "networkidle" });
await page.evaluate(() => document.fonts.ready);
await page.pdf({ path: pdf, format: "A4", printBackground: true, preferCSSPageSize: true });
if (pngDir) {
  const n = await page.locator("section.page").count();
  for (let i = 0; i < n; i++)
    await page.locator("section.page").nth(i).screenshot({ path: path.join(pngDir, `page${i + 1}.png`) });
}
await browser.close();
console.log("pdf", pdf);
