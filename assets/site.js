const ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" aria-hidden="true"><path d="M4 12h15M13 6l6 6-6 6"/></svg>';
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const TAG = {V:'<span class="tg v">V</span>', NEW:'<span class="tg n">New</span>', HOT:'<span class="tg s">Spicy</span>'};
document.querySelectorAll('[data-ticker]').forEach(t => { const words = t.dataset.ticker.split('|'); const one = words.map(w => `<span>${esc(w)}</span>`).join(''); t.innerHTML = one + one; });

// Replace these placeholders with real Google reviews: {name:'First name', stars:5, text:'Their words'}
// REVIEWS: paste real Google reviews here, word for word, and the section appears on the site.
// Example: {name:'Sarah', stars:5, text:'Best pizza I have had in Huddersfield.'},
const REVIEWS = [
  {placeholder:true, name:'', stars:5, text:''}
];
const STAR = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.5l2.9 6 6.6.9-4.8 4.6 1.2 6.5L12 17.4l-5.9 3.1 1.2-6.5L2.5 9.4l6.6-.9z"/></svg>';
const revCard = (r, clone) => `<div class="rev${r.placeholder ? ' ph' : ''}"${clone ? ' aria-hidden="true"' : ''}><div class="stars"${r.placeholder ? '' : ` role="img" aria-label="${r.stars} out of 5 stars"`}>${STAR.repeat(r.stars)}</div><span class="q" aria-hidden="true">“</span><p>${esc(r.text)}</p><span class="who">${esc(r.name)}</span></div>`;
const revSec = document.querySelector('[aria-labelledby="rev-h"]');
if (revSec && REVIEWS.every(r => r.placeholder)) revSec.hidden = true;
else if (revSec) document.getElementById('rev-track').innerHTML = REVIEWS.map(r => revCard(r)).join('') + REVIEWS.map(r => revCard(r, true)).join('');

const hdr = document.getElementById('hdr');
const setSolid = () => hdr.classList.toggle('solid', window.scrollY > 40);
const mnav = document.getElementById('mnav'), burger = document.getElementById('burger');
function closeMenu(){ mnav.hidden = true; burger.setAttribute('aria-expanded', 'false'); document.body.style.overflow = ''; }
burger.addEventListener('click', () => { mnav.hidden = false; burger.setAttribute('aria-expanded', 'true'); document.body.style.overflow = 'hidden'; document.getElementById('mclose').focus(); });
document.getElementById('mclose').addEventListener('click', closeMenu);
mnav.addEventListener('click', e => { if (e.target.closest('a')) closeMenu(); });
document.addEventListener('keydown', e => { if (e.key === 'Escape' && !mnav.hidden) { closeMenu(); burger.focus(); } });
addEventListener('scroll', setSolid, {passive:true});
setSolid();
const mega = document.getElementById('mega');
function fitMega(){ const box = mega.parentElement; mega.style.fontSize = '100px'; const w = mega.getBoundingClientRect().width; if (w) mega.style.fontSize = (100 * box.clientWidth / w) + 'px'; }
fitMega(); addEventListener('resize', fitMega); if (document.fonts) document.fonts.ready.then(fitMega);
const vid = document.getElementById('hero-video'), vt = document.getElementById('vtoggle');
if (vid && vt) {
const PLAY = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7 4l13 8-13 8z"/></svg>', PAUSE = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6 4h4v16H6zM14 4h4v16h-4z"/></svg>';
const setVt = () => { const on = !vid.paused; vt.innerHTML = on ? PAUSE : PLAY; vt.setAttribute('aria-label', on ? 'Pause video' : 'Play video'); };
if (matchMedia('(prefers-reduced-motion: reduce)').matches) { vid.removeAttribute('autoplay'); vid.pause(); }
vid.addEventListener('play', setVt); vid.addEventListener('pause', setVt); setVt();
vt.addEventListener('click', () => { if (vid.paused) vid.play().catch(() => {}); else vid.pause(); });
}

/* Spam protection.
   1. Honeypot: a hidden "bot-field" that people never see. Bots fill it in, Netlify rejects those.
   2. Google reCAPTCHA (the "I'm not a robot" tick box). The site key below is filled in
      automatically on deploy from the SITE_RECAPTCHA_KEY setting in Netlify (see README).
      Until that setting exists the tick box stays hidden and forms still work with the honeypot. */
