// node tools/tests/lang.test.mjs: checks that each visitor gets one language only (lang/*.js, tools/i18n/embed.py): every text is there, the
// page shows the right language first, a failed or slow download does no harm, and the service worker keeps the languages someone reads.
import fs from 'node:fs';
import vm from 'node:vm';
const read = (p) => fs.readFileSync(new URL('../../' + p, import.meta.url), 'utf8');
let bad = 0, n = 0; const ok = (what, c) => { n++; if (!c) { bad++; console.log('FAIL ' + what); } }, tick = () => new Promise((r) => setImmediate(r));
const L = ['tr', 'nl', 'de'], app = read('app.js'), page = read('design/project/Main.dc.html'), FILES = JSON.parse(page.match(/const I18N_FILES = (\{.*?\});/)[1]);

// The files hold every text, and nothing of them is left in the shared script
const rows = (l) => new Map(read(`tools/i18n/${l}.tsv`).split('\n').filter((r) => r && r[0] !== '#').map((r) => r.split('\t'))), en = rows('en'), un = (x) => x.replace(/\\(.)/g, (m, c) => ({ t: '\t', n: '\n', '\\': '\\' }[c] || m));
const same = new Set([...en.values()].map(un)), words = {}; vm.runInNewContext(L.map((l) => read(`lang/${l}.js`)).join('\n'), { window: words });
for (const l of L) {
  const T = rows(l), W = words.SK_I18N[l]; ok(`${l}: as many texts as in English`, Object.keys(W).length === en.size);
  for (const k of en.keys()) { n++; if (W[k] === undefined || W[k] !== un(T.get(k) || '')) { bad++; console.log(`FAIL ${l}: ${k} ${en.get(k)}`); } }
  const long = Object.values(W).filter((x) => x.length > 60).slice(0, 400); for (const x of long) if (!same.has(x)) ok(`${l}: not in app.js: ${x}`, !app.includes(x));
}
// Each page names its own file, before the page's script, and no other
for (const l of ['en', ...L]) {
  const h = read(l === 'en' ? 'index.html' : l + '/index.html'), found = [...h.matchAll(/<script src="([^"]*lang\/[^"]+)"/g)].map((m) => m[1]);
  ok(`${l}: loads only its own language`, l === 'en' ? !found.length : found.length === 1 && found[0] === '../' + FILES[l] && h.indexOf(found[0]) < h.indexOf('app.js?v='));
}

// The page itself, on a small stand-in for the browser
const logic = page.match(/<script[^>]*data-dc-script[^>]*>([\s\S]*?)<\/script>/)[1];
function open(lang, search = '', got = []) {
  const stub = new Proxy(function () {}, { get: (t, k) => (k === Symbol.toPrimitive ? () => '' : stub), apply: () => stub, construct: () => stub }), asked = [], kept = [], url = [];
  const doc = { createElement: (x) => (x === 'script' ? { remove() {} } : stub), head: { appendChild: (s) => asked.push(s) }, documentElement: {}, title: '', querySelector: () => null, querySelectorAll: () => [], getElementById: () => null, addEventListener() {} };
  const later = [], c = { document: doc, history: { replaceState: (a, b, u) => url.push(u) }, console, localStorage: { getItem: () => null, setItem() {} }, location: { hash: '', search, pathname: '/' }, URLSearchParams,
    navigator: { language: 'en', serviceWorker: { ready: Promise.resolve({ active: { postMessage: (m) => kept.push(m.keep) } }) } }, addEventListener() {}, setTimeout: (f, ms) => { if (!ms) later.push(f); }, clearTimeout() {}, requestAnimationFrame() {},
    DCLogic: class { setState(x) { Object.assign(this.state, typeof x === 'function' ? x(this.state) : x); } } };
  c.window = c; c.SK_LANG = lang; c.SK_BASE = '/'; vm.createContext(c); for (const l of got) vm.runInContext(read(`lang/${l}.js`), c);
  vm.runInContext(logic + '\n;globalThis.K = { t, Component, wantLang, hasLang, getLang };', c);
  const me = new c.K.Component({}); later.splice(0).forEach((f) => { try { f(); } catch (e) { if (!/undefined|null/.test(e.message)) throw e; } });
  const arrive = async (s, l) => { vm.runInContext(read(`lang/${l}.js`), c); s.onload(); await tick(); }, fail = async (s) => { s.onerror(); await tick(); };
  return { c, me, K: c.K, asked, kept, url, doc, arrive, fail };
}
const LEARN = { en: 'How it works', nl: words.SK_I18N.nl, de: words.SK_I18N.de };
const shown = (P, l) => P.me.state.lang === l && P.doc.documentElement.lang === l && (l === 'en') === (P.K.t('How it works') === LEARN.en);
{ const P = open('en'); await tick(); ok('English asks for nothing', !P.asked.length && !P.kept.length && shown(P, 'en')); }
{ const P = open('de', '', ['de']); await tick(); ok('German page starts in German, without asking again', !P.asked.length && shown(P, 'de')); ok('and is kept', P.kept.includes(FILES.de)); }
{ const P = open('en', '?lang=nl'); ok('a link with ?lang asks for it', P.K.wantLang() === 'nl' && P.asked.length === 1 && P.asked[0].src === '/' + FILES.nl); await P.arrive(P.asked[0], 'nl'); ok('and gets it', shown(P, 'nl')); }
{ const P = open('en'); P.me.setLang('tr');
  ok('nothing changes while waiting', shown(P, 'en') && P.me.state.langWait === 'tr' && !P.url.length); P.me.setLang('tr'); ok('asked once', P.asked.length === 1);
  await P.arrive(P.asked[0], 'tr'); ok('then Turkish, with its address', shown(P, 'tr') && P.url.at(-1) === '/tr/' && !P.me.state.langWait);
  P.me.setLang('en'); ok('back at once', shown(P, 'en')); P.me.setLang('tr'); ok('and again without a download', shown(P, 'tr') && P.asked.length === 1); }
{ const P = open('en'); P.me.setLang('de'); await P.fail(P.asked[0]); ok('failure: page stays, and says so', shown(P, 'en') && P.me.state.langBad && !P.me.state.langWait);
  P.me.setLang('de'); ok('message gone on the next try', !P.me.state.langBad && P.asked.length === 2); await P.arrive(P.asked[1], 'de'); ok('second try works', shown(P, 'de')); }
{ const P = open('en'); P.me.setLang('de'); P.me.setLang('nl'); const [a, b] = P.asked; await P.arrive(b, 'nl'); await P.arrive(a, 'de'); ok('the last choice wins', shown(P, 'nl')); }
{ const P = open('en'); P.me.setLang('de'); P.me.setLang('en'); await P.fail(P.asked[0]); ok('no message about a language given up', shown(P, 'en') && !P.me.state.langBad); }

