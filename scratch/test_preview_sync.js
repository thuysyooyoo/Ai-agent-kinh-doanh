const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

// Simple static server
const MIME_TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.svg': 'image/svg+xml'
};

const baseDir = path.resolve(__dirname, '..', 'website_test');

const server = http.createServer((req, res) => {
  let reqPath = decodeURI(req.url.split('?')[0]);
  if (reqPath === '/' || reqPath === '') reqPath = '/index.html';
  const filePath = path.join(baseDir, reqPath);
  
  if (!fs.existsSync(filePath) || fs.statSync(filePath).isDirectory()) {
    res.writeHead(404, { 'Content-Type': 'text/plain' });
    res.end('Not Found');
    return;
  }

  const ext = path.extname(filePath).toLowerCase();
  res.writeHead(200, { 'Content-Type': MIME_TYPES[ext] || 'application/octet-stream' });
  fs.createReadStream(filePath).pipe(res);
});

const PORT = 8089;

server.listen(PORT, async () => {
  console.log(`Server running at http://localhost:${PORT}`);
  let browser;
  try {
    browser = await chromium.launch({ headless: true });
    const context = await browser.newContext();
    const page = await context.newPage();

    // Collect console logs
    page.on('console', msg => console.log('BROWSER CONSOLE:', msg.type(), msg.text()));
    page.on('pageerror', err => console.error('BROWSER ERROR:', err));

    console.log('Navigating to app...');
    await page.goto(`http://localhost:${PORT}/index.html`, { waitUntil: 'networkidle', timeout: 30000 });

    // Wait a few seconds for Google Sheets fetch to complete
    console.log('Waiting for Google Sheets sync...');
    await page.waitForTimeout(5000);

    // Evaluate localStorage
    const storageData = await page.evaluate(() => {
      return {
        tariffs: JSON.parse(localStorage.getItem('eureka_tariffs') || 'null'),
        users: JSON.parse(localStorage.getItem('eureka_users') || 'null'),
        buyers: JSON.parse(localStorage.getItem('eureka_buyers') || 'null'),
        seller: JSON.parse(localStorage.getItem('eureka_contract_seller_info') || 'null'),
        tools: JSON.parse(localStorage.getItem('eureka_support_tools') || 'null')
      };
    });

    console.log('\n--- LOCALSTORAGE SYNC CHECK ---');
    console.log('Tariffs synced:', !!storageData.tariffs, storageData.tariffs ? Object.keys(storageData.tariffs) : 'null');
    console.log('Users count:', storageData.users ? storageData.users.length : 0);
    console.log('Buyers count:', storageData.buyers ? storageData.buyers.length : 0);
    console.log('Tools count:', storageData.tools ? storageData.tools.length : 0);
    console.log('Seller:', storageData.seller);

    // Check UI elements
    const uiData = await page.evaluate(() => {
      // Check customer select dropdown
      const buyerSelect = document.getElementById('select-buyer') || document.querySelector('select[name="buyer"]');
      const buyerOptions = buyerSelect ? Array.from(buyerSelect.options).map(o => o.text) : [];

      // Check seller fields in settings
      const sellerNameVal = document.getElementById('cfg-seller-name')?.value;
      const sellerTaxVal = document.getElementById('cfg-seller-tax')?.value;
      const sellerRepVal = document.getElementById('cfg-seller-rep')?.value;

      return {
        buyerOptionCount: buyerOptions.length,
        firstFewBuyerOptions: buyerOptions.slice(0, 5),
        sellerNameVal,
        sellerTaxVal,
        sellerRepVal
      };
    });

    console.log('\n--- UI ELEMENTS CHECK ---');
    console.log('Buyer dropdown count:', uiData.buyerOptionCount);
    console.log('Sample buyers in UI:', uiData.firstFewBuyerOptions);
    console.log('Seller Name in UI:', uiData.sellerNameVal);
    console.log('Seller Tax in UI:', uiData.sellerTaxVal);
    console.log('Seller Rep in UI:', uiData.sellerRepVal);

  } catch (err) {
    console.error('Test execution error:', err);
  } finally {
    if (browser) await browser.close();
    server.close();
    console.log('Test completed.');
  }
});
