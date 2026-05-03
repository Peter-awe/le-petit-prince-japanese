(() => {
  const STORAGE_KEY = 'lpp-translated-v1';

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

  // Restore visible translations from previous session.
  words.forEach(r => {
    if (state.has(r.dataset.id)) r.classList.add('translated');
  });

  // Click toggles a single word; state persists across sessions.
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

  // Reset clears every translation in localStorage and the DOM.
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
