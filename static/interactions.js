(() => {
  const pinnedKey = 'aeroops-pinned-flights';
  const readPinned = () => {
    try { return new Set(JSON.parse(localStorage.getItem(pinnedKey) || '[]').map(String)); }
    catch { return new Set(); }
  };
  const savePinned = (items) => {
    try { localStorage.setItem(pinnedKey, JSON.stringify([...items])); } catch { /* local storage can be unavailable */ }
  };

  document.querySelectorAll('[data-flight-board]').forEach((board) => {
    const rows = [...board.querySelectorAll('[data-flight-row]')];
    const search = board.querySelector('[data-flight-search]');
    const status = board.querySelector('[data-status-filter]');
    const pinnedToggle = board.querySelector('[data-pinned-only]');
    const count = board.querySelector('[data-flight-count]');
    const empty = board.querySelector('[data-filter-empty]');
    const directionButtons = [...board.querySelectorAll('[data-direction-filter]')];
    let direction = 'all';
    let pinned = readPinned();

    const syncPins = () => {
      board.querySelectorAll('[data-pin-flight]').forEach((button) => {
        const id = button.closest('[data-flight-row]')?.dataset.flightId;
        const isPinned = id && pinned.has(String(id));
        button.textContent = isPinned ? '★' : '☆';
        button.classList.toggle('is-pinned', Boolean(isPinned));
        button.setAttribute('aria-pressed', String(Boolean(isPinned)));
        button.title = isPinned ? 'Unpin flight' : 'Pin flight';
      });
    };

    const applyFilters = () => {
      const terms = (search?.value || '').trim().toLowerCase().split(/\s+/).filter(Boolean);
      const selectedStatus = (status?.value || 'all').toLowerCase();
      const onlyPinned = Boolean(pinnedToggle?.checked);
      let shown = 0;
      rows.forEach((row) => {
        const wasHidden = row.hidden;
        const haystack = ['flight', 'route', 'airline', 'aircraft', 'gate'].map((key) => row.dataset[key] || '').join(' ');
        const matches = (direction === 'all' || row.dataset.direction === direction)
          && (selectedStatus === 'all' || row.dataset.status === selectedStatus)
          && terms.every((term) => haystack.includes(term))
          && (!onlyPinned || pinned.has(String(row.dataset.flightId)));
        row.hidden = !matches;
        if (matches && wasHidden) {
          row.classList.remove('filter-enter');
          requestAnimationFrame(() => row.classList.add('filter-enter'));
        }
        if (!matches) row.classList.remove('filter-enter');
        if (matches) shown += 1;
      });
      if (empty) empty.hidden = rows.length === 0 || shown > 0;
      if (count) count.textContent = `${shown} of ${rows.length} flights`;
    };

    search?.addEventListener('input', applyFilters);
    status?.addEventListener('change', applyFilters);
    pinnedToggle?.addEventListener('change', applyFilters);
    directionButtons.forEach((button) => button.addEventListener('click', () => {
      direction = button.dataset.directionFilter;
      directionButtons.forEach((item) => {
        const selected = item === button;
        item.classList.toggle('selected', selected);
        item.setAttribute('aria-pressed', String(selected));
      });
      applyFilters();
    }));
    board.querySelectorAll('[data-pin-flight]').forEach((button) => button.addEventListener('click', () => {
      const id = String(button.closest('[data-flight-row]').dataset.flightId);
      if (pinned.has(id)) pinned.delete(id); else pinned.add(id);
      savePinned(pinned);
      syncPins();
      applyFilters();
    }));
    board.querySelector('[data-refresh-board]')?.addEventListener('click', () => window.location.reload());
    syncPins();
    applyFilters();
  });

  const detailDialog = document.querySelector('#flight-details');
  document.querySelectorAll('[data-flight-details]').forEach((button) => button.addEventListener('click', () => {
    const row = button.closest('[data-flight-row]');
    if (!row || !detailDialog) return;
    const detail = (key) => row.dataset[key] || 'Not available';
    detailDialog.querySelector('[data-detail-flight]').textContent = detail('flightNumber');
    detailDialog.querySelector('[data-detail-origin]').textContent = detail('origin');
    detailDialog.querySelector('[data-detail-destination]').textContent = detail('destination');
    detailDialog.querySelector('[data-detail-time]').textContent = detail('scheduled');
    detailDialog.querySelector('[data-detail-airline]').textContent = detail('airlineName');
    detailDialog.querySelector('[data-detail-aircraft]').textContent = detail('aircraftName');
    detailDialog.querySelector('[data-detail-gate]').textContent = detail('gateName');
    detailDialog.querySelector('[data-detail-terminal]').textContent = detail('terminal');
    const statusBadge = detailDialog.querySelector('[data-detail-status]');
    statusBadge.className = `pill ${row.dataset.status.replaceAll(' ', '-')}`;
    detailDialog.querySelector('[data-detail-status-text]').textContent = row.dataset.status.replace(/\b\w/g, (letter) => letter.toUpperCase());
    detailDialog.showModal();
  }));
  detailDialog?.querySelector('[data-close-flight-details]')?.addEventListener('click', () => detailDialog.close());
  detailDialog?.addEventListener('click', (event) => {
    if (event.target === detailDialog) detailDialog.close();
  });

  document.addEventListener('keydown', (event) => {
    if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'k') {
      event.preventDefault();
      document.querySelector('[data-flight-search]')?.focus();
    }
    if (event.key === 'Escape') document.querySelector('dialog[open]')?.close();
  });
})();
