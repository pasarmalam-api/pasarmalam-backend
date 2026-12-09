(() => {
  'use strict';
  const el = id => document.getElementById(id);
  let challenge = '', busy = false;
  const post = (path, body) => api(path, {method:'POST', body:JSON.stringify(body)});
  if (el('mfaLoginForm')) {
    window.login = async () => {
      if (busy) return;
      busy = true; el('loginSubmit').disabled = true; el('status').textContent = '';
      try {
        const data = challenge ? await post('/api/auth/admin-mfa', {challenge, code:el('mfaCode').value.trim()}) : await post('/api/auth/login', {email:el('email').value, password:el('password').value});
        if (data.mfa_required) {
          challenge = data.challenge; el('password').value = ''; el('passwordFields').hidden = true;
          el('mfaFields').hidden = false; el('loginSubmit').textContent = 'Verify and sign in'; el('mfaCode').focus();
        } else {
          if (!data.token || data.user?.role !== 'admin') throw new Error('Admin access required');
          localStorage.setItem('pm_admin_token', data.token); localStorage.setItem('pm_admin_user', JSON.stringify(data.user)); location.href = 'index.html';
        }
      } catch (error) { el('status').textContent = error.message; }
      finally { busy = false; el('loginSubmit').disabled = false; }
    };
    el('mfaLoginForm').addEventListener('submit', event => { event.preventDefault(); window.login(); });
    el('mfaRestart').addEventListener('click', () => location.reload());
  }
  if (el('mfaSecurity')) {
    const message = text => { el('mfaStatus').textContent = text; };
    api('/api/admin/mfa/status').then(data => {
      message(data.enabled ? 'Two-factor authentication is enabled.' : 'Two-factor authentication is not enabled.');
      el('mfaSetup').hidden = data.enabled || !data.configured;
      if (!data.configured && !data.enabled) message('Setup is unavailable until the server MFA encryption key and production authentication secret are configured.');
    }).catch(error => message(error.message));
    const action = async (button, task) => {
      if (busy) return;
      busy = true; button.disabled = true;
      try { await task(); } catch (error) { message(error.message); }
      finally { busy = false; button.disabled = false; }
    };
    el('mfaStart').addEventListener('click', () => action(el('mfaStart'), async () => {
      const data = await post('/api/admin/mfa/setup', {current_password:el('mfaPassword').value});
      el('mfaPassword').value = ''; el('mfaQr').src = data.qr; el('mfaSecret').textContent = data.secret;
      el('mfaEnrollment').hidden = false; message('Scan the QR with your authenticator, then enter its six-digit code. Setup expires in ten minutes.');
    }));
    el('mfaConfirm').addEventListener('click', () => action(el('mfaConfirm'), async () => {
      const data = await post('/api/admin/mfa/confirm', {code:el('mfaSetupCode').value.trim()});
      localStorage.setItem('pm_admin_token', data.token); el('mfaSecret').textContent = ''; el('mfaQr').removeAttribute('src');
      el('mfaSetupCode').value = ''; el('mfaSetup').hidden = true; el('mfaRecoveryCodes').replaceChildren();
      data.recovery_codes.forEach(code => { const item = document.createElement('li'); item.textContent = code; el('mfaRecoveryCodes').append(item); });
      el('mfaRecovery').hidden = false; message('Two-factor authentication is enabled. Previous admin sessions have been signed out.');
    }));
    el('mfaSaved').addEventListener('click', () => { el('mfaRecoveryCodes').replaceChildren(); el('mfaRecovery').hidden = true; });
  }
})();
