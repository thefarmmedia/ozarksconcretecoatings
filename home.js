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

const quoteLink = document.querySelector('#home-quote-link');
let calculatorLoading;
let form;

function openQuote() {
  form = document.createElement('iframe');
  form.title = 'Ozarks Concrete Coatings free quote form';
  form.src = quoteLink.href;
  quoteLink.after(form);
  quoteLink.textContent = 'Open form in a new tab';
  quoteLink.target = '_blank';
  quoteLink.rel = 'noopener';
}

function loadCalculator() {
  if (calculatorLoading) return;
  const stylesheet = document.createElement('link');
  stylesheet.rel = 'stylesheet';
  stylesheet.href = '/quote-calculator.css';
  stylesheet.addEventListener('load', () => {
    import('/quote-calculator.js').catch(() => { calculatorLoading = false; });
  }, {once: true});
  stylesheet.addEventListener('error', () => { calculatorLoading = false; }, {once: true});
  document.head.append(stylesheet);
  calculatorLoading = true;
}

document.addEventListener('click', event => {
  if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
  const link = event.target.closest('a');
  if (!link) return;
  const href = link.getAttribute('href');
  if (href === '#quote-form' && !form) openQuote();
  if (href === '#calcSection') loadCalculator();
});

quoteLink.addEventListener('click', event => {
  if (form || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
  event.preventDefault();
  openQuote();
  form.focus();
});

if (location.hash === '#calcSection') loadCalculator();
for (const year of document.querySelectorAll('.cur-yr')) year.textContent = new Date().getFullYear();
