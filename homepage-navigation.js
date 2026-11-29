(() => {
  const loginLink = document.querySelector('.rq-login-link');
  const registerLink = document.querySelector('.rq-register-link:not(.rq-dashboard-link)');
  const dashboardLink = document.querySelector('.rq-dashboard-link');
  const logoutButton = document.querySelector('.rq-logout-link');

  async function syncNavigationSession() {
    if (!loginLink || !registerLink || !logoutButton) return;

    try {
      const response = await fetch('/api/session', {
        credentials: 'same-origin'
      });

      if (!response.ok) return;

      const session = await response.json();
      if (!session.authenticated) return;

      loginLink.hidden = true;
      registerLink.hidden = true;
      if (dashboardLink) dashboardLink.hidden = false;
      logoutButton.hidden = false;
    } catch (error) {
      console.error('Session check failed:', error);
    }
  }

  logoutButton?.addEventListener('click', async () => {
    logoutButton.disabled = true;

    try {
      await fetch('/api/logout', {
        method: 'POST',
        credentials: 'same-origin'
      });
    } catch (error) {
      console.error('Logout request failed:', error);
    } finally {
      window.location.href = '/';
    }
  });

  syncNavigationSession();
})();
