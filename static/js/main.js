document.addEventListener('DOMContentLoaded', () => {

    /* ── Navbar scroll state (works for both landing and app navbars) ── */
    const navbar = document.getElementById('mainNavbar') || document.getElementById('appNavbar');

    if (navbar) {
        const onScroll = () => navbar.classList.toggle('scrolled', window.scrollY > 20);
        window.addEventListener('scroll', onScroll, { passive: true });
        onScroll();

        /* Smooth scroll for anchor links */
        navbar.querySelectorAll('a.nav-link[href^="#"]').forEach(link => {
            link.addEventListener('click', e => {
                const target = document.querySelector(link.getAttribute('href'));
                if (!target) return;
                e.preventDefault();
                const collapse = navbar.querySelector('.navbar-collapse.show');
                if (collapse) {
                    const bsCollapse = bootstrap.Collapse.getInstance(collapse);
                    if (bsCollapse) bsCollapse.hide();
                }
                target.scrollIntoView({ behavior: 'smooth', block: 'start' });
            });
        });

        /* Scroll spy for landing page */
        const sections = [];
        navbar.querySelectorAll('a.nav-link[href^="#"]').forEach(link => {
            const el = document.getElementById(link.getAttribute('href').substring(1));
            if (el) sections.push({ el, link });
        });
        if (sections.length) {
            const spy = () => {
                const y = window.scrollY + 120;
                let cur = sections[0];
                for (const s of sections) if (s.el.offsetTop <= y) cur = s;
                sections.forEach(s => s.link.classList.remove('active'));
                cur.link.classList.add('active');
            };
            window.addEventListener('scroll', spy, { passive: true });
            spy();
        }
    }

    /* ── Auto-dismiss toast alerts after 5s ── */
    document.querySelectorAll('.app-toast').forEach(toast => {
        setTimeout(() => {
            toast.style.transition = 'opacity .4s, transform .4s';
            toast.style.opacity = '0';
            toast.style.transform = 'translateX(40px)';
            setTimeout(() => toast.remove(), 400);
        }, 5000);
    });
});
