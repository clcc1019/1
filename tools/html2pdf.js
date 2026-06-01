const { chromium } = require("playwright");
const path = require("path");

const HTML_PATH = "C:/Users/13703/Desktop/购物系统/客户端使用教程.html";
const PDF_PATH  = "C:/Users/13703/Desktop/购物系统/客户端使用教程.pdf";

(async () => {
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();

  // Open local HTML file
  const fileUrl = "file:///" + HTML_PATH.replace(/\\/g, "/");
  console.log("打开文件:", fileUrl);
  await page.goto(fileUrl, { waitUntil: "networkidle", timeout: 30000 });

  // Wait for all images to load
  await page.waitForTimeout(2000);

  // Check images
  const imgCount = await page.locator("img.demo").count();
  console.log(`检测到 ${imgCount} 张图片`);

  // Print to PDF - A4 size, with margins
  await page.pdf({
    path: PDF_PATH,
    format: "A4",
    margin: { top: "40px", bottom: "40px", left: "40px", right: "40px" },
    printBackground: true,
    displayHeaderFooter: false,
  });

  console.log("PDF 已生成:", PDF_PATH);
  await browser.close();
  console.log("完成！");
})();
