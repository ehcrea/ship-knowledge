// The games are not in the page's script: game/sail.js (the bay) and game/dive.js (the dive) are fetched when a visitor opens them.
// sail.py fills in the files and the names of the exercises. Until a game is there, this stands in for it.
const SAIL = (() => {
  const FILES = /*FILES*/, EX = () => (/*EX*/), DX = () => (/*DX*/), got = {}; let core = null, dive = null, change = () => {}, want = null, wantD = null, bad = false, busy = '';
  const get = (f) => got[f] || (got[f] = new Promise((ok, no) => { const s = document.createElement('script'); s.src = (window.SK_BASE || '../../') + FILES[f]; s.onload = ok; s.onerror = () => { delete got[f]; s.remove(); no(new Error(f)); }; document.head.appendChild(s); }));
  function load(under) { // the dive borrows its tools from the bay, and the craft from the 3D models
    if (busy || (under ? dive : core)) return; busy = under ? 'dive' : 'sail'; bad = false;
    Promise.all([get('sail'), ...(under ? [get('dive'), H3D.mesh('submersible')] : [])]).then(([, , mesh]) => {
      if (!core) { core = window.SKGAME.sail(t, TOUCH); core.onChange(change); if (want) core.exercise(want); }
      if (under && !dive) { dive = window.SKGAME.dive(t, core.kit, mesh); dive.onChange(change); if (wantD) dive.exercise(wantD); }
    }).catch(() => { bad = true; }).then(() => { busy = ''; change(); });
  }
  return {
    exIds: () => Object.keys(EX()), title: (id) => EX()[id] || DX()[id], diveIds: () => Object.keys(DX()), diveNow: () => (dive ? (dive.exNow() || {}).id || null : wantD),
    dive(id) { if (!dive) wantD = id; else if (id ? (dive.exNow() || {}).id !== id : dive.exNow()) dive.exercise(id); }, exNow: () => (core ? core.exNow() : want ? { id: want } : null),
    exercise(id) { if (core) core.exercise(id); else want = id; }, onChange(fn) { change = fn; if (core) core.onChange(fn); if (dive) dive.onChange(fn); },
    // After each render of the page: fetch what it shows, and let the games find their place in it, or stop
    sync() {
      if (typeof document === 'undefined') return; if (core) core.sync(); if (dive) dive.sync(); if (bad) return;
      if (document.querySelector('dive-view')) load(true); else if (document.querySelector('sail-view')) load(false);
    },
    // the words and buttons round the picture
    block(under) {
      const G = under ? dive : core; if (G) return Object.assign({ wait: '', again: false }, G.block());
      return { wait: bad ? t('The game could not be loaded. Check your connection.') : t('Loading the game…'), again: bad, retry: t('Try again'), pickRetry: () => { bad = false; load(under); change(); }, ready: false, ex: {}, groups: [], tip: '', look: '', keys: '', note: '' };
    },
  };
})();
