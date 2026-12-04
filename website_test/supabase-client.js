/* ============================================
   EUREKA LOGISTICS — Supabase Client & Dual-Sync Module
   supabase-client.js — Database riêng + Đồng bộ Google Sheets
   ============================================ */

window.EurekaDB = (function () {
  'use strict';

  // Cấu hình Supabase mặc định (hoặc người dùng nhập qua giao diện Cài đặt)
  const STORAGE_KEY_URL = 'eureka_supabase_url';
  const STORAGE_KEY_KEY = 'eureka_supabase_anon_key';
  const DEFAULT_SUPABASE_URL = 'https://ilnthvhyzgqyfavgyeoa.supabase.co';
  const DEFAULT_SUPABASE_KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImlsbnRodmh5emdxeWZhdmd5ZW9hIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTE0MDkxNDUsImV4cCI6MjEwNjk4NTE0NX0.B8NgRNCa6QF5xDuR0YYm9JFsxdXzG_iNouSxwHAWdi4';

  let _client = null;

  function getSupabaseConfig() {
    const rawUrl = (localStorage.getItem(STORAGE_KEY_URL) || '').trim().replace(/\/+$/, '');
    const rawKey = (localStorage.getItem(STORAGE_KEY_KEY) || '').trim();
    const validUrl = /^https:\/\/[a-z0-9-]+\.supabase\.co$/i.test(rawUrl) ? rawUrl : DEFAULT_SUPABASE_URL;
    const validKey = (rawKey.split('.').length === 3 && rawKey.length > 50) ? rawKey : DEFAULT_SUPABASE_KEY;
    return {
      url: validUrl,
      key: validKey
    };
  }

  function setSupabaseConfig(url, key) {
    if (url) localStorage.setItem(STORAGE_KEY_URL, url.trim());
    else localStorage.removeItem(STORAGE_KEY_URL);

    if (key) localStorage.setItem(STORAGE_KEY_KEY, key.trim());
    else localStorage.removeItem(STORAGE_KEY_KEY);

    _client = null; // Reset client instance
  }

  function getClient() {
    if (window._eurekaSupabaseClient) return window._eurekaSupabaseClient;
    if (_client) return _client;
    const { url, key } = getSupabaseConfig();
    if (url && key && window.supabase && typeof window.supabase.createClient === 'function') {
      try {
        _client = window.supabase.createClient(url, key, {
          auth: {
            storage: window.localStorage,
            persistSession: true,
            autoRefreshToken: true
          }
        });
        return _client;
      } catch (e) {
        console.error('[Supabase] Init error:', e);
      }
    }
    return null;
  }

  function isConfigured() {
    return getClient() !== null;
  }

  // ══════════════════════════════════════════════
  // DUAL-SYNC: Ghi vào Supabase + Google Sheet song song
  // ══════════════════════════════════════════════

  /**
   * Đồng bộ Buyer lên Supabase (nếu có cấu hình)
   */
  async function syncBuyerToSupabase(buyer) {
    const client = getClient();
    if (!client) return { skipped: true };

    try {
      const { data, error } = await client
        .from('buyers')
        .upsert({
          name: buyer.name,
          address: buyer.address || '',
          tax_code: buyer.taxCode || '',
          phone: buyer.phone || '',
          email: buyer.email || '',
          representative: buyer.representative || '',
          position: buyer.position || '',
          created_by: buyer.createdBy || buyer.creator || '',
          updated_at: new Date().toISOString()
        }, { onConflict: 'name' });

      if (error) {
        console.warn('[Supabase] Upsert buyer error:', error.message);
        return { success: false, error: error.message };
      }
      return { success: true, data };
    } catch (e) {
      console.warn('[Supabase] syncBuyer exception:', e);
      return { success: false, error: e.message };
    }
  }

  /**
   * Xóa Buyer trên Supabase
   */
  async function deleteBuyerFromSupabase(name) {
    const client = getClient();
    if (!client) return { skipped: true };

    try {
      const { error } = await client
        .from('buyers')
        .delete()
        .eq('name', name);

      if (error) return { success: false, error: error.message };
      return { success: true };
    } catch (e) {
      return { success: false, error: e.message };
    }
  }

  /**
   * Đồng bộ User lên Supabase
   */
  async function syncUserToSupabase(user) {
    const client = getClient();
    if (!client) return { skipped: true };

    try {
      // Đảm bảo mật khẩu đã được hash
      const passwordHash = window.EurekaSecurity 
        ? await window.EurekaSecurity.hashPassword(user.password)
        : user.password;

      const { data, error } = await client
        .from('users')
        .upsert({
          username: user.username.toLowerCase(),
          display_name: user.displayName || user.username,
          password_hash: passwordHash,
          role: user.role || 'sale',
          updated_at: new Date().toISOString()
        }, { onConflict: 'username' });

      if (error) {
        console.warn('[Supabase] Upsert user error:', error.message);
        return { success: false, error: error.message };
      }
      return { success: true, data };
    } catch (e) {
      return { success: false, error: e.message };
    }
  }

  /**
   * Xóa User trên Supabase
   */
  async function deleteUserFromSupabase(username) {
    const client = getClient();
    if (!client) return { skipped: true };

    try {
      const { error } = await client
        .from('users')
        .delete()
        .eq('username', username.toLowerCase());

      if (error) return { success: false, error: error.message };
      return { success: true };
    } catch (e) {
      return { success: false, error: e.message };
    }
  }

  /**
   * Đồng bộ Lịch sử tính giá lên Supabase
   */
  async function syncHistoryToSupabase(historyEntry) {
    const client = getClient();
    if (!client) return { skipped: true };

    try {
      const payload = historyEntry.data_payload || historyEntry;
      const { data, error } = await client
        .from('calculation_history')
        .insert({
          type: historyEntry.type || payload.type || 'LCL',
          timestamp: historyEntry.timestamp || payload.timestamp || new Date().toISOString(),
          customer_name: historyEntry.customerName || payload.buyerName || '',
          data_payload: payload,
          created_by: historyEntry.creator || payload.createdBy || ''
        });

      if (error) {
        console.error('[Supabase] Lỗi lưu calculation_history:', error.message);
        return { success: false, error: error.message };
      }
      console.log('[Supabase] Đã lưu calculation_history thành công:', payload.id);
      return { success: true, data };
    } catch (e) {
      console.error('[Supabase] Ngoại lệ lưu calculation_history:', e);
      return { success: false, error: e.message };
    }
  }

  /**
   * Tải toàn bộ Lịch sử tính toán trong 30 ngày gần nhất từ Supabase về client (Phân quyền người dùng)
   */
  async function loadHistoryFromSupabase(days = 30) {
    const client = getClient();
    if (!client) return [];

    let currentUsername = '';
    let isAdmin = false;
    try {
      const loggedUserStr = sessionStorage.getItem('eureka_logged_in_user');
      if (loggedUserStr) {
        const u = JSON.parse(loggedUserStr);
        currentUsername = (u.username || '').toLowerCase().trim();
        isAdmin = (u.role === 'admin' || currentUsername === 'admin');
      }
    } catch (e) {}

    try {
      // Mốc thời gian 30 ngày gần nhất
      const sinceDate = new Date(Date.now() - days * 24 * 60 * 60 * 1000).toISOString();
      let query = client
        .from('calculation_history')
        .select('*')
        .gte('created_at', sinceDate);

      // Phân quyền: User thường chỉ tải lịch sử do chính mình tạo
      if (!isAdmin && currentUsername) {
        query = query.ilike('created_by', currentUsername);
      }

      const { data, error } = await query
        .order('created_at', { ascending: false })
        .limit(2000);

      if (error || !data) {
        console.error('[Supabase] Lỗi tải calculation_history:', error);
        return [];
      }
      let historyList = data.map(h => {
        let p = h.data_payload;
        if (p && p.data_payload) p = p.data_payload;
        return p || h;
      });

      // Lớp lọc bảo mật dự phòng bổ sung trên Client
      if (!isAdmin && currentUsername) {
        historyList = historyList.filter(item => {
          const creator = String(item.createdBy || item.creator || (item.data_payload && item.data_payload.createdBy) || '').toLowerCase().trim();
          return creator === currentUsername;
        });
      }
      return historyList;
    } catch (e) {
      console.error('[Supabase] Lỗi tải calculation_history:', e);
      return [];
    }
  }

  /**
   * Xóa Lịch sử tính giá trên Supabase
   */
  async function deleteHistoryFromSupabase(id) {
    const client = getClient();
    if (!client) return { skipped: true };

    try {
      const { error } = await client
        .from('calculation_history')
        .delete()
        .filter('data_payload->>id', 'eq', String(id));

      if (error) return { success: false, error: error.message };
      return { success: true };
    } catch (e) {
      return { success: false, error: e.message };
    }
  }

  /**
   * Đồng bộ IP log lên Supabase
   */
  async function syncIpLogToSupabase(logEntry) {
    const client = getClient();
    if (!client) return { skipped: true };

    try {
      await client
        .from('ip_logs')
        .insert({
          username: logEntry.username,
          status: logEntry.status,
          ip: logEntry.ip,
          details: logEntry.details,
          timestamp: logEntry.timestamp || new Date().toISOString()
        });
      return { success: true };
    } catch (e) {
      return { success: false, error: e.message };
    }
  }

  async function fetchTariffsViaRest(url, key, accessToken) {
    try {
      const resp = await fetch(`${url}/rest/v1/tariffs?id=eq.00000000-0000-0000-0000-000000000001&select=tariff_data,updated_at`, {
        method: 'GET',
        headers: {
          'apikey': key,
          'Authorization': `Bearer ${accessToken || key}`,
          'Content-Type': 'application/json'
        }
      });
      if (!resp.ok) return null;
      const rows = await resp.json();
      if (Array.isArray(rows) && rows.length > 0 && rows[0].tariff_data) {
        return rows[0].tariff_data;
      }
    } catch (_) {}
    return null;
  }

  /**
   * Tải toàn bộ dữ liệu từ 7 bảng trên Supabase về Client (Phân quyền bảo mật tuyệt đối)
   */
  async function loadAllFromSupabase() {
    const { url, key } = getSupabaseConfig();
    const client = getClient();
    if (!client) {
      const token = await getActiveAccessToken(url, key, null);
      const restTariffs = await fetchTariffsViaRest(url, key, token);
      return restTariffs ? { tariffs: restTariffs } : null;
    }

    let currentUsername = '';
    let isAdmin = false;
    try {
      const loggedUserStr = sessionStorage.getItem('eureka_logged_in_user');
      if (loggedUserStr) {
        const u = JSON.parse(loggedUserStr);
        currentUsername = (u.username || '').toLowerCase().trim();
        isAdmin = (u.role === 'admin' || currentUsername === 'admin');
      }
    } catch (e) {}

    try {
      const sinceDate = new Date(Date.now() - 30 * 24 * 60 * 60 * 1000).toISOString();
      const since7Days = new Date(Date.now() - 7 * 24 * 60 * 60 * 1000).toISOString();

      // Chỉ admin mới được truy vấn danh sách toàn bộ users và ip_logs
      const usersPromise = isAdmin 
        ? client.from('users').select('*') 
        : Promise.resolve({ data: [] });
      const logsPromise = isAdmin 
        ? client.from('ip_logs').select('*').gte('timestamp', since7Days).order('timestamp', { ascending: false }).limit(200) 
        : Promise.resolve({ data: [] });

      // Buyers: Nếu là user thường, chỉ query buyers của chính mình
      let buyersQuery = client.from('buyers').select('*');
      if (!isAdmin && currentUsername) {
        buyersQuery = buyersQuery.ilike('created_by', currentUsername);
      }

      // History: Nếu là user thường, chỉ query history của chính mình
      let historyQuery = client.from('calculation_history').select('*').gte('created_at', sinceDate);
      if (!isAdmin && currentUsername) {
        historyQuery = historyQuery.ilike('created_by', currentUsername);
      }
      historyQuery = historyQuery.order('created_at', { ascending: false }).limit(2000);

      const [usersRes, buyersRes, historyRes, tariffsRes, sellerRes, toolsRes, logsRes] = await Promise.all([
        usersPromise,
        buyersQuery,
        historyQuery,
        client.from('tariffs').select('*').eq('id', '00000000-0000-0000-0000-000000000001').maybeSingle(),
        client.from('seller').select('*').limit(1).maybeSingle(),
        client.from('cong_cu_ho_tro').select('*'),
        logsPromise
      ]);

      const sellerData = sellerRes.data ? {
        name: sellerRes.data.name || '',
        address: sellerRes.data.address || '',
        office: sellerRes.data.office || '',
        phone: sellerRes.data.phone || '',
        taxCode: sellerRes.data.tax_code || '',
        representative: sellerRes.data.representative || '',
        position: sellerRes.data.position || '',
        bankAccount: sellerRes.data.bank_account || '',
        bankName: sellerRes.data.bank_name || ''
      } : null;

      const toolsData = (toolsRes.data || []).map(t => ({
        name: t.name || '',
        url: t.url || '',
        description: t.description || ''
      }));

      let historyData = (historyRes.data || []).map(h => {
        let p = h.data_payload;
        if (p && p.data_payload) p = p.data_payload;
        return p || h;
      });

      if (!isAdmin && currentUsername) {
        historyData = historyData.filter(h => {
          const creator = String(h.createdBy || h.creator || (h.data_payload && h.data_payload.createdBy) || '').toLowerCase().trim();
          return creator === currentUsername;
        });
      }

      let buyersData = (buyersRes.data || []).map(b => ({
        name: b.name,
        address: b.address,
        taxCode: b.tax_code,
        phone: b.phone,
        email: b.email,
        representative: b.representative,
        position: b.position,
        createdBy: b.created_by
      }));

      if (!isAdmin && currentUsername) {
        buyersData = buyersData.filter(b => String(b.createdBy || '').toLowerCase().trim() === currentUsername);
      }

      return {
        accounts: isAdmin ? (usersRes.data || []).map(u => ({
          username: u.username,
          displayName: u.display_name,
          password: u.password_hash,
          role: u.role
        })) : [],
        buyers: buyersData,
        history: historyData,
        tariffs: (tariffsRes && tariffsRes.data && tariffsRes.data.tariff_data)
          ? tariffsRes.data.tariff_data
          : await fetchTariffsViaRest(url, key, await getActiveAccessToken(url, key, client)),
        seller: sellerData,
        tools: toolsData,
        ip_logs: isAdmin ? (logsRes.data || []).map(l => ({
          username: l.username,
          status: l.status,
          ip: l.ip,
          details: l.details,
          timestamp: l.timestamp || l.created_at
        })) : []
      };
    } catch (e) {
      console.warn('[Supabase] Failed to load data from Supabase:', e);
      return null;
    }
  }

    /**
     * Helpers xác thực & REST API fallback cho Supabase (chống đứt SDK/CDN)
     */
    function persistSbTokens(accessToken, refreshToken) {
      try {
        if (accessToken) {
          localStorage.setItem('eureka_sb_access_token', accessToken);
          sessionStorage.setItem('eureka_sb_access_token', accessToken);
        }
        if (refreshToken) {
          localStorage.setItem('eureka_sb_refresh_token', refreshToken);
          sessionStorage.setItem('eureka_sb_refresh_token', refreshToken);
        }
      } catch (_) {}
    }

    function isJwtExpired(token) {
      if (!token || typeof token !== 'string') return true;
      try {
        const parts = token.split('.');
        if (parts.length !== 3) return true;
        const b64 = parts[1].replace(/-/g, '+').replace(/_/g, '/');
        const payload = JSON.parse(atob(b64));
        if (!payload || !payload.exp) return false;
        return Date.now() >= (payload.exp * 1000) - 60000;
      } catch (_) {
        return true;
      }
    }

    function getStoredAuthTokens(url) {
      let accessToken = null;
      let refreshToken = null;
      try {
        accessToken = sessionStorage.getItem('eureka_sb_access_token') || localStorage.getItem('eureka_sb_access_token');
        refreshToken = sessionStorage.getItem('eureka_sb_refresh_token') || localStorage.getItem('eureka_sb_refresh_token');
      } catch (_) {}

      if (!accessToken || !refreshToken) {
        try {
          const refMatch = String(url || '').match(/^https:\/\/([a-z0-9-]+)\.supabase\.co/i);
          if (refMatch) {
            const raw = localStorage.getItem('sb-' + refMatch[1] + '-auth-token') || sessionStorage.getItem('sb-' + refMatch[1] + '-auth-token');
            if (raw) {
              const parsed = JSON.parse(raw);
              const sess = parsed.currentSession || parsed.session || parsed;
              if (!accessToken && sess && sess.access_token) accessToken = sess.access_token;
              if (!refreshToken && sess && sess.refresh_token) refreshToken = sess.refresh_token;
            }
          }
        } catch (_) {}
      }
      return { accessToken, refreshToken };
    }

    async function refreshTokenViaRest(url, key, refreshToken) {
      if (!refreshToken) return null;
      try {
        const resp = await fetch(`${url}/auth/v1/token?grant_type=refresh_token`, {
          method: 'POST',
          headers: {
            'apikey': key,
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({ refresh_token: refreshToken })
        });
        if (!resp.ok) return null;
        const data = await resp.json();
        if (data && data.access_token) {
          persistSbTokens(data.access_token, data.refresh_token || refreshToken);
          return data.access_token;
        }
      } catch (_) {}
      return null;
    }

    async function getActiveAccessToken(url, key, client) {
      if (client && client.auth) {
        try {
          const { data: sData } = await client.auth.getSession();
          if (sData && sData.session && sData.session.access_token && !isJwtExpired(sData.session.access_token)) {
            persistSbTokens(sData.session.access_token, sData.session.refresh_token);
            return sData.session.access_token;
          }
          const { data: rData } = await client.auth.refreshSession();
          if (rData && rData.session && rData.session.access_token) {
            persistSbTokens(rData.session.access_token, rData.session.refresh_token);
            return rData.session.access_token;
          }
        } catch (_) {}
      }

      const stored = getStoredAuthTokens(url);
      if (stored.accessToken && !isJwtExpired(stored.accessToken)) {
        return stored.accessToken;
      }
      if (stored.refreshToken) {
        const refreshed = await refreshTokenViaRest(url, key, stored.refreshToken);
        if (refreshed) return refreshed;
      }
      return null;
    }

    async function upsertTariffsViaRest(url, key, accessToken, tariffs) {
      try {
        const resp = await fetch(`${url}/rest/v1/tariffs?on_conflict=id`, {
          method: 'POST',
          headers: {
            'apikey': key,
            'Authorization': `Bearer ${accessToken || key}`,
            'Content-Type': 'application/json',
            'Prefer': 'resolution=merge-duplicates,return=representation'
          },
          body: JSON.stringify({
            id: '00000000-0000-0000-0000-000000000001',
            version: 'v4',
            tariff_data: tariffs,
            updated_at: new Date().toISOString()
          })
        });
        const text = await resp.text();
        let parsed = null;
        try { parsed = text ? JSON.parse(text) : null; } catch (_) {}
        if (!resp.ok) {
          const errMsg = (parsed && (parsed.message || parsed.error_description || parsed.error || parsed.hint)) || `HTTP ${resp.status}`;
          return { success: false, error: errMsg, status: resp.status };
        }
        return { success: true, data: parsed, via: 'rest' };
      } catch (e) {
        return { success: false, error: e.message };
      }
    }

    /**
     * Đồng bộ Bảng giá Tariffs lên Supabase theo thời gian thực (SDK + REST fallback)
     */
    async function syncTariffsToSupabase(tariffs) {
      const { url, key } = getSupabaseConfig();
      const client = getClient();

      // 1. Thử qua Supabase SDK nếu sẵn sàng
      if (client) {
        try {
          let sdkToken = null;
          if (client.auth) {
            try {
              const { data: sData } = await client.auth.getSession();
              if (sData && sData.session && !isJwtExpired(sData.session.access_token)) {
                sdkToken = sData.session.access_token;
                persistSbTokens(sData.session.access_token, sData.session.refresh_token);
              } else {
                const { data: rData } = await client.auth.refreshSession();
                if (rData && rData.session) {
                  sdkToken = rData.session.access_token;
                  persistSbTokens(rData.session.access_token, rData.session.refresh_token);
                }
              }
            } catch (_) {}

            if (!sdkToken) {
              const stored = getStoredAuthTokens(url);
              if (stored.accessToken && stored.refreshToken && typeof client.auth.setSession === 'function') {
                try {
                  await client.auth.setSession({
                    access_token: stored.accessToken,
                    refresh_token: stored.refreshToken
                  });
                } catch (_) {}
              }
            }
          }

          const { data, error } = await client
            .from('tariffs')
            .upsert({
              id: '00000000-0000-0000-0000-000000000001',
              version: 'v4',
              tariff_data: tariffs,
              updated_at: new Date().toISOString()
            });

          if (!error) {
            return { success: true, data, via: 'sdk' };
          }
          console.warn('[Supabase Realtime] SDK upsert tariffs error, switching to REST fallback:', error.message);
        } catch (e) {
          console.warn('[Supabase Realtime] SDK upsert exception, switching to REST fallback:', e);
        }
      }

      // 2. Fallback trực tiếp qua Native REST API (khi SDK lỗi hoặc bị chặn CDN)
      const accessToken = await getActiveAccessToken(url, key, client);
      const restRes = await upsertTariffsViaRest(url, key, accessToken, tariffs);
      if (restRes.success) {
        return restRes;
      }

      const finalErr = !accessToken
        ? 'Phiên đăng nhập Supabase đã hết hạn — vui lòng đăng xuất và đăng nhập lại'
        : (restRes.error || 'Không thể đồng bộ lên Supabase');
      console.warn('[Supabase Realtime] REST fallback upsert tariffs error:', finalErr);
      return { success: false, error: finalErr };
    }

    /**
     * Đồng bộ Thông tin Seller lên Supabase theo thời gian thực
     */
    async function syncSellerToSupabase(seller) {
      const client = getClient();
      if (!client) return { skipped: true };

      try {
        const { data, error } = await client
          .from('seller')
          .upsert({
            id: '00000000-0000-0000-0000-000000000001',
            name: seller.name || '',
            address: seller.address || '',
            office: seller.office || '',
            phone: String(seller.phone || ''),
            tax_code: String(seller.taxCode || ''),
            representative: seller.representative || '',
            position: seller.position || '',
            bank_account: String(seller.bankAccount || ''),
            bank_name: seller.bankName || '',
            updated_at: new Date().toISOString()
          });

        if (error) {
          console.warn('[Supabase Realtime] Upsert seller error:', error.message);
          return { success: false, error: error.message };
        }
        return { success: true, data };
      } catch (e) {
        return { success: false, error: e.message };
      }
    }

    /**
     * Đồng bộ Công cụ hỗ trợ lên Supabase theo thời gian thực
     */
    async function syncSupportToolsToSupabase(tools) {
      const client = getClient();
      if (!client) return { skipped: true };

      try {
        await client.from('cong_cu_ho_tro').delete().neq('id', '00000000-0000-0000-0000-000000000000');
        if (tools && tools.length > 0) {
          const rows = tools.map(t => ({
            name: t.name || t.Name || '',
            url: t.url || t.URL || '',
            description: t.description || t.Description || ''
          }));
          const { data, error } = await client.from('cong_cu_ho_tro').insert(rows);
          if (error) return { success: false, error: error.message };
          return { success: true, data };
        }
        return { success: true };
      } catch (e) {
        return { success: false, error: e.message };
      }
    }

    return {
      getSupabaseConfig,
      setSupabaseConfig,
      getClient,
      isConfigured,
      // Operations
      syncBuyerToSupabase,
      deleteBuyerFromSupabase,
      syncUserToSupabase,
      deleteUserFromSupabase,
      syncHistoryToSupabase,
      deleteHistoryFromSupabase,
      loadHistoryFromSupabase,
      syncIpLogToSupabase,
      syncTariffsToSupabase,
      syncSellerToSupabase,
      syncSupportToolsToSupabase,
      loadAllFromSupabase
    };
})();

console.log('[Supabase] Eureka DB & Dual-Sync Module loaded');
