(() => {
  const STORAGE_KEY = 'lpp-translated-v1';
  const THEME_KEY = 'lpp-theme';

  // ---------- Theme (light / dark) ----------
  const root = document.documentElement;
  const themeBtn = document.getElementById('theme-btn');
  const prefersDark = window.matchMedia('(prefers-color-scheme: dark)');

  function effectiveTheme() {
    return root.dataset.theme || (prefersDark.matches ? 'dark' : 'light');
  }

  function refreshThemeBtn() {
    if (themeBtn) {
      themeBtn.textContent = effectiveTheme() === 'dark' ? 'Light mode' : 'Dark mode';
    }
  }

  const storedTheme = localStorage.getItem(THEME_KEY);
  if (storedTheme === 'light' || storedTheme === 'dark') {
    root.dataset.theme = storedTheme;
  }
  refreshThemeBtn();

  if (themeBtn) {
    themeBtn.addEventListener('click', () => {
      const next = effectiveTheme() === 'dark' ? 'light' : 'dark';
      root.dataset.theme = next;
      localStorage.setItem(THEME_KEY, next);
      refreshThemeBtn();
    });
  }

  prefersDark.addEventListener('change', () => {
    if (!root.dataset.theme) refreshThemeBtn();
  });

  // ---------- Translation reveal state ----------
  function loadState() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      return new Set(raw ? JSON.parse(raw) : []);
    } catch {
      return new Set();
    }
  }

  function saveState(set) {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify([...set]));
    } catch {}
  }

  const state = loadState();
  const words = document.querySelectorAll('ruby.word');

  words.forEach(r => {
    if (state.has(r.dataset.id)) r.classList.add('translated');
  });

  words.forEach(r => {
    r.addEventListener('click', () => {
      const id = r.dataset.id;
      if (state.has(id)) {
        state.delete(id);
        r.classList.remove('translated');
      } else {
        state.add(id);
        r.classList.add('translated');
      }
      saveState(state);
    });
  });

  const resetBtn = document.getElementById('reset-btn');
  if (resetBtn) {
    resetBtn.addEventListener('click', () => {
      if (state.size === 0) return;
      if (!confirm(`Hide all ${state.size} revealed translations?`)) return;
      state.clear();
      saveState(state);
      document.querySelectorAll('ruby.word.translated')
        .forEach(r => r.classList.remove('translated'));
    });
  }
})();
