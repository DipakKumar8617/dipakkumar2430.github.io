
(() => {
  const reducedMotion = window.matchMedia?.('(prefers-reduced-motion: reduce)')?.matches ?? false;
  const experience = document.querySelector('#rq-immersive-experience');
  const stage = experience?.querySelector('.rq-journey-stage');
  const scenes = stage ? Array.from(stage.querySelectorAll('.rq-journey-image')) : [];
  const kicker = stage?.querySelector('.rq-journey-kicker');
  const heading = stage?.querySelector('.rq-experience-copy h1');
  const description = stage?.querySelector('.rq-experience-copy p');
  const counter = stage?.querySelector('.rq-scene-count');
  const progress = stage?.querySelector('.rq-journey-progress span');

  const sceneCopy = [
    ['01 ? THE ARRIVAL', 'Come home<br>to something<br><em>extraordinary.</em>', 'Architecture that welcomes you before you even step inside.'],
    ['02 ? THE WELCOME', 'A warmer kind<br>of <em>welcome.</em>', 'A considered arrival. A quiet sense of belonging. Every detail in its place.'],
    ['03 ? THE ASCENT', 'A little closer<br>to <em>your world.</em>', 'A private transition from the everyday to somewhere entirely yours.'],
    ['04 ? THE FEELING', 'Room to live<br><em>beautifully.</em>', 'Light, proportion and comfort ? the details that make a place yours.'],
    ['05 ? YOUR SANCTUARY', 'A quieter kind<br>of <em>luxury.</em>', 'A private retreat, designed around rest, warmth and the little rituals of home.'],
    ['06 ? THE HORIZON', 'Your life.<br>Your horizon.<br><em>Your place.</em>', 'Step onto the balcony and let the world slow down.']
  ];

  function updateSceneCopy(index) {
    const item = sceneCopy[index];
    if (!item) return;

    if (kicker) kicker.textContent = item[0];
    if (heading) heading.innerHTML = item[1];
    if (description) description.textContent = item[2];

    if (counter) {
      counter.innerHTML = `${String(index + 1).padStart(2, '0')} <i>/</i> ${String(scenes.length).padStart(2, '0')}`;
    }
  }

  function showStaticExperience() {
    if (!stage || !experience) return;

    experience.classList.add('rq-static');

    scenes.forEach((scene, index) => {
      scene.style.opacity = index === 0 ? '1' : '0';
      scene.style.visibility = index === 0 ? 'visible' : 'hidden';
      scene.style.clipPath = 'none';
      scene.style.transform = 'none';
    });

    updateSceneCopy(0);
  }

  // The Three.js drone engine owns the immersive stage now.
  // Keep the original scene copy available as a graceful fallback.
  if (stage) {
    updateSceneCopy(0);
    stage.dataset.activeScene = "0";
  }

  // Reveal supporting content as it enters the viewport.
  document.querySelectorAll(
    '.rq-content-wrap .role-card, .rq-content-wrap .listing-card, .rq-content-wrap #roles .section-head, .rq-content-wrap #listings .section-head'
  ).forEach(el => {
    if (reducedMotion || !('IntersectionObserver' in window)) {
      el.classList.add('rq-visible');
      return;
    }

    const observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('rq-visible');
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12 });

    observer.observe(el);
  });

  // Mobile navigation.
  const menu = document.querySelector('.rq-menu-toggle');
  const nav = document.querySelector('.rq-nav-links');

  if (menu && nav) {
    menu.addEventListener('click', () => {
      const open = nav.classList.toggle('rq-nav-open');
      menu.setAttribute('aria-expanded', String(open));
    });

    nav.querySelectorAll('a').forEach(link => {
      link.addEventListener('click', () => {
        nav.classList.remove('rq-nav-open');
        menu.setAttribute('aria-expanded', 'false');
      });
    });
  }

  // Preserve authenticated Dashboard / Logout navigation.
  const loginLink = document.querySelector('.rq-login-link');
  const registerLink = document.querySelector('.rq-register-link');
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
      registerLink.textContent = 'Dashboard';
      registerLink.href = '/dashboard';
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
