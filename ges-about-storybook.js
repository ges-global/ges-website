(function () {
  'use strict';

  const book = document.getElementById('gesStorybook');
  const stage = document.getElementById('gesStorybookStage');
  if (!book || !stage) return;

  const pages = Array.from(book.querySelectorAll('.ges-storybook-page[data-page]'));
  const openButton = document.getElementById('gesStorybookOpen');
  const prevButton = document.getElementById('gesStorybookPrev');
  const nextButton = document.getElementById('gesStorybookNext');
  const closeButton = document.getElementById('gesStorybookClose');
  const indicator = document.getElementById('gesStorybookIndicator');
  const pageCount = pages.length;
  const mobileQuery = window.matchMedia('(max-width: 760px)');

  let isOpen = false;
  let isTurning = false;
  let currentIndex = 0;
  let touchStart = null;
  let turnTimer = null;
  let suppressEdgeClick = false;

  const isMobile = () => mobileQuery.matches;
  const interactiveSelector = 'a,button,input,select,textarea,.leaflet-container,.leaflet-control,.ges-map-marker-wrap,.ges-google-pulse-marker,[contenteditable="true"]';

  function selectedIndexes() {
    if (!isOpen) return [];
    return isMobile() ? [currentIndex] : [currentIndex, Math.min(currentIndex + 1, pageCount - 1)];
  }

  function updateControls() {
    const lastIndex = isMobile() ? pageCount - 1 : pageCount - 2;
    const firstVisible = currentIndex + 1;
    const lastVisible = isMobile() ? firstVisible : Math.min(currentIndex + 2, pageCount);

    if (indicator) {
      indicator.textContent = !isOpen
        ? 'Cover'
        : (isMobile() ? `Page ${firstVisible} of ${pageCount}` : `Pages ${firstVisible}–${lastVisible} of ${pageCount}`);
    }
    if (prevButton) {
      prevButton.disabled = !isOpen || currentIndex <= 0 || isTurning;
      prevButton.hidden = !isOpen;
    }
    if (nextButton) {
      nextButton.disabled = !isOpen || currentIndex >= lastIndex || isTurning;
      nextButton.hidden = !isOpen;
    }
    if (closeButton) closeButton.hidden = !isOpen;
    if (openButton) openButton.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
  }

  function announceVisiblePages() {
    const indexes = selectedIndexes();
    if (!indexes.includes(6)) return;
    document.dispatchEvent(new CustomEvent('ges:story-book-page-shown', { detail: { pageIndexes: indexes } }));
  }

  function renderPages() {
    const visible = new Set(selectedIndexes());
    pages.forEach((page, index) => {
      const active = visible.has(index);
      page.classList.toggle('is-visible', active);
      page.setAttribute('aria-hidden', active ? 'false' : 'true');
      page.inert = !active;
    });
    updateControls();
    announceVisiblePages();
  }

  function clonePageForTurn(index) {
    const source = pages[index];
    if (!source) return document.createElement('div');
    const clone = source.cloneNode(true);
    clone.classList.remove('is-visible');
    clone.classList.add('is-flip-copy');
    clone.removeAttribute('aria-label');
    clone.setAttribute('aria-hidden', 'true');
    clone.inert = true;
    clone.querySelectorAll('[id]').forEach((node) => node.removeAttribute('id'));
    clone.removeAttribute('data-page');

    const map = clone.querySelector('.ges-coverage-map');
    if (map) {
      const preview = document.createElement('div');
      preview.className = 'ges-book-map-preview';
      preview.textContent = 'AFGHANISTAN · SIX COVERED PROVINCES';
      map.replaceWith(preview);
    }
    clone.querySelectorAll('button,a').forEach((node) => {
      node.removeAttribute('id');
      node.setAttribute('tabindex', '-1');
    });
    return clone;
  }

  function createTurnLeaf(frontIndex, backIndex, direction) {
    const leaf = document.createElement('div');
    leaf.className = `ges-storybook-turn-leaf is-${direction}${isMobile() ? ' is-mobile' : ''}`;

    const front = document.createElement('div');
    front.className = 'ges-book-turn-face ges-book-turn-front';
    front.appendChild(clonePageForTurn(frontIndex));

    const back = document.createElement('div');
    back.className = 'ges-book-turn-face ges-book-turn-back';
    back.appendChild(clonePageForTurn(backIndex));

    leaf.append(front, back);
    stage.appendChild(leaf);
    requestAnimationFrame(() => requestAnimationFrame(() => leaf.classList.add('is-turning')));
    return leaf;
  }

  function turn(direction) {
    if (!isOpen || isTurning) return;
    const step = isMobile() ? 1 : 2;
    const oldIndex = currentIndex;
    const targetIndex = direction === 'next' ? oldIndex + step : oldIndex - step;
    const lastIndex = isMobile() ? pageCount - 1 : pageCount - 2;
    if (targetIndex < 0 || targetIndex > lastIndex) return;

    let frontIndex;
    let backIndex;
    if (isMobile()) {
      frontIndex = oldIndex;
      backIndex = targetIndex;
    } else if (direction === 'next') {
      frontIndex = oldIndex + 1;
      backIndex = targetIndex;
    } else {
      frontIndex = oldIndex;
      backIndex = targetIndex + 1;
    }

    isTurning = true;
    currentIndex = targetIndex;
    renderPages();
    const leaf = createTurnLeaf(frontIndex, backIndex, direction);
    updateControls();

    window.clearTimeout(turnTimer);
    turnTimer = window.setTimeout(() => {
      leaf.remove();
      isTurning = false;
      renderPages();
    }, window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 40 : 850);
  }

  function openBook() {
    if (isOpen || isTurning) return;
    isOpen = true;
    book.classList.add('is-open');
    renderPages();
    window.setTimeout(() => book.classList.add('is-open-complete'), 980);
    stage.focus({ preventScroll: true });
  }

  function closeBook() {
    if (!isOpen || isTurning) return;
    isOpen = false;
    book.classList.remove('is-open-complete');
    book.classList.remove('is-open');
    currentIndex = 0;
    renderPages();
  }

  openButton?.addEventListener('click', openBook);
  prevButton?.addEventListener('click', () => turn('prev'));
  nextButton?.addEventListener('click', () => turn('next'));
  closeButton?.addEventListener('click', closeBook);

  stage.addEventListener('keydown', (event) => {
    if (!isOpen || isTurning || event.altKey || event.ctrlKey || event.metaKey) return;
    if (event.target.closest(interactiveSelector)) return;
    if (event.key === 'ArrowRight') {
      event.preventDefault();
      turn('next');
    } else if (event.key === 'ArrowLeft') {
      event.preventDefault();
      turn('prev');
    }
  });

  stage.addEventListener('pointerdown', (event) => {
    if (!isOpen || isTurning || event.button !== 0 || event.target.closest(interactiveSelector)) {
      touchStart = null;
      return;
    }
    touchStart = { x: event.clientX, y: event.clientY, pointerId: event.pointerId };
  }, { passive: true });

  stage.addEventListener('pointerup', (event) => {
    if (!touchStart || isTurning) return;
    const dx = event.clientX - touchStart.x;
    const dy = event.clientY - touchStart.y;
    touchStart = null;
    if (Math.abs(dx) < 52 || Math.abs(dx) < Math.abs(dy) * 1.25) return;
    suppressEdgeClick = true;
    window.setTimeout(() => { suppressEdgeClick = false; }, 450);
    turn(dx < 0 ? 'next' : 'prev');
  }, { passive: true });
  stage.addEventListener('pointercancel', () => { touchStart = null; }, { passive: true });

  // Clicking the outer page margins turns the book; the live map and its controls remain untouched.
  stage.addEventListener('click', (event) => {
    if (!isOpen || isTurning || suppressEdgeClick || event.target.closest(interactiveSelector)) return;
    const rect = stage.getBoundingClientRect();
    const x = event.clientX - rect.left;
    const edge = rect.width * (isMobile() ? 0.13 : 0.075);
    if (x >= rect.width - edge) turn('next');
    else if (x <= edge) turn('prev');
  });

  mobileQuery.addEventListener?.('change', () => {
    if (!isOpen) return;
    if (!isMobile()) currentIndex = Math.min(pageCount - 2, Math.floor(currentIndex / 2) * 2);
    renderPages();
  });

  renderPages();
  updateControls();
})();
