// The words and buttons of the page around the game. The canvas belongs to SAIL; these only call it.
function sailBlock(comp) {
  const now = SAIL.seaNow(), focus = (fn) => () => { fn(); SAIL.focus(); };
  const style = (on) => 'min-height:44px;padding:0 14px;border-radius:999px;border:1px solid #0B2233;font:inherit;font-size:14px;font-weight:600;' + (on ? 'background:#0B2233;color:#F3F0E8' : 'background:#FFFDF8;color:#0B2233');
  return {
    camera: focus(() => SAIL.camera()), cameraLabel: t('Change the view'),
    pause: focus(() => SAIL.pause()), pauseLabel: SAIL.isPaused() ? t('Go on') : t('Pause'),
    seaH: t('Sea'), seas: [['calm', t('Calm')], ['moderate', t('Moderate')], ['fresh', t('Rough')]].map(([id, label]) => ({ label, on: now === id ? 'true' : 'false', style: style(now === id), pick: focus(() => { SAIL.sea(id); comp.setState({ sailSea: id }); }) })),
    tip: TOUCH ? t('Drag sideways on the picture to steer.') : t('Click the picture, then steer with ← and → and set the speed with ↑ and ↓. C changes the view, P pauses. You can also drag sideways on the picture to steer.'),
    note: t('This is the first trial of the sea and the hull. The sails, the harbour and the exercises are still to come.'),
  };
}