// The service worker
const sw = read('sw.js'), VER = 'sk-' + sw.match(/VERSION = '(\w+)'/)[1];
async function worker(old = {}, down = []) {
  const store = new Map(Object.entries(old).map(([k, v]) => [k, new Set(v.map((x) => 'https://x/' + x))])), on = {}, abs = (u) => new URL(typeof u === 'string' ? u : u.url, 'https://x/').href;
  const wrap = (k) => ({ add: async (u) => { if (down.some((d) => abs(u).includes(d))) throw new Error('down'); store.get(k).add(abs(u)); }, addAll: async (us) => us.forEach((u) => store.get(k).add(abs(u))), match: async (u) => store.get(k).has(abs(u)), keys: async () => [...store.get(k)].map((url) => ({ url })), put: async () => {} });
  const c = { URL, console, setTimeout, location: { origin: 'https://x' }, caches: { open: async (k) => { if (!store.has(k)) store.set(k, new Set()); return wrap(k); }, keys: async () => [...store.keys()], delete: async (k) => store.delete(k) } };
  c.self = { addEventListener: (k, f) => { on[k] = f; }, skipWaiting: async () => {}, clients: { claim: async () => {} }, registration: { scope: 'https://x/' } };
  vm.runInNewContext(sw, c); const fire = async (k, e = {}) => { let p; on[k]({ ...e, waitUntil: (x) => { p = x; } }); await p; };
  return { store, fire, has: (l) => [...store.get(VER)].includes('https://x/' + FILES[l]) };
}
{ const W = await worker(); await W.fire('install'); ok('first visit keeps no language by itself', !L.some(W.has) && [...W.store.get(VER)].some((u) => u.includes('app.js')));
  await W.fire('message', { data: { keep: FILES.de } }); ok('the language read is kept, the others are not', W.has('de') && !W.has('tr') && !W.has('nl'));
  const size = W.store.get(VER).size; await W.fire('message', { data: { keep: 'https://other/file.js' } }); await W.fire('message', { data: null }); ok('nothing else can be added', W.store.get(VER).size === size); }
{ const W = await worker({ 'sk-old': ['app.js?v=1', 'lang/nl.js?v=1'], other: ['lang/tr.js'] }); await W.fire('install'); await W.fire('activate'); ok('a new version takes the language over', W.has('nl') && !W.has('tr') && !W.store.has('sk-old') && W.store.has('other')); }
{ const W = await worker({ 'sk-old': ['lang/nl.js?v=1'] }, ['lang/']); let e = null; await W.fire('install').catch((x) => { e = x; }); ok('a missing language does not stop the update', !e && !W.has('nl')); }
console.log(`${n} checks, ${bad} failed`); process.exit(bad ? 1 : 0);
