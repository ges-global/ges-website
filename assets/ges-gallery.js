(() => {
  'use strict';

  const escapeHTML = (value) => String(value ?? '').replace(/[&<>"']/g, char => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  })[char]);
  const clean = (value) => String(value ?? '').trim();
  const toWesternDigits = (value) => String(value ?? '').replace(/[۰-۹]/g, d => String('۰۱۲۳۴۵۶۷۸۹'.indexOf(d))).replace(/[٠-٩]/g, d => String('٠١٢٣٤٥٦٧٨٩'.indexOf(d)));

  const icon = (name) => {
    if (name === 'location') return '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M19 10c0 5-7 11-7 11S5 15 5 10a7 7 0 1 1 14 0Z"/><circle cx="12" cy="10" r="2.2"/></svg>';
    if (name === 'department') return '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 21h18M5 21V6l7-3 7 3v15M9 9h1m4 0h1m-6 4h1m4 0h1m-5 8v-4h4v4"/></svg>';
    if (name === 'year') return '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/></svg>';
    return '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="5" width="17" height="16" rx="2"/><path d="M7.5 3v4M16.5 3v4M3.5 9.5h17"/></svg>';
  };

  // The year is always an explicit CMS value; never derive it from the date.
  const yearOf = (item) => {
    const supplied = toWesternDigits(clean(item && item.year));
    return /^\d{4}$/.test(supplied) ? supplied : '';
  };
  const dateOf = (item) => clean(item && item.date);

  const photosOf = (item) => {
    if (Array.isArray(item && item.photos)) {
      return item.photos.filter(photo => photo && clean(photo.image));
    }
    // Backward compatibility with the earlier one-photo-per-record CMS format.
    return item && clean(item.image) ? [{ image: item.image, alt: item.alt || item.title || '', caption: '' }] : [];
  };

  const metadata = (item) => {
    const rows = [];
    const department = clean(item.department || item.section);
    const location = clean(item.location || item.venue);
    const date = dateOf(item);
    const year = yearOf(item);
    if (department) rows.push(`<div class="ges-gallery-meta-row">${icon('department')}<span><strong>Department:</strong> ${escapeHTML(department)}</span></div>`);
    if (location) rows.push(`<div class="ges-gallery-meta-row">${icon('location')}<span><strong>Location:</strong> ${escapeHTML(location)}</span></div>`);
    if (date) rows.push(`<div class="ges-gallery-meta-row">${icon('date')}<span><strong>Date:</strong> ${escapeHTML(date)}</span></div>`);
    if (year) rows.push(`<div class="ges-gallery-meta-row">${icon('year')}<span><strong>Year:</strong> ${escapeHTML(year)}</span></div>`);
    return rows.join('');
  };

  function readEmbeddedGallery(previewMode) {
    const elementId = previewMode ? 'gesGalleryEmbeddedPreviewData' : 'gesGalleryEmbeddedData';
    const embedded = document.getElementById(elementId);
    if (!embedded) return null;
    try {
      const parsed = JSON.parse(embedded.textContent || 'null');
      return Array.isArray(parsed) ? parsed : null;
    } catch (error) {
      console.warn('GES Gallery embedded data could not be parsed.', error);
      return null;
    }
  }

  async function loadGallery(previewMode) {
    const source = previewMode ? 'data/gallery-preview.json' : 'data/gallery.json';
    let data = null;
    try {
      const response = await fetch(source, { cache: 'no-store' });
      if (!response.ok) throw new Error(`Gallery data request failed: ${response.status}`);
      const fetched = await response.json();
      if (Array.isArray(fetched)) data = fetched;
    } catch (error) {
      // Browsers commonly block fetch() for local file:// pages. The embedded
      // copy keeps the complete gallery visible when the ZIP is opened directly.
      console.info('GES Gallery is using its embedded content fallback.', error);
    }
    if (!Array.isArray(data)) data = readEmbeddedGallery(previewMode);
    if (!Array.isArray(data)) return [];
    return data.filter(item => {
      if (!item) return false;
      const photos = photosOf(item);
      if (!photos.length) return false;
      return previewMode ? item.isSample === true : item.published === true && item.isSample !== true;
    });
  }

  function init() {
    const grid = document.getElementById('galleryList');
    if (!grid) return;

    const search = document.getElementById('gallerySearch');
    const yearSelect = document.getElementById('galleryYear');
    const categoryHost = document.getElementById('galleryCategoryFilters');
    const count = document.getElementById('galleryResultsCount');
    const countNumber = document.getElementById('galleryCountNumber');
    const countLabel = document.getElementById('galleryCountLabel');
    const countContext = document.getElementById('galleryCountContext');
    const previewNotice = document.getElementById('galleryPreviewNotice');

    const albumDialog = document.getElementById('galleryDialog');
    const albumClose = document.getElementById('galleryDialogClose');
    const albumCategory = document.getElementById('galleryDialogCategory');
    const albumTitle = document.getElementById('galleryDialogTitle');
    const albumDescription = document.getElementById('galleryDialogDescription');
    const albumMeta = document.getElementById('galleryDialogMeta');
    const albumCount = document.getElementById('galleryDialogPhotoCount');
    const albumPhotos = document.getElementById('galleryDialogPhotos');

    const lightbox = document.getElementById('galleryLightbox');
    const lightboxImage = document.getElementById('galleryLightboxImage');
    const lightboxCaption = document.getElementById('galleryLightboxCaption');
    const lightboxCounter = document.getElementById('galleryLightboxCounter');
    const lightboxClose = document.getElementById('galleryLightboxClose');
    const lightboxPrevious = document.getElementById('galleryLightboxPrevious');
    const lightboxNext = document.getElementById('galleryLightboxNext');

    const previewMode = new URLSearchParams(window.location.search).get('preview') === 'samples';
    let allItems = [];
    let activeCategory = 'all';
    let activeLightboxPhotos = [];
    let activeLightboxIndex = 0;

    if (previewMode && previewNotice) previewNotice.hidden = false;

    const emptyMarkup = (title, description, showClear = false) => `
      <div class="ges-gallery-empty">
        <span class="ges-gallery-empty-icon" aria-hidden="true"><svg viewBox="0 0 24 24"><rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="8.5" cy="9" r="1.5"/><path d="m4 17 5-5 3 3 3.5-4L20 17"/></svg></span>
        <h3>${escapeHTML(title)}</h3>
        <p>${escapeHTML(description)}</p>
        ${showClear ? '<button class="ges-gallery-filter is-active" id="galleryClearFilters" type="button" style="margin-top:17px">Clear filters</button>' : ''}
      </div>`;

    function renderCategoryFilters() {
      const available = [...new Set(allItems.map(item => clean(item.category)).filter(Boolean))]
        .sort((a, b) => a.localeCompare(b));
      if (activeCategory !== 'all' && !available.includes(activeCategory)) activeCategory = 'all';
      categoryHost.innerHTML = [
        `<button class="ges-gallery-filter ${activeCategory === 'all' ? 'is-active' : ''}" type="button" data-category="all" aria-pressed="${activeCategory === 'all'}">All Photos</button>`,
        ...available.map(category => `<button class="ges-gallery-filter ${activeCategory === category ? 'is-active' : ''}" type="button" data-category="${escapeHTML(category)}" aria-pressed="${activeCategory === category}">${escapeHTML(category)}</button>`)
      ].join('');
    }

    function renderYearOptions() {
      const current = yearSelect.value || 'all';
      const years = [...new Set(allItems.map(yearOf).filter(Boolean))].sort((a, b) => Number(b) - Number(a));
      yearSelect.innerHTML = '<option value="all">All Years</option>' + years.map(year => `<option value="${escapeHTML(year)}">${escapeHTML(year)}</option>`).join('');
      yearSelect.value = years.includes(current) ? current : 'all';
    }

    function updateCount(photographCount, activityCount) {
      const amount = Number(photographCount) || 0;
      const activities = Number(activityCount) || 0;
      if (countNumber) countNumber.textContent = String(amount);
      if (countLabel) countLabel.textContent = amount === 1 ? 'Photograph' : 'Photographs';
      if (countContext) countContext.textContent = previewMode
        ? 'Sample layout preview'
        : `${activities} ${activities === 1 ? 'activity album' : 'activity albums'}`;
      if (count) count.setAttribute('aria-label', `${amount} ${amount === 1 ? 'photograph' : 'photographs'} across ${activities} activities`);
    }

    function openAlbum(item) {
      if (!albumDialog) return;
      const photos = photosOf(item);
      const category = clean(item.category);
      const title = clean(item.title) || 'GES Activity';
      const description = clean(item.description);
      const meta = metadata(item);

      albumCategory.textContent = category;
      albumCategory.hidden = !category;
      albumTitle.textContent = title;
      albumDescription.textContent = description;
      albumDescription.hidden = !description;
      albumMeta.innerHTML = meta;
      albumMeta.hidden = !meta;
      albumCount.textContent = `${photos.length} ${photos.length === 1 ? 'photograph' : 'photographs'}`;
      albumPhotos.innerHTML = photos.map((photo, index) => {
        const alt = clean(photo.alt) || clean(photo.caption) || title;
        const caption = clean(photo.caption);
        return `
          <figure class="ges-gallery-detail-photo">
            <button class="ges-gallery-detail-photo-frame" type="button" data-lightbox-index="${index}" aria-label="Open photograph ${index + 1} from ${escapeHTML(title)}">
              <img src="${escapeHTML(photo.image)}" alt="${escapeHTML(alt)}" loading="lazy" decoding="async">
              <span class="ges-gallery-image-hint">View Photo</span>
            </button>
            ${caption ? `<figcaption>${escapeHTML(caption)}</figcaption>` : ''}
          </figure>`;
      }).join('');

      albumPhotos.querySelectorAll('[data-lightbox-index]').forEach(button => {
        button.addEventListener('click', () => openLightbox(photos, Number(button.dataset.lightboxIndex)));
      });

      albumDialog.setAttribute('aria-label', title);
      if (typeof albumDialog.showModal === 'function') albumDialog.showModal();
      else albumDialog.setAttribute('open', '');
    }

    function renderLightbox() {
      const photo = activeLightboxPhotos[activeLightboxIndex];
      if (!photo) return;
      lightboxImage.src = photo.image;
      lightboxImage.alt = clean(photo.alt) || clean(photo.caption) || 'GES activity photograph';
      lightboxCaption.textContent = clean(photo.caption);
      lightboxCaption.hidden = !clean(photo.caption);
      lightboxCounter.textContent = `${activeLightboxIndex + 1} / ${activeLightboxPhotos.length}`;
      lightboxPrevious.hidden = activeLightboxPhotos.length < 2;
      lightboxNext.hidden = activeLightboxPhotos.length < 2;
    }

    function openLightbox(photos, index) {
      activeLightboxPhotos = photos;
      activeLightboxIndex = Math.min(Math.max(index, 0), photos.length - 1);
      renderLightbox();
      if (typeof lightbox.showModal === 'function') lightbox.showModal();
      else lightbox.setAttribute('open', '');
    }

    function stepLightbox(direction) {
      if (activeLightboxPhotos.length < 2) return;
      activeLightboxIndex = (activeLightboxIndex + direction + activeLightboxPhotos.length) % activeLightboxPhotos.length;
      renderLightbox();
    }

    function render() {
      const query = clean(search.value).toLocaleLowerCase();
      const year = yearSelect.value;
      const items = allItems.filter(item => {
        const category = clean(item.category);
        const photos = photosOf(item);
        const searchable = [item.title, item.description, category, item.department, item.location, item.date, yearOf(item),
          ...photos.flatMap(photo => [photo.caption, photo.alt])]
          .filter(Boolean).join(' ').toLocaleLowerCase();
        return (activeCategory === 'all' || category === activeCategory) &&
          (year === 'all' || yearOf(item) === year) &&
          (!query || searchable.includes(query));
      });

      const photoTotal = items.reduce((sum, item) => sum + photosOf(item).length, 0);
      updateCount(photoTotal, items.length);

      if (!allItems.length) {
        grid.innerHTML = emptyMarkup(
          previewMode ? 'Sample activities are not available' : 'GES activities will appear here soon',
          previewMode
            ? 'The sample preview file could not be loaded. Please check that data/gallery-preview.json is included in the website files.'
            : 'Approved activity albums will appear here when they are added and published through the GES content manager. Category and year filters appear automatically when those details are assigned.'
        );
        return;
      }

      if (!items.length) {
        grid.innerHTML = emptyMarkup('No matching activities', 'Try another search term or clear the selected filters.', true);
        document.getElementById('galleryClearFilters')?.addEventListener('click', () => {
          activeCategory = 'all'; search.value = ''; yearSelect.value = 'all';
          renderCategoryFilters(); render();
        });
        return;
      }

      grid.innerHTML = items.map(item => {
        const photos = photosOf(item);
        const cover = clean(item.coverImage) || photos[0].image;
        const coverAlt = clean(photos[0].alt) || clean(item.title) || 'GES activity photograph';
        const category = clean(item.category);
        const title = clean(item.title) || 'GES Activity';
        const description = clean(item.description);
        const meta = metadata(item);
        const index = allItems.indexOf(item);
        const canNavigate = photos.length > 1;
        const carousel = photos.length ? `
          <div class="ges-gallery-carousel" role="group" aria-label="Photo navigation, ${photos.length} photographs">
            <button class="ges-gallery-carousel-arrow" type="button" data-carousel-step="-1" aria-label="Previous photo" ${canNavigate ? '' : 'disabled aria-disabled="true"'}>‹</button>
            <div class="ges-gallery-carousel-dots" role="group" aria-label="Choose a photo">
              ${photos.map((photo, photoIndex) => `<button class="ges-gallery-carousel-dot${photoIndex === 0 ? ' is-active' : ''}" type="button" data-carousel-index="${photoIndex}" aria-label="Show photo ${photoIndex + 1}" aria-pressed="${photoIndex === 0}"><span class="ges-gallery-sr-only">Photo ${photoIndex + 1}</span></button>`).join('')}
            </div>
            <span class="ges-gallery-carousel-counter" aria-live="polite">1 / ${photos.length}</span>
            <button class="ges-gallery-carousel-arrow" type="button" data-carousel-step="1" aria-label="Next photo" ${canNavigate ? '' : 'disabled aria-disabled="true"'}>›</button>
          </div>` : '';
        return `
          <article class="ges-gallery-card${previewMode ? ' is-sample' : ''}">
            <div class="ges-gallery-card-cover" data-gallery-cover data-album-index="${index}">
              <button class="ges-gallery-cover-open" type="button" aria-label="Open photo album: ${escapeHTML(title)}">
                <img data-cover-image src="${escapeHTML(cover)}" alt="${escapeHTML(coverAlt)}" loading="lazy" decoding="async">
              </button>
              ${category ? `<span class="ges-gallery-cover-category">${escapeHTML(category)}</span>` : ''}
              ${previewMode ? '<span class="ges-gallery-sample-stamp">SAMPLE</span>' : ''}
              ${carousel}
            </div>
            <div class="ges-gallery-card-body">
              <h3 class="ges-gallery-card-title">${escapeHTML(title)}</h3>
              ${description ? `<p class="ges-gallery-description">${escapeHTML(description)}</p>` : ''}
              ${meta ? `<div class="ges-gallery-meta">${meta}</div>` : ''}
            </div>
          </article>`;
      }).join('');

      // Each activity card previews its own album. Dots, arrows and swipe
      // update only the cover; tapping the photograph opens the full album.
      grid.querySelectorAll('[data-gallery-cover]').forEach(cover => {
        const item = allItems[Number(cover.dataset.albumIndex)];
        if (!item) return;
        const photos = photosOf(item);
        const imageButton = cover.querySelector('.ges-gallery-cover-open');
        const image = cover.querySelector('[data-cover-image]');
        let activeIndex = 0;
        let pointerStart = null;
        let suppressClickUntil = 0;

        const showPhoto = (nextIndex) => {
          if (!photos.length) return;
          activeIndex = (nextIndex + photos.length) % photos.length;
          const photo = photos[activeIndex];
          image.src = photo.image;
          image.alt = clean(photo.alt) || clean(photo.caption) || clean(item.title) || 'GES activity photograph';
          cover.querySelectorAll('[data-carousel-index]').forEach(dot => {
            const isActive = Number(dot.dataset.carouselIndex) === activeIndex;
            dot.classList.toggle('is-active', isActive);
            dot.setAttribute('aria-pressed', String(isActive));
          });
          const counter = cover.querySelector('.ges-gallery-carousel-counter');
          if (counter) counter.textContent = `${activeIndex + 1} / ${photos.length}`;
          const carousel = cover.querySelector('.ges-gallery-carousel');
          if (carousel) carousel.setAttribute('aria-label', `Photo ${activeIndex + 1} of ${photos.length}`);
        };

        cover.querySelectorAll('[data-carousel-step]').forEach(button => {
          button.addEventListener('click', event => {
            event.preventDefault(); event.stopPropagation();
            showPhoto(activeIndex + Number(button.dataset.carouselStep));
          });
        });
        cover.querySelectorAll('[data-carousel-index]').forEach(button => {
          button.addEventListener('click', event => {
            event.preventDefault(); event.stopPropagation();
            showPhoto(Number(button.dataset.carouselIndex));
          });
        });

        imageButton?.addEventListener('pointerdown', event => {
          pointerStart = { x: event.clientX, y: event.clientY, id: event.pointerId };
        });
        imageButton?.addEventListener('pointerup', event => {
          if (!pointerStart || pointerStart.id !== event.pointerId || photos.length < 2) { pointerStart = null; return; }
          const dx = event.clientX - pointerStart.x;
          const dy = event.clientY - pointerStart.y;
          pointerStart = null;
          if (Math.abs(dx) > 42 && Math.abs(dx) > Math.abs(dy) * 1.15) {
            showPhoto(activeIndex + (dx < 0 ? 1 : -1));
            suppressClickUntil = Date.now() + 650;
          }
        });
        imageButton?.addEventListener('pointercancel', () => { pointerStart = null; });
        imageButton?.addEventListener('click', event => {
          if (Date.now() < suppressClickUntil) {
            event.preventDefault(); event.stopPropagation();
            return;
          }
          openAlbum(item);
        });
      });
    }

    categoryHost.addEventListener('click', event => {
      const button = event.target.closest('[data-category]');
      if (!button) return;
      activeCategory = button.dataset.category;
      renderCategoryFilters();
      render();
    });
    search.addEventListener('input', render);
    yearSelect.addEventListener('change', render);
    albumClose?.addEventListener('click', () => albumDialog.close());
    albumDialog?.addEventListener('click', event => { if (event.target === albumDialog) albumDialog.close(); });
    lightboxClose?.addEventListener('click', () => lightbox.close());
    lightboxPrevious?.addEventListener('click', () => stepLightbox(-1));
    lightboxNext?.addEventListener('click', () => stepLightbox(1));
    lightbox?.addEventListener('click', event => { if (event.target === lightbox) lightbox.close(); });
    lightbox?.addEventListener('keydown', event => {
      if (event.key === 'ArrowLeft') stepLightbox(1);
      if (event.key === 'ArrowRight') stepLightbox(-1);
    });

    loadGallery(previewMode).then(items => {
      allItems = items;
      renderCategoryFilters();
      renderYearOptions();
      render();
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init, { once: true });
  else init();
})();
