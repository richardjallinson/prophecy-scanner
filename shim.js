/* Minimal stand-in for the dashboard runtime: loads data.json and runs the page's drawings. */
(function () {
  var D = {}, loaded = false, draws = {};
  window.READONLY = true;
  window.claude = { use: function () { return Promise.resolve(null); } };
  function vis(e) { for (var p = e; p; p = p.parentElement) { if (p.hidden) return false; } return true; }
  function run(n) { document.querySelectorAll('[data-draw="' + n + '"]').forEach(function (e) { if (vis(e)) { try { draws[n](e); } catch (err) { console.error(n, err); } } }); }
  function runAll() { Object.keys(draws).forEach(run); }
  window.dash = {
    data: function (id) { return loaded ? { status: 'ok', data: D[id] || [] } : { status: 'loading', data: [] }; },
    draw: function (n, fn) { if (fn === undefined) { run(n); return; } draws[n] = typeof fn === 'function' ? fn : function (e) { var m = fn.mount && fn.mount(e); if (fn.update) fn.update(e, m); }; },
    onData: function () {}, colors: ['#4c86f5'], params: function () { return {}; },
    setLink: function (n) { try { history.replaceState(null, '', '#' + n); } catch (e) {} setTimeout(runAll, 0); }
  };
  function load() {
    return fetch('data.json?t=' + Date.now(), { cache: 'no-store' }).then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); }).then(function (j) {
      Object.assign(D, j); window.__updated = j.updated; loaded = true; runAll(); return true;
    }).catch(function () { loaded = true; runAll(); return false; });
  }
  window.dash.reload = load;
  document.addEventListener('DOMContentLoaded', function () { runAll(); load(); });
  var rt; window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(runAll, 150); });
})();
