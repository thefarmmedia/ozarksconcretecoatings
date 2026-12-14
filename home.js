const menuButton = document.querySelector('#hbtn');
const menu = document.querySelector('#mmenu');

function setMenu(open) {
  menu.hidden = !open;
  menu.classList.toggle('open', open);
  menuButton.setAttribute('aria-expanded', String(open));
}

menuButton.addEventListener('click', () => setMenu(menu.hidden));
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && !menu.hidden) {
    setMenu(false);
    menuButton.focus();
  }
});
menu.addEventListener('click', event => {
  if (event.target.closest('a')) setMenu(false);
});

const serviceImage = document.querySelector('#svcImgEl');
const serviceTitle = document.querySelector('#svcTitle');
const serviceLink = document.querySelector('#svcLink');

function previewService(event) {
  const item = event.currentTarget;
  document.querySelector('.svc-item.active')?.classList.remove('active');
  item.classList.add('active');
  serviceImage.src = item.dataset.img;
  serviceImage.width = Number(item.dataset.imgWidth);
  serviceImage.height = Number(item.dataset.imgHeight);
  serviceTitle.textContent = item.dataset.title;
  serviceLink.href = item.href;
  serviceLink.textContent = item.dataset.linkTxt + ' →';
}

for (const service of document.querySelectorAll('.svc-item')) {
  service.addEventListener('pointerenter', previewService);
  service.addEventListener('focus', previewService);
}

const quoteForm = document.querySelector('#quote-form iframe');
const quoteOrigin = new URL(quoteForm.src).origin;

window.addEventListener('message', event => {
  if (event.origin !== quoteOrigin || event.source !== quoteForm.contentWindow) return;
  if (typeof event.data !== 'string') return;
  const [action, value] = event.data.split(':');
  const height = Number(value);
  if (!Number.isInteger(height) || height < 1 || height > 10000) return;
  if (action === 'setHeight') {
    quoteForm.height = height;
    quoteForm.style.setProperty('--quote-document-height', height + 'px');
  }
  if (action === 'setMinHeight') quoteForm.style.minHeight = height + 'px';
});

for (const year of document.querySelectorAll('.cur-yr')) year.textContent = new Date().getFullYear();

// Keep the mobile action bar clear of the form while a visitor fills it out.
const mobileBar = document.querySelector('.sticky-mob');
if (mobileBar && 'IntersectionObserver' in window) {
  new IntersectionObserver(([entry]) => {
    mobileBar.hidden = entry.isIntersecting;
  }, { rootMargin: '0px 0px -260px 0px' }).observe(document.querySelector('#quote-form'));
}
