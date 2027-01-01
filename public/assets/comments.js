// Comments under a blog post. The section stays hidden until the API answers.
(function () {
  var box = document.getElementById('comments');
  if (!box || !window.fetch) return;
  var post = box.dataset.post, list = box.querySelector('.c-list'), form = box.querySelector('form'),
    status = box.querySelector('.c-status'), button = form.querySelector('button'),
    siteKey, widget, token = '', waiting = null, loading = false;

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text) e.textContent = text;
    return e;
  }
  function say(text, bad) { status.textContent = text; status.classList.toggle('bad', !!bad); }

  fetch('/api/comments?post=' + encodeURIComponent(post)).then(function (r) { return r.json(); }).then(function (d) {
    if (!d.enabled) return;
    siteKey = d.siteKey;
    d.comments.forEach(function (c) {
      var li = el('li'), p = el('p', 'c-head'), name = el('strong', '', c.name), time = el('time', '', new Date(c.created)
        .toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' })), body = el('p', 'c-body', c.body);
      name.dir = body.dir = 'auto';
      time.dateTime = c.created;
      p.append(name, time);
      li.append(p, body);
      list.append(li);
    });
    list.hidden = !d.comments.length;
    box.hidden = false;
    if (location.hash === '#comments') box.scrollIntoView();
  }).catch(function () {});

  // Turnstile, Cloudflare's spam check, loads only once someone starts to write.
  function settle(t) { token = t; if (waiting) { waiting(t); waiting = null; } }
  function loadCheck() {
    if (loading) return;
    loading = true;
    var s = document.createElement('script');
    s.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit';
    s.onload = function () {
      widget = window.turnstile.render(box.querySelector('.c-check'), {
        sitekey: siteKey, appearance: 'interaction-only', size: 'flexible',
        theme: document.documentElement.dataset.themeNow === 'dark' ? 'dark' : 'light',
        callback: settle,
        'expired-callback': function () { token = ''; },
        'error-callback': function () { settle(''); return true; }
      });
    };
    s.onerror = function () { loading = false; s.remove(); settle(''); };
    document.head.append(s);
  }
  function getToken() {
    if (token) return Promise.resolve(token);
    loadCheck();
    return new Promise(function (done) {
      waiting = done;
      setTimeout(function () { if (waiting === done) { waiting = null; done(''); } }, 60000);
    });
  }
  function resetCheck() { token = ''; if (widget !== undefined) window.turnstile.reset(widget); }

  form.addEventListener('focusin', loadCheck);
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    if (button.disabled) return;
    button.disabled = true;
    say('Sending…');
    getToken().then(function (t) {
      if (!t) throw new Error('The spam check could not run. Please reload the page and try again.');
      return fetch('/api/comments', {
        method: 'POST', headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ post: post, name: form.elements.name.value, body: form.elements.body.value, token: t })
      });
    }).then(function (r) {
      return r.json().then(function (d) { if (!r.ok) throw new Error(d.error); });
    }).then(function () {
      form.elements.body.value = '';
      say('Thank you. Your comment will appear here once I have approved it.');
    }).catch(function (err) {
      say(err instanceof TypeError || err instanceof SyntaxError ? 'The comment could not be sent. Please try again.' : err.message, true);
    }).then(function () { button.disabled = false; resetCheck(); });
  });
})();
