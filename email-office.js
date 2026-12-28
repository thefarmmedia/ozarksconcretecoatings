// Keep the recipient out of static links and assemble it only on activation.
document.addEventListener('click', function (event) {
  if (!event.target.closest('button[data-email-office]')) return;
  const recipient = ['Ozarks', 'Concrete', 'Coatings'].join('');
  window.location.href = 'mailto:' + recipient + '@' + ['gmail', 'com'].join('.');
});
