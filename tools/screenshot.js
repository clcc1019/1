const { chromium } = require("playwright");
const path = require("path");

const OUT = "C:/Users/13703/Desktop/购物系统/screenshots";
const URL = "http://localhost:5000";

(async () => {
  const browser = await chromium.launch({ headless: true });
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  const page = await ctx.newPage();

  // === Set API URL to localhost before anything loads ===
  await page.goto(URL, { waitUntil: "domcontentloaded" });
  await page.evaluate(() => {
    localStorage.setItem("api_server", "http://localhost:5000/api");
  });
  console.log("API URL set to localhost");

  // 1. Login page
  console.log("1/9 截取登录页...");
  await page.goto(URL, { waitUntil: "networkidle" });
  await page.waitForTimeout(1200);
  await page.screenshot({ path: path.join(OUT, "01-login.png"), fullPage: true });
  console.log("  -> 01-login.png OK");

  // 2. Server settings
  console.log("2/9 截取服务器设置...");
  const serverLink = page.locator('a').filter({ hasText: '服务器设置' }).first();
  if (await serverLink.isVisible({ timeout: 2000 }).catch(() => false)) {
    await serverLink.click();
    await page.waitForTimeout(600);
    await page.screenshot({ path: path.join(OUT, "02-server.png"), fullPage: true });
    console.log("  -> 02-server.png OK");
  } else {
    console.log("  -> 02-server.png SKIPPED");
  }

  // 3. Register page
  console.log("3/9 截取注册页...");
  await page.goto(URL + "/register", { waitUntil: "networkidle" });
  await page.waitForTimeout(1200);
  await page.screenshot({ path: path.join(OUT, "03-register.png"), fullPage: true });
  console.log("  -> 03-register.png OK");

  // 4. Login as test user
  console.log("4/9 登录并截取仪表盘...");
  await page.goto(URL, { waitUntil: "networkidle" });
  await page.waitForTimeout(800);

  const loginInput = page.locator('input[type="text"]');
  await loginInput.fill("test");
  await page.locator('input[type="password"]').fill("test123");
  await page.locator('button[type="submit"]').click();
  console.log("  等待登录...");

  // Wait for Dashboard to appear (tabs visible)
  await page.locator(".tabs").waitFor({ state: "visible", timeout: 10000 });
  await page.waitForTimeout(1500);
  console.log("  登录成功！");

  await page.screenshot({ path: path.join(OUT, "04-dashboard.png"), fullPage: true });
  console.log("  -> 04-dashboard.png OK");

  // 5. Purchase modal
  console.log("5/9 截取购买弹窗...");
  let buyBtn = page.locator(".buy-btn").first();
  if (await buyBtn.isVisible({ timeout: 3000 }).catch(() => false)) {
    await buyBtn.click();
    await page.waitForTimeout(800);
    await page.screenshot({ path: path.join(OUT, "05-purchase.png"), fullPage: true });
    console.log("  -> 05-purchase.png OK");
    const cancelBtn = page.locator('button').filter({ hasText: '取消' });
    if (await cancelBtn.isVisible({ timeout: 1000 }).catch(() => false)) {
      await cancelBtn.click();
    }
    await page.waitForTimeout(400);
  } else {
    console.log("  -> 05-purchase.png SKIPPED (no buy btn)");
  }

  // Helper: click a tab by text
  async function clickTab(text) {
    const tab = page.locator('.tabs button').filter({ hasText: text }).first();
    await tab.waitFor({ state: "visible", timeout: 5000 });
    await tab.click();
    await page.waitForTimeout(700);
  }

  // 6. Orders
  console.log("6/9 截取订单页...");
  await clickTab("订单");
  await page.screenshot({ path: path.join(OUT, "06-orders.png"), fullPage: true });
  console.log("  -> 06-orders.png OK");

  // 7. Invite
  console.log("7/9 截取邀请页...");
  await clickTab("邀请");
  await page.screenshot({ path: path.join(OUT, "07-invite.png"), fullPage: true });
  console.log("  -> 07-invite.png OK");

  // 8. Coupons
  console.log("8/9 截取优惠券页...");
  await clickTab("优惠券");
  await page.screenshot({ path: path.join(OUT, "08-coupons.png"), fullPage: true });
  console.log("  -> 08-coupons.png OK");

  // 9. Rebates
  console.log("9/9 截取返利页...");
  await clickTab("返利");
  await page.screenshot({ path: path.join(OUT, "09-rebates.png"), fullPage: true });
  console.log("  -> 09-rebates.png OK");

  await browser.close();
  console.log("\n全部截图完成！共9张。");
})();