const RECAPTCHA_KEY = '__RECAPTCHA_SITE_KEY__';
const CAPTCHA_ON = !RECAPTCHA_KEY.startsWith('__');
const capIds = new Map();
let capLoading = null;
function loadCaptcha() {
  if (!CAPTCHA_ON) return Promise.resolve(false);
  if (!capLoading) capLoading = new Promise(ok => {
    window.ccCaptchaReady = () => ok(true);
    const sc = document.createElement('script');
    sc.src = 'https://www.google.com/recaptcha/api.js?onload=ccCaptchaReady&render=explicit&hl=en-GB';
    sc.async = true; sc.defer = true; sc.onerror = () => ok(false);
    document.head.appendChild(sc);
  });
  return capLoading;
}
async function renderCaptchas() {
  if (!(await loadCaptcha())) return;
  document.querySelectorAll('form[data-form]').forEach(f => {
    const slot = f.querySelector('.cap-slot');
    if (!slot || capIds.has(f) || !f.offsetParent) return;
    slot.hidden = false;
    const holder = document.createElement('div'); holder.className = 'g-recaptcha'; slot.appendChild(holder);
    capIds.set(f, grecaptcha.render(holder, { sitekey: RECAPTCHA_KEY, size: slot.clientWidth < 310 ? 'compact' : 'normal' }));
  });
}
/* Only load Google's script when someone opens a page with a form on it. */
const capCheck = () => setTimeout(renderCaptchas, 50);
capCheck();
document.querySelectorAll('form[data-form]').forEach(f => f.addEventListener('focusin', capCheck));
const capReset = f => { if (capIds.has(f)) try { grecaptcha.reset(capIds.get(f)); } catch (x) {} };

document.querySelectorAll('form[data-form]').forEach(f => f.addEventListener('submit', async e => {
  e.preventDefault();
  const bad = [...f.querySelectorAll('[required]')].find(i => !i.value.trim() || (i.type === 'email' && !/^\S+@\S+\.\S+$/.test(i.value)));
  if (bad) { bad.focus(); bad.style.borderColor = 'var(--red)'; return; }
  const kind = f.dataset.form, data = new FormData(f), name = (data.get('name') || '').toString().trim();
  const btn = f.querySelector('button[type=submit]'), label = btn.innerHTML;
  const err = f.querySelector('.ferr'); if (err) err.remove();
  const isBot = (data.get('bot-field') || '').toString() !== '';
  if (!isBot && CAPTCHA_ON && capIds.has(f) && !(data.get('g-recaptcha-response') || '')) {
    f.querySelector('.cap-slot').insertAdjacentHTML('afterend', '<p class="full ferr" role="alert">Please tick the box to show you\'re not a robot.</p>');
    return;
  }
  btn.disabled = true; btn.textContent = 'Sending...';
  try {
    if (isBot) throw 'bot';
    const res = await fetch('/', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: new URLSearchParams(data).toString() });
    if (!res.ok) throw new Error(res.status);
  } catch (x) {
    if (x === 'bot') { f.reset(); }
    else {
    capReset(f);
    btn.disabled = false; btn.innerHTML = label;
    f.insertAdjacentHTML('beforeend', '<p class="full ferr" role="alert">Sorry, that didn\'t send. Please try again, or call or text us on 07908 147711.</p>');
    return;
    }
  }
  const box = document.getElementById('done-' + kind);
  box.innerHTML = `<h3 class="full">Thanks${name ? ', ' + esc(name) : ''}.</h3><p class="full">${kind === 'booking' ? 'Your booking enquiry is on its way to us. We\'ll get back to you as soon as we can to talk through the details.' : 'Your message is on its way to us. We\'ll get back to you as soon as we can.'}</p><div class="full"><button class="btn btn-dline" type="button">Send another</button></div>`;
  box.querySelector('button').addEventListener('click', () => { f.reset(); capReset(f); btn.disabled = false; btn.innerHTML = label; f.hidden = false; box.hidden = true; });
  f.hidden = true; box.hidden = false; box.focus();
}));
