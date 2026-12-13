
import { $, toast } from './utils.js';

let retryAction = null;

export function errorMessage(message, retry, label = 'Retry') {
  $('error-text').textContent = message;
  $('error').hidden = false;

  retryAction = retry || null;

  $('retry').hidden = !retryAction;
  $('retry').textContent = label;
}

export function clearError() {
  $('error').hidden = true;
  retryAction = null;
}

export function connection(online, text) {
  $('status-dot').className = `dot ${online ? 'online' : 'offline'}`;
  $('status-text').textContent = text;
}

export function resizeInput() {
  const input = $('input');

  input.style.height = 'auto';
  input.style.height =
    Math.min(160, input.scrollHeight) + 'px';
}

export function closeSidebar() {
  if (matchMedia('(max-width:720px)').matches) {
    $('sidebar').classList.remove('mobile-open');
    $('sidebar').inert = true;
    $('backdrop').hidden = true;

    $('sidebar-toggle').setAttribute(
      'aria-expanded',
      'false'
    );
  }
}

export function initUI() {
  const media = matchMedia('(max-width:720px)');

  function sync() {
    if (media.matches) {
      closeSidebar();
    } else {
      $('sidebar').classList.remove('mobile-open');
      $('backdrop').hidden = true;

      const collapsed =
        $('sidebar').classList.contains('collapsed');

      $('sidebar').inert = collapsed;

      $('sidebar-toggle').setAttribute(
        'aria-expanded',
        String(!collapsed)
      );
    }
  }

  media.addEventListener('change', sync);
  sync();

  $('sidebar-toggle').onclick = () => {
    const sidebar = $('sidebar');

    if (media.matches) {
      const open =
        sidebar.classList.toggle('mobile-open');

      sidebar.inert = !open;
      $('backdrop').hidden = !open;

      $('sidebar-toggle').setAttribute(
        'aria-expanded',
        String(open)
      );
    } else {
      const closed =
        sidebar.classList.toggle('collapsed');

      sidebar.inert = closed;

      $('sidebar-toggle').setAttribute(
        'aria-expanded',
        String(!closed)
      );
    }
  };

  $('backdrop').onclick = closeSidebar;

  document.addEventListener('keydown', e => {
    if (e.key === 'Escape') closeSidebar();
  });

  $('dismiss-error').onclick = clearError;

  $('retry').onclick = () => {
    const action = retryAction;
    clearError();
    action?.();
  };

  for (const b of document.querySelectorAll('[data-prompt]')) {
    b.onclick = () => {
      if ($('input').disabled) {
        toast('Complete the current request or delivery check first.');
        return;
      }

      $('input').value = b.dataset.prompt;
      $('input').dispatchEvent(new Event('input'));
      $('input').focus();
    };
  }
}
