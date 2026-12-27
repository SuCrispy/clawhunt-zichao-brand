/* 字潮 ZICHAO 2027 · 品牌规范参考实现脚本
 * 数据来源：input/content.json（经 tools/sync_content.py 生成 src/content.js）。
 * 零依赖、无外部请求；从 file:// 直接打开即可。
 */
(function () {
  'use strict';

  var C = window.ZICHAO_CONTENT;
  if (!C) {
    console.error('ZICHAO_CONTENT is missing; run reference/tools/sync_content.py first.');
    return;
  }

  var PAL = {};
  C.palette.forEach(function (p) { PAL[p.id] = p; });
  var BOARD_PX_PER_MM = 1240 / 210; // board px at A4 width

  function $(sel, root) { return (root || document).querySelector(sel); }
  function $$(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }
  function esc(value) {
    return String(value).replace(/[&<>"']/g, function (ch) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch];
    });
  }
  function getPath(obj, path) {
    return String(path).split('.').reduce(function (acc, key) {
      if (acc === undefined || acc === null) return undefined;
      return /^\d+$/.test(key) ? acc[Number(key)] : acc[key];
    }, obj);
  }
  function inkFor(p) {
    return (p.id === 'paper' || p.id === 'amber') ? 'ink' : 'paper';
  }
  function pad2(n) { return String(n).padStart(2, '0'); }

  /* ---------- theme tokens from content.json ---------- */
  function applyTokens() {
    ['paper', 'ink', 'red', 'green', 'amber'].forEach(function (id) {
      if (PAL[id]) document.documentElement.style.setProperty('--' + id, PAL[id].hex);
    });
  }

  function applyBindings() {
    $$('[data-bind]').forEach(function (el) {
      var value = getPath(C, el.dataset.bind);
      if (typeof value === 'string' || typeof value === 'number') el.textContent = String(value);
    });
  }

  /* ---------- 01 cover ---------- */
  function buildCoverColors() {
    var wrap = $('#coverColors');
    if (!wrap) return;
    wrap.innerHTML = '';
    C.palette.forEach(function (p) {
      var li = document.createElement('li');
      li.className = 'seg-' + p.id;
      li.dataset.color = p.id;
      li.textContent = p.en.toUpperCase();
      li.setAttribute('aria-label', p.zh + ' ' + p.hex);
      wrap.appendChild(li);
    });
  }

  function buildCoverPillars() {
    var wrap = $('#coverPillars');
    if (!wrap) return;
    wrap.innerHTML = C.brand.pillars.map(function (p, i) {
      return '<article class="cover-pillar">' +
        '<div class="pillar-top"><span class="pillar-idx">' + pad2(i + 1) + '</span>' +
        '<span class="pillar-zh">' + esc(p.zh) + '</span>' +
        '<span class="pillar-en" lang="en">' + esc(p.en) + '</span></div>' +
        '<p class="pillar-note">' + esc(p.note) + '</p>' +
        '</article>';
    }).join('');
  }

  /* ---------- 02 logo system ---------- */
  function buildLogoVariants() {
    var wrap = $('#logoVariants');
    if (!wrap) return;
    wrap.innerHTML = C.logo.variants.map(function (v) {
      var bg = PAL[v.bg], zi = PAL[v.zi], chao = PAL[v.chao];
      return '<article class="variant-card" data-variant="' + esc(v.id) + '" data-bg="' + esc(v.bg) + '"' +
        ' style="--bg:' + esc(bg.hex) + ';--zi:' + esc(zi.hex) + ';--chao:' + esc(chao.hex) + '">' +
        '<div class="variant-top"><span class="variant-en">' + esc(v.en) + '</span><span class="variant-note">' + esc(v.note) + '</span></div>' +
        '<div class="variant-logo" aria-hidden="true"><span class="v-zi">字</span><span class="v-chao">潮</span></div>' +
        '<p class="variant-name">' + esc(v.label) + '</p>' +
        '</article>';
    }).join('');
  }

  function buildMinSizes() {
    var wrap = $('#minSizes');
    if (!wrap) return;
    wrap.innerHTML = C.logo.minSize.map(function (m) {
      var widthPx = m.widthPx ? m.widthPx : m.widthMm * BOARD_PX_PER_MM;
      var isMark = /mark/.test(m.id);
      var fontSize = isMark ? widthPx : widthPx / 2;
      var mark = isMark
        ? '<span class="mp-zi">字</span>'
        : '<span class="mp-zi">字</span><span class="mp-chao">潮</span>';
      return '<div class="min-item" data-min-size="' + esc(m.id) + '" data-value="' + esc(m.value) + '">' +
        '<div class="min-preview" style="font-size:' + fontSize.toFixed(2) + 'px" aria-hidden="true">' + mark + '</div>' +
        '<span class="min-label">' + esc(m.label) + '</span>' +
        '<span class="min-value">' + esc(m.value) + '</span>' +
        '</div>';
    }).join('');
  }

  function buildMisuse() {
    var wrap = $('#misuseGrid');
    if (!wrap) return;
    var lines = [
      '2027.03.12—03.21 上海·西岸艺术中心',
      '字潮 ZICHAO 2027 城市字体艺术周',
      '字体即城市 · 笔画即街道',
      '主视觉 / 夜场 / 工作坊 / 论坛',
      '七天 · 四张海报 · 一座城市的字形现场',
      '2027.03.12—03.21 上海·西岸艺术中心'
    ];
    wrap.innerHTML = C.logo.misuse.map(function (m) {
      var extra = m.css === 'crowd'
        ? '<div class="fake-lines" aria-hidden="true">' + lines.map(function (line) { return '<span>' + esc(line) + '</span>'; }).join('') + '</div>'
        : '';
      return '<article class="misuse-item is-' + esc(m.css) + '" data-misuse="' + esc(m.id) + '">' +
        '<div class="misuse-preview" aria-hidden="true">' + extra +
          '<div class="misuse-mark"><span class="m-zi">字</span><span class="m-chao">潮</span></div>' +
        '</div>' +
        '<div class="misuse-caption"><h4>' + esc(m.title) + '</h4><p>' + esc(m.note) + '</p></div>' +
        '</article>';
    }).join('');
  }

  /* ---------- 03 color & typography ---------- */
  function buildPalette() {
    var wrap = $('#paletteGrid');
    if (!wrap) return;
    wrap.innerHTML = C.palette.map(function (p, i) {
      return '<article class="swatch-card" data-color="' + esc(p.id) + '">' +
        '<div class="swatch-chip" style="background:' + esc(p.hex) + '">' +
          '<span class="swatch-index">' + pad2(i + 1) + '</span>' +
          '<span class="swatch-ratio">' + p.ratio + '%</span>' +
        '</div>' +
        '<div class="swatch-info">' +
          '<div class="swatch-title"><h3>' + esc(p.zh) + ' <small>' + esc(p.en) + '</small></h3></div>' +
          '<dl class="swatch-dl">' +
            '<div><dt>HEX</dt><dd>' + esc(p.hex) + '</dd></div>' +
            '<div><dt>RGB</dt><dd>' + esc(p.rgb) + '</dd></div>' +
            '<div><dt>CMYK</dt><dd>' + esc(p.cmyk) + '</dd></div>' +
          '</dl>' +
          '<p class="swatch-usage">' + esc(p.usage) + '</p>' +
        '</div>' +
        '</article>';
    }).join('');
  }

  function buildUsage() {
    var bar = $('#usageBar');
    var legend = $('#usageLegend');
    if (!bar || !legend) return;
    bar.innerHTML = C.palette.map(function (p) {
      return '<span class="usage-seg" data-ratio="' + p.ratio + '" style="flex:' + p.ratio + ' 1 0;background:' + esc(p.hex) + ';color:var(--' + inkFor(p) + ')">' +
        '<span>' + p.ratio + '%</span></span>';
    }).join('');
    var total = C.palette.reduce(function (sum, p) { return sum + p.ratio; }, 0);
    legend.textContent = C.palette.map(function (p) { return p.zh + ' ' + p.ratio + '%'; }).join(' · ') + ' · 合计 ' + total + '%';
    bar.setAttribute('aria-label', '品牌五色建议用量：' + C.palette.map(function (p) { return p.zh + ' ' + p.ratio + '%'; }).join('、'));
  }

  function luminance(hex) {
    var rgb = [1, 3, 5].map(function (i) {
      var v = parseInt(hex.slice(i, i + 2), 16) / 255;
      return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
    });
    return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2];
  }

  function contrastRatio(hexA, hexB) {
    var a = luminance(hexA), b = luminance(hexB);
    var hi = Math.max(a, b), lo = Math.min(a, b);
    return (hi + 0.05) / (lo + 0.05);
  }

  function buildPairings() {
    var wrap = $('#pairingGrid');
    if (!wrap) return;
    wrap.innerHTML = C.pairings.map(function (p) {
      var bg = PAL[p.bg], fg = PAL[p.fg];
      var ratio = contrastRatio(bg.hex, fg.hex);
      return '<article class="pairing" data-pairing="' + esc(p.id) + '" data-contrast="' + ratio.toFixed(2) + '"' +
        ' style="--bg:' + esc(bg.hex) + ';--fg:' + esc(fg.hex) + '">' +
        '<div class="pairing-sample" aria-hidden="true">字潮<span>Aa</span></div>' +
        '<div class="pairing-title"><strong>' + esc(p.label) + '</strong><span class="pairing-ratio">' + ratio.toFixed(1) + ':1</span></div>' +
        '<p>' + esc(p.note) + '</p>' +
        '</article>';
    }).join('');
  }

  function buildTypeScale() {
    var wrap = $('#typeScale');
    if (!wrap) return;
    wrap.innerHTML = C.type.scale.map(function (s) {
      return '<div class="scale-row" data-token="' + esc(s.id) + '">' +
        '<span class="s-token">' + esc(s.token) + '</span>' +
        '<span class="s-spec">' + s.size + ' px / ' + s.line + ' / ' + esc(s.tracking) + '</span>' +
        '<span class="s-family">' + esc(s.family) + '</span>' +
        '<span class="s-usage">' + esc(s.usage) + '</span>' +
        '</div>';
    }).join('');
  }

  function buildTypeRules() {
    var wrap = $('#typeRules');
    if (!wrap) return;
    wrap.innerHTML = C.type.rules.map(function (r) {
      return '<article class="rule" data-rule="' + esc(r.no) + '">' +
        '<span class="rule-no">' + esc(r.no) + '</span>' +
        '<h4>' + esc(r.title) + '</h4>' +
        '<p>' + esc(r.note) + '</p>' +
        '</article>';
    }).join('');
  }

  /* ---------- 04 applications & voice ---------- */
  function buildPosters() {
    var wrap = $('#posterGrid');
    if (!wrap) return;
    wrap.innerHTML = C.posters.map(function (p) {
      return '<figure class="poster-item" data-poster="' + esc(p.id) + '" data-date="' + esc(p.date) + '" data-venue="' + esc(p.venue) + '">' +
        '<img src="../input/assets/posters/' + esc(p.file) + '" alt="字潮 2027 ' + esc(p.label) + '海报" width="1024" height="1280" loading="eager">' +
        '<figcaption>' +
          '<div class="poster-meta"><span class="poster-title">' + esc(p.label) + '</span><span class="poster-en" lang="en">' + esc(p.en) + '</span></div>' +
          '<p class="poster-date">' + esc(p.caption) + '</p>' +
        '</figcaption>' +
        '</figure>';
    }).join('');
  }

  function touchMarkup(id) {
    var tagline = esc(C.brand.tagline);
    if (id === 'tote') {
      return '<div class="tote" aria-hidden="true">' +
        '<span class="tote-handle"></span>' +
        '<div class="tote-body">' +
          '<div class="tote-logo"><span class="t-zi">字</span><span class="t-chao">潮</span></div>' +
          '<span class="tote-latin">ZICHAO 2027</span>' +
          '<span class="tote-tag">' + tagline + '</span>' +
        '</div></div>';
    }
    if (id === 'ticket') {
      var pass = C.tickets.items[0];
      return '<div class="ticket" aria-hidden="true">' +
        '<span class="ticket-hole l"></span><span class="ticket-hole"></span>' +
        '<div class="ticket-stub"><strong>字潮</strong><small>ADMIT</small></div>' +
        '<div class="ticket-main">' +
          '<strong>' + esc(C.event.dates) + '</strong>' +
          '<span class="ticket-venue">' + esc(C.event.venue) + '</span>' +
          '<span class="ticket-price">' + esc(pass.name) + ' ' + esc(pass.price) + '</span>' +
        '</div></div>';
    }
    if (id === 'badge') {
      return '<div class="badge" aria-hidden="true">' +
        '<span class="badge-strap"></span>' +
        '<div class="badge-card">' +
          '<div class="badge-logo"><span class="b-zi">字</span><span class="b-chao">潮</span></div>' +
          '<span class="badge-role">STAFF / 工作人员</span>' +
          '<span class="badge-rule"></span>' +
          '<span class="badge-dates">2027.03.12—03.21</span>' +
          '<span class="badge-code"></span>' +
        '</div></div>';
    }
    return '<div class="social-tile" aria-hidden="true">' +
      '<div class="social-top"><span>ZICHAO 2027</span><span>07 / 2027</span></div>' +
      '<div class="social-logo"><span class="so-zi">字</span><span class="so-chao">潮</span></div>' +
      '<p class="social-tag">字体即城市<br>笔画即街道</p>' +
      '<p class="social-dates">2027.03.12—03.21 · 上海·西岸艺术中心</p>' +
      '</div>';
  }

  function buildTouchpoints() {
    var wrap = $('#touchpoints');
    if (!wrap) return;
    wrap.innerHTML = C.applications.map(function (a) {
      return '<article class="touch-card" data-touchpoint="' + esc(a.id) + '" data-touch-bg="' + esc(a.bg) + '">' +
        '<div class="touch-preview">' + touchMarkup(a.id) + '</div>' +
        '<div class="touch-caption"><h4>' + esc(a.label) + '</h4><span class="touch-en" lang="en">' + esc(a.en) + '</span></div>' +
        '<p class="touch-note">' + esc(a.note) + '</p>' +
        '</article>';
    }).join('');
  }

  function buildVoice() {
    var principles = $('#voicePrinciples');
    var dos = $('#voiceDos');
    var donts = $('#voiceDonts');
    if (principles) {
      principles.innerHTML = C.voice.principles.map(function (v) {
        return '<article class="principle" data-voice="' + esc(v.id) + '">' +
          '<div class="principle-top"><span class="principle-title">' + esc(v.title) + '</span><span class="principle-en" lang="en">' + esc(v.en) + '</span></div>' +
          '<p>' + esc(v.note) + '</p>' +
          '</article>';
      }).join('');
    }
    if (dos) dos.innerHTML = C.voice.dos.map(function (x) { return '<li>' + esc(x) + '</li>'; }).join('');
    if (donts) donts.innerHTML = C.voice.donts.map(function (x) { return '<li>' + esc(x) + '</li>'; }).join('');
  }

  function buildColophon() {
    var lines = $('#colophonLines');
    if (lines) lines.innerHTML = C.colophon.lines.map(function (x) { return '<li>' + esc(x) + '</li>'; }).join('');
  }

  /* ---------- print DOM ---------- */
  function buildPrintRoot() {
    var root = $('#printRoot');
    if (!root) return;
    root.innerHTML = '';
    $$('.board').forEach(function (board) {
      var page = document.createElement('div');
      page.className = 'print-page';
      page.dataset.board = board.dataset.board || '';
      var clone = board.cloneNode(true);
      clone.removeAttribute('id');
      clone.removeAttribute('aria-labelledby');
      $$('[id]', clone).forEach(function (el) { el.removeAttribute('id'); });
      $$('[aria-labelledby]', clone).forEach(function (el) { el.removeAttribute('aria-labelledby'); });
      clone.classList.add('print-board');
      page.appendChild(clone);
      root.appendChild(page);
    });
  }

  /* ---------- modes ---------- */
  var BOARD_ALIASES = {
    '1': 'cover', '01': 'cover', cover: 'cover',
    '2': 'logo', '02': 'logo', logo: 'logo',
    '3': 'color-type', '03': 'color-type', 'color-type': 'color-type',
    '4': 'application', '04': 'application', application: 'application'
  };

  function applyModes() {
    var params = new URLSearchParams(location.search);
    if (params.get('export') === '1') {
      document.body.classList.add('export');
      var wanted = BOARD_ALIASES[params.get('board') || '1'] || 'cover';
      var board = $$('.board').filter(function (b) { return b.dataset.board === wanted; })[0];
      if (board) board.classList.add('is-export');
    }
    if (params.get('print') === '1') document.body.classList.add('print-mode');
  }

  function waitForAssets() {
    var images = $$('img').map(function (img) {
      if (img.complete) return Promise.resolve();
      return new Promise(function (resolve) {
        img.addEventListener('load', resolve, { once: true });
        img.addEventListener('error', resolve, { once: true });
      });
    });
    var fonts = document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve();
    return Promise.all([fonts].concat(images));
  }

  /* ---------- init ---------- */
  applyTokens();
  applyBindings();
  buildCoverColors();
  buildCoverPillars();
  buildLogoVariants();
  buildMinSizes();
  buildMisuse();
  buildPalette();
  buildUsage();
  buildPairings();
  buildTypeScale();
  buildTypeRules();
  buildPosters();
  buildTouchpoints();
  buildVoice();
  buildColophon();
  applyModes();
  if (new URLSearchParams(location.search).get('print') === '1') buildPrintRoot();

  waitForAssets().then(function () {
    window.__brandReady = true;
    window.__printReady = true;
    document.documentElement.dataset.ready = 'true';
  });
})();
