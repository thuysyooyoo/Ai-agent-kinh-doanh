const fs = require('fs');
const path = require('path');

// 1. Patch HTML files
const htmlFiles = [
  'D:/AI AGENT THUY/AI agent Kinh doanh/website_test/index.html',
  'D:/AI AGENT THUY/AI agent Kinh doanh/website/index.html',
  'D:/AI AGENT THUY/AI agent Kinh doanh/scratch/web-uoctinhgia/index.html'
];

const newScriptTags = `  <!-- SheetJS & Docx (Nạp trực tiếp từ Local cùng origin chống chặn mạng / AdBlock, kèm Fallback CDN) -->
  <script src="xlsx.full.min.js?v=2.2.6"></script>
  <script>
    if (typeof XLSX === 'undefined') {
      document.write('<script src="https://cdn.jsdelivr.net/npm/xlsx@0.18.5/dist/xlsx.full.min.js"><\\/script>');
    }
  </script>
  <script src="html-docx.js?v=2.2.6"></script>
  <script>
    if (typeof htmlDocx === 'undefined') {
      document.write('<script src="https://cdn.jsdelivr.net/npm/html-docx-js@0.3.1/dist/html-docx.js"><\\/script>');
    }
  </script>`;

htmlFiles.forEach(file => {
  let content = fs.readFileSync(file, 'utf8');
  
  // Replace SheetJS & Docx lines
  const oldRegex = /<!-- SheetJS.*?-->[\s\S]*?<script src="https:\/\/cdn\.jsdelivr\.net\/npm\/html-docx-js@0\.3\.1\/dist\/html-docx\.js"><\/script>/;
  if (!oldRegex.test(content)) {
    console.error('Regex did not match in', file);
    return;
  }
  content = content.replace(oldRegex, newScriptTags);
  
  // Bump version numbers
  content = content.replace(/style\.css\?v=2\.2\.\d+/g, 'style.css?v=2.2.6');
  content = content.replace(/vault\.data\.js\?v=2\.2\.\d+/g, 'vault.data.js?v=2.2.6');
  content = content.replace(/vault-gate\.js\?v=2\.2\.\d+/g, 'vault-gate.js?v=2.2.6');
  
  fs.writeFileSync(file, content, 'utf8');
  console.log('Successfully updated HTML file:', file);
});

// Also update index.source.html
const sourceFiles = [
  'D:/AI AGENT THUY/AI agent Kinh doanh/website_test/index.source.html',
  'D:/AI AGENT THUY/AI agent Kinh doanh/website/index.source.html'
];
sourceFiles.forEach(file => {
  let content = fs.readFileSync(file, 'utf8');
  const oldRegex = /<!-- SheetJS for Excel export -->[\s\S]*?<script src="https:\/\/cdn\.jsdelivr\.net\/npm\/html-docx-js@0\.3\.1\/dist\/html-docx\.js"><\/script>/;
  if (oldRegex.test(content)) {
    content = content.replace(oldRegex, newScriptTags);
    content = content.replace(/style\.css\?v=2\.2\.\d+/g, 'style.css?v=2.2.6');
    fs.writeFileSync(file, content, 'utf8');
    console.log('Successfully updated source HTML file:', file);
  } else {
    console.warn('Regex did not match in source file:', file);
  }
});

// 2. Patch sw.js
const swFiles = [
  'D:/AI AGENT THUY/AI agent Kinh doanh/website_test/sw.js',
  'D:/AI AGENT THUY/AI agent Kinh doanh/website/sw.js',
  'D:/AI AGENT THUY/AI agent Kinh doanh/scratch/web-uoctinhgia/sw.js'
];

const newSwAssets = `const CACHE_NAME = 'eureka-vault-v9';
const ASSETS = [
  './',
  './index.html',
  './style.css',
  './vault.data.js',
  './vault-gate.js',
  './xlsx.full.min.js',
  './html-docx.js',
  './logo.jpg',
  './img_lcl.png',
  './img_fcl.png',
  './img_history.png',
  './img_support.png',
  './img_pdf_preview.png'
];`;

swFiles.forEach(file => {
  let content = fs.readFileSync(file, 'utf8');
  const oldRegex = /const CACHE_NAME = 'eureka-vault-v\d+';[\s\S]*?const ASSETS = \[[\s\S]*?\];/;
  if (!oldRegex.test(content)) {
    console.error('Regex did not match in sw file:', file);
    return;
  }
  content = content.replace(oldRegex, newSwAssets);
  fs.writeFileSync(file, content, 'utf8');
  console.log('Successfully updated SW file:', file);
});

// 3. Patch _headers
const headerFiles = [
  'D:/AI AGENT THUY/AI agent Kinh doanh/website_test/_headers',
  'D:/AI AGENT THUY/AI agent Kinh doanh/website/_headers',
  'D:/AI AGENT THUY/AI agent Kinh doanh/scratch/web-uoctinhgia/_headers'
];

headerFiles.forEach(file => {
  let content = fs.readFileSync(file, 'utf8');
  if (content.includes("script-src 'self' 'unsafe-inline' https://cdn.sheetjs.com https://cdn.jsdelivr.net;") &&
      !content.includes("https://cdnjs.cloudflare.com")) {
    content = content.replace(
      "script-src 'self' 'unsafe-inline' https://cdn.sheetjs.com https://cdn.jsdelivr.net;",
      "script-src 'self' 'unsafe-inline' https://cdn.sheetjs.com https://cdn.jsdelivr.net https://cdnjs.cloudflare.com;"
    );
    fs.writeFileSync(file, content, 'utf8');
    console.log('Successfully updated _headers file:', file);
  } else {
    console.log('_headers already up to date in:', file);
  }
});
