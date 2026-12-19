(() => {
  /* ─── Loading bar ─────────────────────────────────────────────────── */
  const bar = document.createElement('div');
  bar.id = 'nav-bar';
  bar.style.cssText = [
    'position:fixed', 'z-index:9999', 'top:0', 'left:0',
    'height:2px', 'width:0', 'background:#1877f2',
    'transition:width .25s ease,opacity .3s ease', 'pointer-events:none'
  ].join(';');
  document.documentElement.appendChild(bar);

  const loadedExternalScripts = new Set(
    [...document.querySelectorAll('script[src]')].map(s => new URL(s.src, location.href).href)
  );

  let barTimer;
  function barStart() {
    clearTimeout(barTimer);
    bar.style.opacity = '1';
    bar.style.width = '0';
    requestAnimationFrame(() => {
      bar.style.transition = 'width 8s cubic-bezier(.1,1,.1,1),opacity .3s ease';
      bar.style.width = '80%';
    });
  }
  function barDone() {
    bar.style.transition = 'width .15s ease,opacity .4s ease .15s';
    bar.style.width = '100%';
    barTimer = setTimeout(() => { bar.style.opacity = '0'; bar.style.width = '0'; }, 600);
  }

  function isExecutableScript(el) {
    const t = (el.getAttribute('type') || '').trim().toLowerCase();
    return !t || t === 'text/javascript' || t === 'application/javascript' || t === 'module';
  }

  function loadExternalScript(src) {
    const abs = new URL(src, location.href).href;
    if (loadedExternalScripts.has(abs)) return Promise.resolve();
    loadedExternalScripts.add(abs);
    return new Promise(resolve => {
      const s = document.createElement('script');
      s.src = abs;
      s.addEventListener('load', resolve, { once: true });
      s.addEventListener('error', resolve, { once: true });
      document.head.appendChild(s);
    });
  }

  /* ─── Core navigate ───────────────────────────────────────────────── */
  async function navigate(url, push = true) {
    barStart();
    try {
      const res = await fetch(url, {
        cache: 'no-store',
        headers: { 'X-Requested-With': 'XMLHttpRequest' }
      });
      if (!res.ok) throw new Error(res.status);

      const html = await res.text();
      const parser = new DOMParser();
      const next = parser.parseFromString(html, 'text/html');

      if (document.body.className !== next.body.className) {
        window.location.assign(url);
        return;
      }

      document.title = next.title;

      /* ── Inject any new stylesheets from the incoming <head> ── */
      const existingHrefs = new Set(
        [...document.head.querySelectorAll('link[rel="stylesheet"]')].map(l => l.href)
      );
      const pageStyles = [...next.head.querySelectorAll('[data-ajax-page-style]')];
      const pageStyleKey = el => el.matches('link[rel="stylesheet"]')
        ? `link:${el.href}`
        : `style:${el.textContent}`;
      const existingPageStyleKeys = new Set(
        [...document.head.querySelectorAll('[data-ajax-page-style]')].map(pageStyleKey)
      );
      const freshPageStyles = pageStyles.filter(el => !existingPageStyleKeys.has(pageStyleKey(el)));
      const freshSheets = freshPageStyles
        .filter(el => el.matches('link[rel="stylesheet"]') && !existingHrefs.has(el.href))
        .map(el => el.cloneNode(true));
      const sheetsLoaded = freshSheets.map(link => new Promise(resolve => {
        link.addEventListener('load', resolve, { once: true });
        link.addEventListener('error', () => {
          console.error(`Failed to load page stylesheet: ${link.href}`);
          resolve();
        }, { once: true });
      }));

      freshPageStyles
        .filter(el => !el.matches('link[rel="stylesheet"]'))
        .forEach(el => document.head.appendChild(el.cloneNode(true)));
      freshSheets.forEach(link => document.head.appendChild(link));
      await Promise.all(sheetsLoaded);

      const nextPageStyleKeys = new Set(pageStyles.map(pageStyleKey));
      document.head.querySelectorAll('[data-ajax-page-style]').forEach(el => {
        if (!nextPageStyleKeys.has(pageStyleKey(el))) el.remove();
      });

      /* ── Swap body once page styles are ready ── */
      const incoming = document.adoptNode(next.body);
      document.body.replaceWith(incoming);

      /* Load any missing external scripts (e.g. script.js when navigating to Home)
         and re-execute executable inline scripts while preserving application/json data blocks. */
      const externalPromises = [];
      const inlineScripts = [];
      document.body.querySelectorAll('script').forEach(old => {
        if (!isExecutableScript(old)) return; // keep <script type="application/json"> intact!
        if (old.src) {
          externalPromises.push(loadExternalScript(old.src));
          return;
        }
        inlineScripts.push(old);
      });

      await Promise.all(externalPromises);

      inlineScripts.forEach(old => {
        const s = document.createElement('script');
        if (old.type) s.type = old.type;
        s.textContent = old.textContent;
        old.replaceWith(s);
      });

      if (push) history.pushState({}, '', url);
      window.scrollTo(0, 0);

      /* Re-init Lucide — omit width/height so CSS always controls icon size */
      if (window.lucide) lucide.createIcons({ attrs: { 'stroke-width': 2.5, width: null, height: null } });

      /* Re-apply saved theme so dark mode survives navigation */
      try {
        const saved = localStorage.getItem('nacos-theme');
        if (saved) document.documentElement.dataset.theme = saved;
      } catch (_) {}

      /* If this is the home page, run its full init (posts, carousel, search etc.) */
      if (typeof window._initializePage === 'function' && document.querySelector('.hero')) {
        window._initializePage();
      }

      /* Refresh unread notification badge */
      window.NacosPosts?.syncUnreadBadge?.();

      /* Reveal page */
      document.documentElement.classList.add('ready');

      bindLinks();
      bindHeaderSearch();
      barDone();

    } catch (_) {
      barDone();
      window.location.assign(url);
    }
  }

  /* ─── Link binding ────────────────────────────────────────────────── */
  function bindLinks() {
    document.querySelectorAll('a[href]').forEach(link => {
      if (link.dataset.ajaxBound) return;
      link.dataset.ajaxBound = '1';

      link.addEventListener('click', e => {
        let url;
        try { url = new URL(link.href, location.href); } catch (_) { return; }

        if (
          e.defaultPrevented ||
          e.metaKey || e.ctrlKey || e.shiftKey || e.altKey ||
          link.target ||
          url.origin !== location.origin ||
          url.pathname.startsWith('/auth/')
        ) return;

        e.preventDefault();
        if (url.href === location.href) return;
        navigate(url.href);
      });
    });
  }

  function bindHeaderSearch() {
    const input = document.querySelector('header .search input');
    if (!input) return;
    const submitSearch = () => {
      const query = input.value.trim();
      if (query) window.location.assign(`/explore/?q=${encodeURIComponent(query)}`);
    };
    if (!input.dataset.searchBound) {
      input.dataset.searchBound = '1';
      input.addEventListener('keydown', event => {
        if (event.key !== 'Enter') return;
        event.preventDefault();
        submitSearch();
      });
    }
    const icon = input.closest('.search')?.querySelector('[data-header-search], .header-search-icon');
    if (icon && !icon.dataset.searchBound) {
      icon.dataset.searchBound = '1';
      icon.addEventListener('click', () => {
        const compact = window.matchMedia('(max-width: 760px)').matches;
        const search = input.closest('.search');
        if (compact) {
          search?.classList.toggle('search-expanded');
          if (search?.classList.contains('search-expanded')) {
            input.style.display = 'block';
            requestAnimationFrame(() => input.focus());
          } else {
            input.style.display = '';
          }
          return;
        }
        submitSearch();
      });
    }
  }

  window.addEventListener('popstate', () => {
    document.documentElement.classList.remove('ready');
    navigate(location.href, false);
  });

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => { bindLinks(); bindHeaderSearch(); });
  } else {
    bindLinks();
    bindHeaderSearch();
  }
})();
