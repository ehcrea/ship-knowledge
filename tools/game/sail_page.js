// The words and buttons of the page around the game. The canvas belongs to SAIL; these only call it.
function sailBlock() {
  const on = SAIL.now(), now = SAIL.windNow(), C = SAIL.crew(), focus = (fn) => () => { fn(); SAIL.focus(); };
  const pill = (on) => 'min-height:44px;padding:0 14px;border-radius:999px;border:1px solid #0B2233;font:inherit;font-size:14px;font-weight:600;' + (on ? 'background:#0B2233;color:#F3F0E8' : 'background:#FFFDF8;color:#0B2233');
  const btn = (label, fn, off) => ({ label, pick: focus(fn), off: off ? 'true' : 'false', style: 'min-height:44px;min-width:44px;padding:0 14px;border-radius:8px;border:1px solid #0B2233;font:inherit;font-size:14px;font-weight:600;background:#FFFDF8;color:#0B2233;' + (off ? 'opacity:.45' : '') });
  const pick = (label, on, fn) => ({ label, on: on ? 'true' : 'false', style: pill(on), pick: focus(fn) });
  const eng = Math.round(C.eng * 100), power = eng ? (eng > 0 ? t('ahead {n}%') : t('astern {n}%')).replace('{n}', Math.abs(eng)) : t('off');
  return {
    groups: [
      { h: t('Wind'), picks: [['light', t('Light')], ['moderate', t('Moderate')], ['strong', t('Strong')]].map(([id, l]) => pick(l, now === id, () => SAIL.wind(id))), btns: [] },
      { h: t('Sheets'), picks: [pick(t('Sail help'), C.help, () => SAIL.help())], btns: [btn(t('Pull in'), () => SAIL.sheet(-1)), btn(t('Let out'), () => SAIL.sheet(1))] },
      { h: t('Sails'), picks: [], btns: [btn(C.sails ? t('Lower the sails') : t('Hoist the sails'), () => SAIL.sails()), btn(t('Take in a reef'), () => SAIL.reef(1), C.reef > 1), btn(t('Shake out a reef'), () => SAIL.reef(-1), C.reef < 1)] },
      { h: t('Engine') + ': ' + power, picks: [], btns: [btn(t('Astern'), () => SAIL.engine(C.eng > 0 ? 0 : C.eng - 0.5), C.eng <= -1), btn(t('Stop'), () => SAIL.engine(0), !eng), btn(t('Ahead'), () => SAIL.engine(C.eng < 0 ? 0 : C.eng + 0.5), C.eng >= 1)] },
      { h: t('Start again'), picks: [], btns: [btn(t('In the bay'), () => SAIL.start('bay')), btn(t('In the harbour'), () => SAIL.start('berth'))] },
      { h: t('Picture and sound'), picks: [pick(t('Show wind and forces'), on.aids, () => SAIL.aids()), pick(t('Sound'), on.sound, () => SAIL.sound()), pick(t('Time') + ' ×4', on.fast, () => SAIL.fast())], btns: [btn(t('Change the view'), () => SAIL.camera()), btn(SAIL.isPaused() ? t('Go on') : t('Pause'), () => SAIL.pause()), btn(t('Full screen'), () => SAIL.fullscreen(true))] },
    ],
    tip: t('Drag sideways on the picture to steer. Let go, and she keeps her course. With sail help on, the crew trims the sheets for you; pull a sheet yourself and you take over.'),
    keys: TOUCH ? '' : t('Keys: ← and → steer, ↑ and ↓ pull the sheets in and let them out, Shift and N run the engine ahead and astern, 0 stops it, H hoists or lowers the sails, R and T reef, L is sail help, C changes the view, V shows wind and forces, X speeds up the time, F is full screen, O is sound, P pauses, Backspace starts again. Click the picture first.'),
    note: t('The sailing is simplified but true to the lessons, and does not replace training. The exercises are still to come.'),
  };
}
