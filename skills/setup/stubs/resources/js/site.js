// Mobile navigation drawer. The markup carries no `hidden` attribute: below lg the
// drawer is closed by a class and opened by data-open; from lg up the menu sits in
// the header bar itself, with or without JavaScript.
const header = document.getElementById('site-header');
const toggle = document.getElementById('nav-toggle');
const nav = document.getElementById('site-nav');

if (toggle && nav) {
    const setOpen = (open) => {
        toggle.setAttribute('aria-expanded', String(open));
        nav.toggleAttribute('data-open', open);
    };

    toggle.addEventListener('click', () => {
        setOpen(toggle.getAttribute('aria-expanded') !== 'true');
    });

    // Never leave the drawer state stranded when resizing up into the desktop layout.
    window.matchMedia('(min-width: 64rem)').addEventListener('change', (event) => {
        if (event.matches) {
            setOpen(false);
        }
    });
}

// Header that gets out of the way: hidden while scrolling down, back as soon as the
// visitor scrolls up. It always shows near the top, while the mobile menu is open,
// and when keyboard focus moves into it.
if (header) {
    const TOP = 80;      // px from the top where the header is always visible
    const JITTER = 6;    // ignore scroll moves smaller than this
    let lastY = window.scrollY;
    let queued = false;

    const show = () => header.removeAttribute('data-hidden');

    const update = () => {
        queued = false;
        const y = window.scrollY;
        const delta = y - lastY;

        if (y < TOP || nav?.hasAttribute('data-open') || header.contains(document.activeElement)) {
            show();
        } else if (Math.abs(delta) < JITTER) {
            return;
        } else if (delta > 0) {
            header.setAttribute('data-hidden', '');
        } else {
            show();
        }

        lastY = y;
    };

    window.addEventListener('scroll', () => {
        if (!queued) {
            queued = true;
            requestAnimationFrame(update);
        }
    }, { passive: true });

    header.addEventListener('focusin', show);
}

// Click-to-load YouTube. The thumbnail loads with the page; the player loads only after a click.
document.querySelectorAll('.video-embed').forEach((embed) => {
    const button = embed.querySelector('button');

    button?.addEventListener('click', () => {
        const id = embed.dataset.youtubeId;
        const frame = document.createElement('iframe');

        frame.src = `https://www.youtube-nocookie.com/embed/${id}?autoplay=1&rel=0`;
        frame.title = button.textContent.trim();
        frame.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; picture-in-picture';
        frame.allowFullscreen = true;
        frame.className = 'absolute inset-0 size-full';

        embed.replaceChildren(frame);
        frame.focus();
    });
});
