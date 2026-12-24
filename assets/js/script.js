'use strict';
// Local file previews have no server to resolve directory index pages.
// Published HTTP URLs retain their clean paths.
if (window.location.protocol === 'file:') {
  document.querySelectorAll('a[href]').forEach(link => {
    const target = new URL(link.getAttribute('href'), document.baseURI);
    if (target.protocol === 'file:' && target.pathname.endsWith('/')) {
      target.pathname += 'index.html';
      link.href = target.href;
    }
  });
}

const menuButton = document.querySelector('.menu-toggle');
const navigation = document.querySelector('#navigation');
menuButton.addEventListener('click', () => {
  const open = menuButton.getAttribute('aria-expanded') !== 'true';
  menuButton.setAttribute('aria-expanded', String(open));
  navigation.classList.toggle('open', open);
});
navigation.addEventListener('click', event => {
  if (event.target.closest('a')) {
    navigation.classList.remove('open');
    menuButton.setAttribute('aria-expanded', 'false');
  }
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && navigation.classList.contains('open')) {
    navigation.classList.remove('open');
    menuButton.setAttribute('aria-expanded', 'false');
    menuButton.focus();
  }
});
const lightbox = document.querySelector('#lightbox');
function openDialog(dialog) {
  dialog.showModal();
  document.body.classList.add('modal-open');
}
document.querySelectorAll('.gallery-item').forEach(button => {
  button.addEventListener('click', () => {
    lightbox.querySelector('img').src = button.dataset.image;
    lightbox.querySelector('img').alt = button.dataset.caption;
    lightbox.querySelector('p').textContent = button.dataset.caption;
    openDialog(lightbox);
  });
});
document.querySelector('.legal-open').addEventListener('click', () => openDialog(document.querySelector('#legal')));
document.querySelectorAll('dialog').forEach(dialog => {
  dialog.querySelector('.dialog-close').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => {
    if (event.target === dialog) {
      const box = dialog.getBoundingClientRect();
      if (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom) dialog.close();
    }
  });
  dialog.addEventListener('close', () => document.body.classList.remove('modal-open'));
});
const links = [...navigation.querySelectorAll('a')];
if ('IntersectionObserver' in window && !document.body.classList.contains('editorial-page')) {
  const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) links.forEach(link => link.classList.toggle('active', link.hash === '#' + entry.target.id));
    });
  }, { rootMargin: '-10% 0px -60% 0px' });
  document.querySelectorAll('header[id], main section[id]').forEach(section => observer.observe(section));
}
document.querySelector('#year').textContent = String(new Date().getFullYear());

// Language pages are rendered in HTML for visitors and search engines.
const languageToggle = document.querySelector('#language-toggle');
const languageOptions = document.querySelector('#language-options');
const languageButtons = [...languageOptions.querySelectorAll('[data-language]')];
function closeLanguageMenu(restoreFocus = false) {
  languageOptions.hidden = true;
  languageToggle.setAttribute('aria-expanded', 'false');
  if (restoreFocus) languageToggle.focus();
}
languageToggle.addEventListener('click', () => {
  const open = languageOptions.hidden;
  languageOptions.hidden = !open;
  languageToggle.setAttribute('aria-expanded', String(open));
});
languageButtons.forEach(link => link.addEventListener('click', () => {
  try { localStorage.setItem('najd-language', link.dataset.language); } catch {}
}));
document.addEventListener('click', event => { if (!event.target.closest('.language-switch')) closeLanguageMenu(); });
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && !languageOptions.hidden) closeLanguageMenu(true);
});
languageToggle.addEventListener('keydown', event => {
  if (event.key === 'ArrowDown') {
    event.preventDefault(); languageOptions.hidden = false;
    languageToggle.setAttribute('aria-expanded', 'true'); languageButtons[0].focus();
  }
});
languageOptions.addEventListener('keydown', event => {
  if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
    event.preventDefault();
    const index = languageButtons.indexOf(document.activeElement);
    languageButtons[(index + (event.key === 'ArrowDown' ? 1 : -1) + languageButtons.length) % languageButtons.length].focus();
  }
});

