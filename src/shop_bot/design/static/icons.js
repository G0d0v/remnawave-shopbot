/* ShopBot motion icons: original path library, no runtime dependency. */
(function () {
  'use strict';
  const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  let paths = {};
  function configure(registry, custom = []) {
    paths = {...registry};
    custom.forEach(item => { paths[item.id] = item.path; });
  }
  function icon(name, opts = {}) {
    const size = Math.max(12, Math.min(48, Number(opts.size) || 22));
    const stroke = Math.max(1, Math.min(4, Number(opts.stroke) || 2));
    const effect = ['float','spin','pulse','draw','shake','bounce'].includes(opts.effect) ? opts.effect : 'none';
    const speed = Math.max(.4, Math.min(12, Number(opts.speed) || 2.4));
    return `<svg class="sb-icon sb-effect-${effect}" width="${size}" height="${size}" viewBox="0 0 24 24" fill="${opts.fill?'currentColor':'none'}" stroke="currentColor" stroke-width="${stroke}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="--icon-speed:${speed}s${/^#[a-f0-9]{6}$/i.test(opts.color || '') ? ';color:'+opts.color : ''}"><path pathLength="1" fill-rule="evenodd" d="${esc(paths[name] || paths.info || 'M12 4v16M4 12h16')}"></path></svg>`;
  }
  window.SBIcons = {configure, icon, esc};
}());
