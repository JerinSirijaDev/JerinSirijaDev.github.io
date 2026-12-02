const fireflyLayer = document.getElementById('fireflies');

const siteNav = document.querySelector('.site-nav');
let cursorTrailCanvas = null;

if (siteNav) {
  const navPreview = siteNav.querySelector('.nav-preview');
  const previewTitle = navPreview.querySelector('.nav-preview-title');
  const previewDescription = navPreview.querySelector('.nav-preview-description');
  let previewHideTimeout;

  function showNavPreview(link) {
    window.clearTimeout(previewHideTimeout);
    navPreview.classList.remove('is-visible');
    navPreview.dataset.kind = link.dataset.previewKind;
    navPreview.setAttribute('aria-hidden', 'false');
    previewTitle.textContent = link.dataset.previewTitle;
    previewDescription.textContent = link.dataset.previewDescription;
    requestAnimationFrame(() => navPreview.classList.add('is-visible'));
  }

  function hideNavPreview() {
    window.clearTimeout(previewHideTimeout);
    navPreview.classList.remove('is-visible');
    navPreview.setAttribute('aria-hidden', 'true');
  }

  siteNav.querySelectorAll('.nav-link').forEach((link) => {
    link.addEventListener('pointerenter', () => showNavPreview(link));
    link.addEventListener('pointerleave', hideNavPreview);
    link.addEventListener('focus', () => showNavPreview(link));
  });

  siteNav.addEventListener('pointerleave', () => {
    if (siteNav.contains(document.activeElement)) return;
    previewHideTimeout = window.setTimeout(() => {
      if (!siteNav.matches(':hover') && !siteNav.contains(document.activeElement)) hideNavPreview();
    }, 300);
  });
  siteNav.addEventListener('focusout', (event) => {
    if (!siteNav.contains(event.relatedTarget) && !siteNav.matches(':hover')) hideNavPreview();
  });
}

const journalEntries = [...document.querySelectorAll('.journal-grid .entry')];

journalEntries.forEach((entry) => {
  const link = entry.querySelector('h2 a');
  if (!link) return;

  entry.setAttribute('role', 'link');
  entry.setAttribute('tabindex', '0');
  entry.setAttribute('aria-label', `Open journal entry: ${link.textContent.trim()}`);

  entry.addEventListener('click', () => {
    window.location.href = link.href;
  });
  entry.addEventListener('keydown', (event) => {
    if (event.key === 'Enter' || event.key === ' ') {
      event.preventDefault();
      window.location.href = link.href;
    }
  });
});

const openJournalArticle = document.querySelector('.journal-article');

if (openJournalArticle) {
  document.addEventListener('click', (event) => {
    if (!openJournalArticle.contains(event.target) && !event.target.closest('.site-nav')) {
      window.location.href = '../../journal.html';
    }
  });
}

