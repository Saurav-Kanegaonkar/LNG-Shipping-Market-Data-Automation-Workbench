import { chromium } from "playwright";

const baseUrl = process.env.ARTIFACT_URL || "http://127.0.0.1:4173";

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1440, height: 1100 } });
await page.goto(baseUrl, { waitUntil: "networkidle" });

await page.locator(".workspace").screenshot({ path: "docs/images/priority.png" });

await page.getByRole("button", { name: "Validation" }).click();
await page.locator(".workspace").screenshot({ path: "docs/images/validation.png" });

await page.getByRole("button", { name: "Tableau" }).click();
await page.locator(".workspace").screenshot({ path: "docs/images/tableau.png" });

await browser.close();
console.log("Captured portfolio artifact screenshots.");
