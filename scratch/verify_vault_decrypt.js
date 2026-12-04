const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

// Read vault.data.js
const vaultFile = fs.readFileSync(path.join(__dirname, '../website_test/vault.data.js'), 'utf8');
const jsonStr = vaultFile.replace('window.EUREKA_VAULT = ', '').replace(/;$/, '');
const vaultData = JSON.parse(jsonStr);

const SECRET_TOKEN = 'EUREKA_SECURE_TOKEN_2026_X9#mK!';
const salt = Buffer.from(vaultData.salt, 'base64');
const iv = Buffer.from(vaultData.iv, 'base64');
const tag = Buffer.from(vaultData.tag, 'base64');
const ciphertext = Buffer.from(vaultData.ciphertext, 'base64');

const key = crypto.pbkdf2Sync(SECRET_TOKEN, salt, 10000, 32, 'sha256');
const decipher = crypto.createDecipheriv('aes-256-gcm', key, iv);
decipher.setAuthTag(tag);

let decrypted = decipher.update(ciphertext, 'binary', 'utf8');
decrypted += decipher.final('utf8');

const payload = JSON.parse(decrypted);
console.log('Decryption SUCCESSFUL!');
console.log('Payload HTML length:', payload.html.length);
console.log('Payload JS length:', payload.js.length);
console.log('Contains app-refresh-btn?', payload.html.includes('app-refresh-btn'));
console.log('Contains dual storage?', payload.js.includes('localStorage.getItem(\'eureka_logged_in_user\')'));
