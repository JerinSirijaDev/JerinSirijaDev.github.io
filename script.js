const fireflyLayer = document.getElementById('fireflies');

const siteNav = document.querySelector('.site-nav');

if (siteNav) {
  const navPreview = siteNav.querySelector('.nav-preview');
  const previewTitle = navPreview.querySelector('.nav-preview-title');
  const previewDescription = navPreview.querySelector('.nav-preview-description');

  function showNavPreview(link) {
    navPreview.classList.remove('is-visible');
    navPreview.dataset.kind = link.dataset.previewKind;
    previewTitle.textContent = link.dataset.previewTitle;
    previewDescription.textContent = link.dataset.previewDescription;
    requestAnimationFrame(() => navPreview.classList.add('is-visible'));
  }

  function hideNavPreview() {
    navPreview.classList.remove('is-visible');
  }

  siteNav.querySelectorAll('.nav-link').forEach((link) => {
    link.addEventListener('pointerenter', () => showNavPreview(link));
    link.addEventListener('focus', () => showNavPreview(link));
  });

  siteNav.addEventListener('pointerleave', () => {
    if (!siteNav.contains(document.activeElement)) hideNavPreview();
  });
  siteNav.addEventListener('focusout', (event) => {
    if (!siteNav.contains(event.relatedTarget) && !siteNav.matches(':hover')) hideNavPreview();
  });
}

if (fireflyLayer && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
  const fireflyCount = window.innerWidth < 700 ? 10 : 18;

  for (let index = 0; index < fireflyCount; index += 1) {
    const firefly = document.createElement('div');
    const duration = 5 + Math.random() * 8;
    firefly.className = 'firefly';
    firefly.style.left = `${Math.random() * 100}vw`;
    firefly.style.top = `${Math.random() * 100}vh`;
    firefly.style.setProperty('--dx', `${Math.random() * 160 - 80}px`);
    firefly.style.setProperty('--dy', `${Math.random() * 160 - 80}px`);
    firefly.style.animationDuration = `${duration}s, ${2.5 + Math.random() * 2}s`;
    firefly.style.animationDelay = `${Math.random() * -duration}s, ${Math.random() * 3}s`;
    fireflyLayer.appendChild(firefly);
  }
}

const lightbox = document.getElementById('lightbox');
const artworkButtons = [...document.querySelectorAll('.piece-open')];

if (lightbox && artworkButtons.length > 0) {
  const lightboxImage = document.getElementById('lightboxImg');
  const lightboxCaption = document.getElementById('lightboxCap');
  let activeArtwork = 0;

  function showArtwork(index) {
    activeArtwork = (index + artworkButtons.length) % artworkButtons.length;
    const artwork = artworkButtons[activeArtwork];
    lightboxImage.src = artwork.dataset.full;
    lightboxImage.alt = artwork.dataset.alt;
    lightboxCaption.textContent = artwork.dataset.title;
  }

  artworkButtons.forEach((button, index) => {
    const piece = button.closest('.piece');
    const existingChildren = [...piece.children];

    const inner = document.createElement('div');
    inner.className = 'piece-inner';

    const front = document.createElement('div');
    front.className = 'piece-front';
    existingChildren.forEach((child) => front.appendChild(child));

    piece.appendChild(inner);
    inner.appendChild(front);

    const back = document.createElement('div');
    back.className = 'piece-back';
    back.innerHTML = `
      <h3>${button.dataset.title}</h3>
      <p class="piece-note"></p>
      <div class="piece-back-actions">
        <button type="button" class="piece-flip-back">Back</button>
        <button type="button" class="piece-full-view">View full size</button>
      </div>`;
    back.querySelector('.piece-note').textContent = button.dataset.description || '';
    inner.appendChild(back);

    button.addEventListener('click', () => {
      showArtwork(index);
      lightbox.showModal();
    });

    const caption = front.querySelector('figcaption');
    if (caption) {
      caption.addEventListener('pointerdown', (event) => {
        event.preventDefault();
        event.stopPropagation();
        piece.classList.add('is-flipped');
      });
    }

    piece.addEventListener('pointerdown', (event) => {
      if (!piece.classList.contains('is-flipped')) return;
      if (event.target.closest('.piece-back-actions')) return;

      event.preventDefault();
      event.stopImmediatePropagation();
      piece.classList.remove('is-flipped');
    }, true);

    back.addEventListener('pointerdown', (event) => {
      if (event.target.closest('.piece-back-actions')) return;
      event.preventDefault();
      event.stopImmediatePropagation();
      piece.classList.remove('is-flipped');
    }, true);

    back.querySelector('.piece-flip-back').addEventListener('pointerdown', (event) => {
      event.preventDefault();
      event.stopImmediatePropagation();
      piece.classList.remove('is-flipped');
    }, true);

    back.querySelector('.piece-full-view').addEventListener('click', () => {
      showArtwork(index);
      lightbox.showModal();
    });
  });

  document.getElementById('lightboxClose').addEventListener('click', () => lightbox.close());
  document.getElementById('lightboxPrevious').addEventListener('click', () => showArtwork(activeArtwork - 1));
  document.getElementById('lightboxNext').addEventListener('click', () => showArtwork(activeArtwork + 1));
  lightbox.addEventListener('click', (event) => {
    if (event.target === lightbox) lightbox.close();
  });
  lightbox.addEventListener('close', () => {
    lightboxImage.src = '';
  });
  lightbox.addEventListener('keydown', (event) => {
    if (event.key === 'ArrowLeft') showArtwork(activeArtwork - 1);
    if (event.key === 'ArrowRight') showArtwork(activeArtwork + 1);
  });
}