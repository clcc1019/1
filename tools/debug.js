const { chromium } = require("playwright");
const path = require("path");

const OUT = "C:/Users/13703/Desktop/购物系统/screenshots";
const URL = "http://localhost:5000";

(async () => {
  const browser = await chromium.launch({ headless: true });
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  const page = await ctx.newPage();

  // Go to login page
  await page.goto(URL, { waitUntil: "networkidle" });
  await page.waitForTimeout(1000);

  // Get page HTML to see what we are working with
  const html = await page.content();
  console.log("=== PAGE TITLE:", await page.title());
  console.log("=== HTML snippet (first 2000 chars):");
  console.log(html.substring(0, 2000));

  // Try login
  const loginInput = page.locator('input[type="text"]');
  console.log("=== Login input visible:", await loginInput.isVisible().catch(() => false));

  if (await loginInput.isVisible().catch(() => false)) {
    await loginInput.fill("test");
    await page.locator('input[type="password"]').fill("test123");
    await page.locator('button[type="submit"]').click();
    await page.waitForTimeout(3000);

    // Check what page we're on now
    console.log("=== After login, PAGE TITLE:", await page.title());
    const html2 = await page.content();
    console.log("=== After login HTML (first 2000):");
    console.log(html2.substring(0, 2000));

    // Search for tabs
    const tabsDiv = page.locator('.tabs');
    console.log("=== .tabs visible:", await tabsDiv.isVisible().catch(() => false));
    const allButtons = page.locator('button');
    const count = await allButtons.count();
    console.log("=== Total buttons on page:", count);
    for (let i = 0; i < Math.min(count, 10); i++) {
      const text = await allButtons.nth(i).textContent();
      console.log(`    Button ${i}: "${text}"`);
    }

    // Take debug screenshot
    await page.screenshot({ path: path.join(OUT, "debug.png"), fullPage: true });
    console.log("=== Debug screenshot saved");
  }

  await browser.close();
})();