if (window.matchMedia('(pointer: fine)').matches && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
  const trailCanvas = document.createElement('canvas');
  cursorTrailCanvas = trailCanvas;
  trailCanvas.className = 'cursor-firefly-trail';
  trailCanvas.setAttribute('aria-hidden', 'true');
  document.body.appendChild(trailCanvas);

  const trailContext = trailCanvas.getContext('2d');
  const pointer = { x: -100, y: -100, visible: false, lastMoveAt: 0 };
  const trail = [];
  const blinkPhase = Math.random() * 3000;

  function resizeTrailCanvas() {
    const scale = Math.min(window.devicePixelRatio || 1, 2);
    trailCanvas.width = Math.round(window.innerWidth * scale);
    trailCanvas.height = Math.round(window.innerHeight * scale);
    trailCanvas.style.width = `${window.innerWidth}px`;
    trailCanvas.style.height = `${window.innerHeight}px`;
    trailContext.setTransform(scale, 0, 0, scale, 0, 0);
  }

  resizeTrailCanvas();
  window.addEventListener('resize', resizeTrailCanvas);

  window.addEventListener('pointermove', (event) => {
    if (event.pointerType && event.pointerType !== 'mouse') return;
    pointer.x = event.clientX;
    pointer.y = event.clientY;
    pointer.visible = true;
    pointer.lastMoveAt = performance.now();
    trail.push({ x: pointer.x, y: pointer.y, life: 1 });
    if (trail.length > 32) trail.shift();
  });

  document.addEventListener('pointerleave', () => {
    pointer.visible = false;
  });

  function drawCursorFirefly(now) {
    trailContext.clearRect(0, 0, window.innerWidth, window.innerHeight);

    if (trail.length > 1) {
      trailContext.save();
      trailContext.lineCap = 'round';
      trailContext.lineJoin = 'round';

      for (let index = 1; index < trail.length; index += 1) {
        const current = trail[index];
        const previous = trail[index - 1];
        current.life -= 0.028;

        if (current.life <= 0) continue;

        trailContext.beginPath();
        trailContext.moveTo(previous.x, previous.y);
        trailContext.quadraticCurveTo(
          (previous.x + current.x) / 2,
          (previous.y + current.y) / 2 + Math.sin(index * 0.8) * 2,
          current.x,
          current.y,
        );
        trailContext.strokeStyle = `rgba(232, 161, 60, ${current.life * 0.55})`;
        trailContext.lineWidth = 1 + current.life * 1.4;
        trailContext.shadowColor = 'rgba(232, 161, 60, 0.9)';
        trailContext.shadowBlur = 7;
        trailContext.stroke();
      }

      trailContext.restore();
    }

    while (trail.length > 0 && trail[0].life <= 0) trail.shift();

    if (pointer.visible) {
      const stationary = now - pointer.lastMoveAt > 120;
      let glowOpacity = 0.9;
      if (stationary) {
        const glowCycle = ((now + blinkPhase) % 3000) / 3000;
        glowOpacity = glowCycle < 0.5
          ? 0.15 + glowCycle * 2 * 0.75
          : 0.9 - (glowCycle - 0.5) * 2 * 0.75;
      }

      trailContext.save();
      trailContext.beginPath();
      trailContext.arc(pointer.x, pointer.y, 3.3, 0, Math.PI * 2);
      trailContext.fillStyle = `rgba(232, 161, 60, ${glowOpacity})`;
      trailContext.shadowColor = `rgba(232, 161, 60, ${glowOpacity * 0.7})`;
      trailContext.shadowBlur = 6;
      trailContext.fill();
      trailContext.restore();
    }

    window.requestAnimationFrame(drawCursorFirefly);
  }

  window.requestAnimationFrame(drawCursorFirefly);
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
  const lightboxControls = lightbox.querySelector('.lightbox-controls');
  const descriptionView = document.getElementById('lightboxDescription');
  const descriptionTitle = document.getElementById('lightboxDescriptionTitle');
  const descriptionText = document.getElementById('lightboxDescriptionText');
  let activeArtwork = 0;

  function showArtwork(index) {
    activeArtwork = (index + artworkButtons.length) % artworkButtons.length;
    const artwork = artworkButtons[activeArtwork];
    lightbox.classList.remove('is-description');
    lightboxImage.hidden = false;
    lightboxCaption.hidden = false;
    lightboxControls.hidden = false;
    descriptionView.hidden = true;
    lightboxImage.src = artwork.dataset.full;
    lightboxImage.alt = artwork.dataset.alt;
    lightboxCaption.textContent = artwork.dataset.title;
  }

  function showDescription(index) {
    const artwork = artworkButtons[index];
    lightbox.classList.add('is-description');
    lightboxImage.hidden = true;
    lightboxCaption.hidden = true;
    lightboxControls.hidden = true;
    descriptionView.hidden = false;
    descriptionTitle.textContent = artwork.dataset.title;
    descriptionText.textContent = artwork.dataset.description || '';
    if (cursorTrailCanvas) lightbox.appendChild(cursorTrailCanvas);
    lightbox.showModal();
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
      <button type="button" class="piece-note"></button>
      <div class="piece-medium" hidden>
        <span class="piece-medium-icon" aria-hidden="true"></span>
        <span class="piece-medium-text"></span>
      </div>
      <div class="piece-back-actions">
        <button type="button" class="piece-flip-back">Back</button>
        <button type="button" class="piece-full-view">View full size</button>
      </div>`;
    const pieceNote = back.querySelector('.piece-note');
    pieceNote.textContent = button.dataset.description || '';
    pieceNote.setAttribute('aria-label', `Read the full description for ${button.dataset.title}`);
    const tool = button.dataset.tool?.trim();
    if (tool) {
      const medium = back.querySelector('.piece-medium');
      const icon = back.querySelector('.piece-medium-icon');
      const toolKey = tool.toLowerCase();
      const toolIcons = {
        krita: '<img src="gallery/icons/krita.png" alt="">',
        photoshop: '<img src="gallery/icons/photoshop.jpg" alt="">',
        'ibis paint': '<img src="gallery/icons/ibis-paint-x.jpg" alt="">',
        other: '<svg viewBox="0 0 24 24"><path d="M12 2a10 10 0 1 0 0 20h1.2a2.8 2.8 0 0 0 2.1-4.7 1.2 1.2 0 0 1 .9-2h1.3A4.5 4.5 0 0 0 22 10.8C22 5.9 17.5 2 12 2Zm-5 11a1.5 1.5 0 1 1 0-3 1.5 1.5 0 0 1 0 3Zm3-5a1.5 1.5 0 1 1 0-3 1.5 1.5 0 0 1 0 3Zm5 0a1.5 1.5 0 1 1 0-3 1.5 1.5 0 0 1 0 3Zm3 4a1.5 1.5 0 1 1 0-3 1.5 1.5 0 0 1 0 3Z"/></svg>',
      };
      const iconKey = Object.hasOwn(toolIcons, toolKey) ? toolKey : 'other';
      icon.innerHTML = toolIcons[iconKey];
      back.querySelector('.piece-medium-text').textContent = tool;
      medium.hidden = false;
    }
    inner.appendChild(back);

    button.addEventListener('click', () => {
      showArtwork(index);
      if (cursorTrailCanvas) lightbox.appendChild(cursorTrailCanvas);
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

    pieceNote.addEventListener('click', () => {
      showDescription(index);
    });

    piece.addEventListener('pointerdown', (event) => {
      if (!piece.classList.contains('is-flipped')) return;
      if (event.target.closest('.piece-back-actions, .piece-note')) return;

      event.preventDefault();
      event.stopImmediatePropagation();
      piece.classList.remove('is-flipped');
    }, true);

    back.addEventListener('pointerdown', (event) => {
      if (event.target.closest('.piece-back-actions, .piece-note')) return;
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
      if (cursorTrailCanvas) lightbox.appendChild(cursorTrailCanvas);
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
    lightbox.classList.remove('is-description');
    lightboxImage.hidden = false;
    lightboxCaption.hidden = false;
    lightboxControls.hidden = false;
    descriptionView.hidden = true;
    if (cursorTrailCanvas) document.body.appendChild(cursorTrailCanvas);
  });
  lightbox.addEventListener('keydown', (event) => {
    if (lightbox.classList.contains('is-description')) return;
    if (event.key === 'ArrowLeft') showArtwork(activeArtwork - 1);
    if (event.key === 'ArrowRight') showArtwork(activeArtwork + 1);
  });
}
