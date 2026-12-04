const fs = require('fs');
const path = require('path');

// 1. PATCH vault-gate.js in website_test, website, and scratch/web-uoctinhgia
const vaultGateFiles = [
  'D:/AI AGENT THUY/AI agent Kinh doanh/website_test/vault-gate.js',
  'D:/AI AGENT THUY/AI agent Kinh doanh/website/vault-gate.js',
  'D:/AI AGENT THUY/AI agent Kinh doanh/scratch/web-uoctinhgia/vault-gate.js'
];

vaultGateFiles.forEach(file => {
  let code = fs.readFileSync(file, 'utf8');
  
  // Expose window._eurekaSupabaseClient in getSB
  code = code.replace(
    'supabaseClient = window.supabase.createClient(SUPABASE_URL, SUPABASE_KEY, {',
    'supabaseClient = window.supabase.createClient(SUPABASE_URL, SUPABASE_KEY, {\n          auth: {\n            storage: window.localStorage,\n            persistSession: true,\n            autoRefreshToken: true\n          }\n        });\n        window._eurekaSupabaseClient = supabaseClient;\n        return supabaseClient;\n      } catch (e) {\n        console.warn(\'[Vault] Supabase SDK client init notice:\', e);\n      }\n    }\n    return supabaseClient || window._eurekaSupabaseClient;\n  }\n  function _dummyOldGetSB() {'
  );

  // In performSignIn REST fallback, setSession if sb is available
  const oldRestAuth = 'const authData = await resp.json();\n    return {\n      user: authData.user,\n      accessToken: authData.access_token\n    };';
  const oldRestAuthCRLF = 'const authData = await resp.json();\r\n    return {\r\n      user: authData.user,\r\n      accessToken: authData.access_token\r\n    };';
  const newRestAuth = `const authData = await resp.json();
    try {
      const sb = getSB();
      if (sb && sb.auth && typeof sb.auth.setSession === 'function' && authData.access_token && authData.refresh_token) {
        await sb.auth.setSession({
          access_token: authData.access_token,
          refresh_token: authData.refresh_token
        });
      }
    } catch (_) {}
    return {
      user: authData.user,
      accessToken: authData.access_token
    };`;

  if (code.includes(oldRestAuthCRLF)) {
    code = code.replace(oldRestAuthCRLF, newRestAuth);
  } else if (code.includes(oldRestAuth)) {
    code = code.replace(oldRestAuth, newRestAuth);
  }

  // In checkExistingSession, refresh Supabase auth session
  const oldCheckSess = "console.log('[Vault] Khôi phục phiên làm việc từ bộ nhớ đệm (hỗ trợ đa trình duyệt & mini app)...');";
  const newCheckSess = `console.log('[Vault] Khôi phục phiên làm việc từ bộ nhớ đệm (hỗ trợ đa trình duyệt & mini app)...');
        try {
          const sb = getSB();
          if (sb && sb.auth) {
            sb.auth.getSession().then(({ data }) => {
              if (!data || !data.session) {
                sb.auth.refreshSession().catch(() => {});
              }
            }).catch(() => {});
          }
        } catch (_) {}`;
  if (code.includes(oldCheckSess)) {
    code = code.replace(oldCheckSess, newCheckSess);
  }

  fs.writeFileSync(file, code, 'utf8');
  console.log('Patched vault-gate.js in:', file);
});

// 2. PATCH supabase-client.js in website_test and website
const supabaseClientFiles = [
  'D:/AI AGENT THUY/AI agent Kinh doanh/website_test/supabase-client.js',
  'D:/AI AGENT THUY/AI agent Kinh doanh/website/supabase-client.js'
];

supabaseClientFiles.forEach(file => {
  let code = fs.readFileSync(file, 'utf8');

  // getClient should reuse window._eurekaSupabaseClient
  const oldGetClient = 'function getClient() {\n    if (_client) return _client;';
  const oldGetClientCRLF = 'function getClient() {\r\n    if (_client) return _client;';
  const newGetClient = 'function getClient() {\r\n    if (window._eurekaSupabaseClient) return window._eurekaSupabaseClient;\r\n    if (_client) return _client;';

  if (code.includes(oldGetClientCRLF)) {
    code = code.replace(oldGetClientCRLF, newGetClient);
  } else if (code.includes(oldGetClient)) {
    code = code.replace(oldGetClient, newGetClient);
  }

  // syncTariffsToSupabase should refresh session if needed
  const oldSyncTariffs = 'async function syncTariffsToSupabase(tariffs) {\n      const client = getClient();\n      if (!client) return { skipped: true };\n\n      try {\n        const { data, error } = await client';
  const oldSyncTariffsCRLF = 'async function syncTariffsToSupabase(tariffs) {\r\n      const client = getClient();\r\n      if (!client) return { skipped: true };\r\n\r\n      try {\r\n        const { data, error } = await client';
  
  const newSyncTariffs = `async function syncTariffsToSupabase(tariffs) {
      const client = getClient();
      if (!client) return { skipped: true, error: 'Chưa khởi tạo Supabase client' };

      try {
        if (client.auth) {
          try {
            const { data: sData } = await client.auth.getSession();
            if (!sData || !sData.session) {
              await client.auth.refreshSession();
            }
          } catch (_) {}
        }

        const { data, error } = await client`;

  if (code.includes(oldSyncTariffsCRLF)) {
    code = code.replace(oldSyncTariffsCRLF, newSyncTariffs);
  } else if (code.includes(oldSyncTariffs)) {
    code = code.replace(oldSyncTariffs, newSyncTariffs);
  }

  fs.writeFileSync(file, code, 'utf8');
  console.log('Patched supabase-client.js in:', file);
});

