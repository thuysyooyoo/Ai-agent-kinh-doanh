const fs = require('fs');
const path = require('path');

function patchFile(filePath) {
  let code = fs.readFileSync(filePath, 'utf8');

  // Normalize line endings to find cleanly
  const isCRLF = code.includes('\r\n');
  const eol = isCRLF ? '\r\n' : '\n';

  const ensureCode = [
    '  // ── Helper đảm bảo nạp thư viện XLSX an toàn (Multi-tier Local & CDN Fallback) ──',
    '  function ensureXLSX() {',
    '    if (typeof window.XLSX !== \'undefined\' && window.XLSX && window.XLSX.utils) {',
    '      return Promise.resolve(true);',
    '    }',
    '    return new Promise((resolve) => {',
    '      const sources = [',
    '        \'xlsx.full.min.js\',',
    '        \'https://cdn.jsdelivr.net/npm/xlsx@0.18.5/dist/xlsx.full.min.js\',',
    '        \'https://cdnjs.cloudflare.com/ajax/libs/xlsx/0.18.5/xlsx.full.min.js\',',
    '        \'https://cdn.sheetjs.com/xlsx-0.20.3/package/dist/xlsx.full.min.js\'',
    '      ];',
    '      let idx = 0;',
    '      function tryNext() {',
    '        if (typeof window.XLSX !== \'undefined\' && window.XLSX && window.XLSX.utils) {',
    '          resolve(true);',
    '          return;',
    '        }',
    '        if (idx >= sources.length) {',
    '          resolve(false);',
    '          return;',
    '        }',
    '        const s = document.createElement(\'script\');',
    '        s.src = sources[idx++];',
    '        s.async = false;',
    '        s.onload = () => {',
    '          if (typeof window.XLSX !== \'undefined\' && window.XLSX && window.XLSX.utils) {',
    '            resolve(true);',
    '          } else {',
    '            tryNext();',
    '          }',
    '        };',
    '        s.onerror = () => tryNext();',
    '        document.head.appendChild(s);',
    '      }',
    '      tryNext();',
    '    });',
    '  }',
    ''
  ].join(eol);

  const marker1 = '  // ── EXCEL EXPORT (SheetJS - Khai Báo Hải Quan dựa theo muchangmau.xlsx) ──';
  if (!code.includes(marker1)) throw new Error('marker1 not found');
  code = code.replace(marker1, ensureCode + eol + marker1);

  // Replace XLSX check in exportDeclarationExcel
  const oldXlsxCheck = [
    '    if (typeof XLSX === \'undefined\') {',
    '      showToast(\'Đang tải thư viện Excel...\', \'error\');',
    '      return;',
    '    }'
  ].join(eol);

  const newXlsxCheck = [
    '    if (typeof XLSX === \'undefined\' || !window.XLSX || !window.XLSX.utils) {',
    '      showToast(\'Đang tải thư viện Excel...\', \'info\');',
    '      const ok = await ensureXLSX();',
    '      if (!ok) {',
    '        showToast(\'Không thể tải thư viện Excel. Vui lòng kiểm tra kết nối mạng.\', \'error\');',
    '        return;',
    '      }',
    '    }'
  ].join(eol);

  if (!code.includes(oldXlsxCheck)) throw new Error('oldXlsxCheck not found');
  code = code.replace(oldXlsxCheck, newXlsxCheck);

  // Replace downloadExcelTemplate
  const oldTemplateFunc = '  function downloadExcelTemplate() {';
  const newTemplateFunc = [
    '  async function downloadExcelTemplate() {',
    '    if (typeof XLSX === \'undefined\' || !window.XLSX || !window.XLSX.utils) {',
    '      showToast(\'Đang chuẩn bị thư viện Excel, vui lòng đợi giây lát...\', \'info\');',
    '      const ok = await ensureXLSX();',
    '      if (!ok) {',
    '        showToast(\'Không thể tải thư viện Excel. Vui lòng kiểm tra kết nối mạng.\', \'error\');',
    '        return;',
    '      }',
    '    }'
  ].join(eol);

  if (!code.includes(oldTemplateFunc)) throw new Error('oldTemplateFunc not found');
  code = code.replace(oldTemplateFunc, newTemplateFunc);

  // Replace handleExcelImport
  const oldImportFunc = '  function handleExcelImport(file, type) {';
  const newImportFunc = [
    '  async function handleExcelImport(file, type) {',
    '    if (typeof XLSX === \'undefined\' || !window.XLSX || !window.XLSX.utils) {',
    '      showToast(\'Đang chuẩn bị thư viện Excel, vui lòng đợi giây lát...\', \'info\');',
    '      const ok = await ensureXLSX();',
    '      if (!ok) {',
    '        showToast(\'Không thể tải thư viện Excel. Vui lòng kiểm tra kết nối mạng.\', \'error\');',
    '        return;',
    '      }',
    '    }'
  ].join(eol);

  if (!code.includes(oldImportFunc)) throw new Error('oldImportFunc not found');
  code = code.replace(oldImportFunc, newImportFunc);

  fs.writeFileSync(filePath, code, 'utf8');
  console.log('Successfully patched:', filePath);
}

patchFile('D:/AI AGENT THUY/AI agent Kinh doanh/website_test/app.src.js');
patchFile('D:/AI AGENT THUY/AI agent Kinh doanh/website/app.src.js');
