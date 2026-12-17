// HypnoPlugins mailing list: every <form class="join"> adds the email to the list.
// KIT_FORM: the id of the Kit (kit.com) form. Until it is set, signups are emailed to hypnoisesound@gmail.com.
(() => {
  const KIT_FORM = '10336469';
  const css = `.join{display:flex;flex-wrap:wrap;gap:10px;margin-top:6px}
.join input[type=email]{flex:1 1 220px;min-height:46px;padding:0 14px;border-radius:10px;border:1px solid var(--line);background:rgba(12,11,15,.7);color:var(--ink);font:500 16px var(--f)}
.join input[type=email]:focus{border-color:var(--acc,var(--gold))}
.join .hp{position:absolute;left:-9999px;width:1px;height:1px;opacity:0}
.join .jnote{flex-basis:100%;margin:2px 0 0;color:var(--mute);font-size:13.5px}
.join .jnote.err{color:#ff8a70}
.join button[disabled]{opacity:.6;cursor:wait}
.joined{margin-top:6px;padding:14px 16px;border-radius:10px;border:1px solid var(--acc2,var(--gold));background:rgba(138,127,208,.12);font-weight:600}`;
  const st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
  document.querySelectorAll('form.join').forEach(form => {
    const interest = form.dataset.interest || 'HypnoPlugins news';
    form.insertAdjacentHTML('beforeend', '<input type="text" name="_honey" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true"><p class="jnote" role="status"></p><p class="jnote">Juan Fontoira Moyer uses your email to send you this news. To see, correct or delete your data, or for more detail: <a href="/privacy/">privacy policy</a>.</p>');
    form.querySelector('.jnote').textContent = form.dataset.note || 'Launches, offers and bundles. No spam, unsubscribe anytime.';
    form.addEventListener('submit', async e => {
      e.preventDefault();
      const email = form.querySelector('input[type=email]').value.trim(), btn = form.querySelector('button'), note = form.querySelector('.jnote');
      if (form._honey.value) return;
      btn.disabled = true; const label = btn.textContent; btn.textContent = 'Joining…'; note.classList.remove('err');
      const ctl = new AbortController(), tm = setTimeout(() => ctl.abort(), 25000);
      try {
        const r = KIT_FORM
          ? await fetch(`https://app.kit.com/forms/${KIT_FORM}/subscriptions`, { method: 'POST', signal: ctl.signal, headers: { Accept: 'application/json', 'Content-Type': 'application/x-www-form-urlencoded' }, body: new URLSearchParams({ email_address: email, 'fields[interest]': interest }) })
          : await fetch('https://formsubmit.co/ajax/hypnoisesound@gmail.com', { method: 'POST', signal: ctl.signal, headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify({ email, interest, _subject: 'New HypnoPlugins subscriber: ' + interest, _template: 'table', _captcha: 'false' }) });
        if (!r.ok) throw new Error(r.status);
        const d = document.createElement('div'); d.className = 'joined'; d.setAttribute('role', 'status');
        d.textContent = KIT_FORM ? '✓ Almost there: check your inbox to confirm.' : '✓ You are on the list. We will email you first.';
        form.replaceWith(d);
      } catch (err) {
        btn.disabled = false; btn.textContent = label; note.classList.add('err');
        note.innerHTML = 'Could not join right now. Please try again, or <a href="mailto:hypnoisesound@gmail.com?subject=' + encodeURIComponent('Add me to the list: ' + interest) + '">email us</a>.';
      } finally { clearTimeout(tm); }
    });
  });
})();