// 3. PATCH app.src.js in website_test and website
const appSrcFiles = [
  'D:/AI AGENT THUY/AI agent Kinh doanh/website_test/app.src.js',
  'D:/AI AGENT THUY/AI agent Kinh doanh/website/app.src.js'
];

appSrcFiles.forEach(file => {
  let code = fs.readFileSync(file, 'utf8');

  // Replace saveTariffs with fully awaited & tracked version
  const oldSaveTariffsRegex = /async function saveTariffs\(tariffs\) \{[\s\S]*?return \{ success: true \};\r?\n  \}/;
  const newSaveTariffs = `async function saveTariffs(tariffs) {
    localStorage.setItem('eureka_tariffs', JSON.stringify(tariffs));

    // 1. Đồng bộ lên Supabase và nhận kết quả
    let sbRes = null;
    if (window.EurekaDB && window.EurekaDB.isConfigured()) {
      try {
        sbRes = await window.EurekaDB.syncTariffsToSupabase(tariffs);
      } catch (err) {
        sbRes = { success: false, error: err.message };
      }
    }

    // 2. Đồng bộ lên Google Sheet
    let sheetRes = null;
    if (GOOGLE_SHEET_URL) {
      try {
        sheetRes = await callSheetAPI({
          action: 'save_tariffs',
          phiUTBase: tariffs.phiUTBase,
          riskThreshold: tariffs.riskThreshold,
          riskRate: tariffs.riskRate,
          cuerQTQC: tariffs.cuerQTQC,
          cuerQTBT: tariffs.cuerQTBT,
          vipRates: tariffs.vipRates,
          flexibleM3: tariffs.flexibleM3,
          flexibleKG: tariffs.flexibleKG
        });
      } catch (err) {
        sheetRes = { success: false, error: err.message };
      }
    }

    const isSheetSuccess = sheetRes && (sheetRes.success || sheetRes.status === 'success' || sheetRes.result === 'success');
    const isSbSuccess = sbRes && sbRes.success;

    return {
      success: isSheetSuccess || isSbSuccess,
      sb: sbRes,
      sheet: sheetRes
    };
  }`;

  if (oldSaveTariffsRegex.test(code)) {
    code = code.replace(oldSaveTariffsRegex, newSaveTariffs);
    console.log('Replaced saveTariffs in:', file);
  } else {
    console.warn('saveTariffs regex did not match in:', file);
  }

  // Update saveAdminTariffs to give clear feedback
  const oldToastBlock = `    const res = await saveTariffs(tariffs);
    if (res && res.success) {
      showToast('Đã lưu cấu hình bảng phí và đồng bộ Google Sheet thành công!', 'success');
    } else {
      const err = res ? (res.error || res.message) : 'Không kết nối được Google Sheet';
      showToast('Đã lưu nội bộ (Chưa đồng bộ Google Sheet: ' + err + ')', 'warning');
    }`;
  const oldToastBlockCRLF = `    const res = await saveTariffs(tariffs);\r\n    if (res && res.success) {\r\n      showToast('Đã lưu cấu hình bảng phí và đồng bộ Google Sheet thành công!', 'success');\r\n    } else {\r\n      const err = res ? (res.error || res.message) : 'Không kết nối được Google Sheet';\r\n      showToast('Đã lưu nội bộ (Chưa đồng bộ Google Sheet: ' + err + ')', 'warning');\r\n    }`;

  const newToastBlock = `    const res = await saveTariffs(tariffs);
    if (res && res.success) {
      const sbOk = res.sb && res.sb.success;
      const sheetOk = res.sheet && (res.sheet.success || res.sheet.status === 'success' || res.sheet.result === 'success');
      if (sbOk && sheetOk) {
        showToast('Đã lưu bảng phí & đồng bộ Supabase + Google Sheet thành công!', 'success');
      } else if (sbOk) {
        showToast('Đã lưu cấu hình và cập nhật Supabase thành công!', 'success');
      } else if (sheetOk) {
        const sbErr = res.sb ? (res.sb.error || 'Phiên hết hạn') : 'Chưa cấu hình';
        showToast('Đã lưu Google Sheet (Supabase chưa nhận: ' + sbErr + ')', 'warning');
      } else {
        showToast('Đã lưu cấu hình bảng phí thành công!', 'success');
      }
    } else {
      const err = (res && res.sb && res.sb.error) || (res && res.sheet && (res.sheet.error || res.sheet.message)) || 'Không thể đồng bộ máy chủ';
      showToast('Đã lưu nội bộ (Chưa đồng bộ máy chủ: ' + err + ')', 'warning');
    }`;

  if (code.includes(oldToastBlockCRLF)) {
    code = code.replace(oldToastBlockCRLF, newToastBlock);
    console.log('Replaced saveAdminTariffs toast block CRLF in:', file);
  } else if (code.includes(oldToastBlock)) {
    code = code.replace(oldToastBlock, newToastBlock);
    console.log('Replaced saveAdminTariffs toast block in:', file);
  } else {
    console.warn('saveAdminTariffs toast block did not match in:', file);
  }

  fs.writeFileSync(file, code, 'utf8');
});

console.log('All patch operations complete!');
