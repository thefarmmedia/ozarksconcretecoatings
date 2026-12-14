// Reflect the existing menu and FAQ controllers without replacing their click handlers.
const menu = document.getElementById('mmenu');
const toggle = document.getElementById('hbtn');
if (menu && toggle) {
  const sync = () => toggle.setAttribute('aria-expanded', String(menu.classList.contains('open')));
  new MutationObserver(sync).observe(menu, { attributes: true, attributeFilter: ['class'] });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && menu.classList.contains('open')) {
      menu.classList.remove('open');
      toggle.focus();
    }
  });
}
document.querySelectorAll('.fi > div.fq, [onclick^="toggleFaq"], .pg-item[onclick]').forEach(item => {
  item.setAttribute('role', 'button');
  item.tabIndex = 0;
  if (item.matches('[onclick^="toggleFaq"]')) {
    const answer = item.nextElementSibling;
    const state = () => item.setAttribute('aria-expanded', String(parseFloat(answer.style.maxHeight) > 0));
    new MutationObserver(state).observe(answer, { attributes: true, attributeFilter: ['style'] });
    state();
  }
  if (item.matches('.fq')) {
    const sync = () => item.setAttribute('aria-expanded', String(item.parentElement.classList.contains('open')));
    new MutationObserver(sync).observe(item.parentElement, { attributes: true, attributeFilter: ['class'] });
    sync();
  }
  item.addEventListener('keydown', event => {
    if (event.key === 'Enter' || event.key === ' ') {
      event.preventDefault();
      item.click();
    }
  });
});
