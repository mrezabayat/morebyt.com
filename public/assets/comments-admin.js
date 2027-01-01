// Approves and deletes comments on /comments-admin/. The key is kept until the tab is closed.
// Opened from a notification email (#review=<token>), it shows only that comment and needs no key.
(function () {
  var login = document.getElementById('login'), out = document.getElementById('out'), status = document.getElementById('status'),
    one = document.getElementById('one'), review = (location.hash.match(/^#review=([\w.]+)$/) || [])[1],
    KEY = 'morebyt-comments-key', key = sessionStorage.getItem(KEY) || '';

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text) e.textContent = text;
    return e;
  }
  function api(data) {
    return fetch('/api/admin/comments', {
      method: data ? 'POST' : 'GET',
      headers: Object.assign({ authorization: 'Bearer ' + key }, data ? { 'content-type': 'application/json' } : {}),
      body: data ? JSON.stringify(data) : undefined
    }).then(function (r) {
      return r.json().then(function (d) {
        if (r.status === 401) { sessionStorage.removeItem(KEY); login.hidden = false; out.hidden = true; }
        if (!r.ok) throw new Error(d.error);
        return d;
      });
    });
  }
  function fail(e) { status.textContent = e.message; }

  function call(data) {
    return fetch('/api/review', {
      method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(data)
    }).then(function (r) {
      return r.json().then(function (d) { if (!r.ok) throw new Error(d.error); return d; });
    });
  }

  // act(comment, action) runs when a button is pressed
  function item(c, act) {
    var li = el('li'), head = el('p', 'c-head'), name = el('strong', '', c.name), link = el('a', '', c.post),
      body = el('p', 'c-body', c.body), row = el('div', 'actions');
    name.dir = body.dir = 'auto';
    link.href = '/blog/' + c.post + '/#comments';
    head.append(name, el('time', '', new Date(c.created).toLocaleString('en-GB', { dateStyle: 'medium', timeStyle: 'short' })), link);
    (c.status === 'pending' ? ['Approve', 'Delete'] : ['Hide', 'Delete']).forEach(function (label) {
      var b = el('button', 'btn ' + (label === 'Approve' ? 'btn-primary' : 'btn-ghost'), label);
      b.type = 'button';
      b.onclick = function () {
        if (label === 'Delete' && !confirm('Delete this comment by ' + c.name + '? This cannot be undone.')) return;
        act(c, label.toLowerCase());
      };
      row.append(b);
    });
    li.append(head, body, row);
    return li;
  }
  function act(c, action) { api({ id: c.id, action: action }).then(load).catch(fail); }
  function actOne(c, action) { showOne(action); }
  function showOne(action) {
    call({ token: review, action: action }).then(function (d) {
      var c = d.comment;
      status.textContent = '';
      one.querySelector('h2').textContent = !c ? 'Deleted' : c.status === 'pending' ? 'Waiting for your approval' : 'Published';
      one.querySelector('ol').replaceChildren.apply(one.querySelector('ol'), c ? [item(c, actOne)] : []);
      one.hidden = false;
    }).catch(fail);
  }
  function load() {
    return api().then(function (d) {
      login.hidden = true;
      out.hidden = false;
      status.textContent = '';
      ['pending', 'approved'].forEach(function (s) {
        var found = d.comments.filter(function (c) { return c.status === s; }), ul = document.getElementById(s);
        ul.replaceChildren.apply(ul, found.length ? found.map(function (c) { return item(c, act); }) : [el('li', 'muted', 'None.')]);
        document.getElementById(s + '-n').textContent = found.length;
      });
    });
  }
  login.addEventListener('submit', function (e) {
    e.preventDefault();
    key = login.elements.key.value.trim();
    load().then(function () { sessionStorage.setItem(KEY, key); login.reset(); }).catch(fail);
  });
  // A second link opened in the same tab only changes the hash.
  window.addEventListener('hashchange', function () { location.reload(); });
  if (review) { login.hidden = true; showOne('view'); return; }
  if (key) load().catch(fail);
})();
