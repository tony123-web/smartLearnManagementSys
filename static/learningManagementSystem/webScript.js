/**
 * LearnSmart LMS - Complete Frontend JavaScript
 * Handles: Theme toggle, mobile menu, animations, tabs, search/filter UI, scroll effects
 * NO backend calls, form submissions, or recommendation logic
 */

document.addEventListener('DOMContentLoaded', function() {

    // ============================================================================
    // 1. DARK/LIGHT THEME TOGGLE (Fixed & Optimized)
    // ============================================================================
    const themeToggle = document.getElementById('themeToggle');
    const htmlElement = document.documentElement;
    const prefersDark = window.matchMedia('(prefers-color-scheme: dark)');

    function applyTheme(isDark) {
        if (isDark) {
            htmlElement.classList.remove('light');
            themeToggle.innerHTML = '<i class="fas fa-moon"></i>';
            localStorage.setItem('lms-theme', 'dark');
        } else {
            htmlElement.classList.add('light');
            themeToggle.innerHTML = '<i class="fas fa-sun"></i>';
            localStorage.setItem('lms-theme', 'light');
        }
    }

    function initializeTheme() {
        const savedTheme = localStorage.getItem('lms-theme');
        const useDark = savedTheme === 'dark' || (!savedTheme && prefersDark.matches);
        applyTheme(useDark);
    }

    themeToggle?.addEventListener('click', () => {
        const isCurrentlyDark = localStorage.getItem('lms-theme') === 'dark';
        applyTheme(!isCurrentlyDark);
    });

    // System theme change listener
    prefersDark.addEventListener('change', (e) => {
        if (!localStorage.getItem('lms-theme')) {
            applyTheme(e.matches);
        }
    });

    initializeTheme();

    // ============================================================================
    // 2. MOBILE MENU FUNCTIONALITY
    // ============================================================================
    const menuToggle = document.getElementById('menuToggle');
    const navMenu = document.getElementById('navMenu');

    function toggleMobileMenu() {
        navMenu?.classList.toggle('active');
    }

    menuToggle?.addEventListener('click', toggleMobileMenu);

    // Close mobile menu when clicking nav links
    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', () => {
            if (window.innerWidth <= 768) {
                navMenu.classList.remove('active');
            }
        });
    });

    // ============================================================================
    // 3. SMOOTH SCROLLING & NAV HIGHLIGHTING
    // ============================================================================
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });

    // Active nav link highlighting
    function updateActiveNav() {
        const sections = document.querySelectorAll('section[id]');
        const navLinks = document.querySelectorAll('.nav-link');

        let current = '';
        sections.forEach(section => {
            const sectionTop = section.offsetTop;
            if (window.scrollY >= sectionTop - 200) {
                current = section.getAttribute('id');
            }
        });

        navLinks.forEach(link => {
            link.classList.remove('active');
            if (link.getAttribute('href') === `#${current}` ||
                link.textContent.trim().toLowerCase() === current) {
                link.classList.add('active');
            }
        });
    }

    window.addEventListener('scroll', updateActiveNav);

    // ============================================================================
    // 4. PROGRESS CIRCLE ANIMATIONS
    // ============================================================================
    function animateProgressCircles() {
        document.querySelectorAll('.progress-circle').forEach(circle => {
            const progress = parseFloat(circle.dataset.progress) || 0;
            const angle = (progress / 100) * 360;

            // Animate with CSS custom properties for smooth transition
            circle.style.setProperty('--progress-angle', `${angle}deg`);
        });
    }

    // Trigger animation on scroll into view
    const observerOptions = {
        threshold: 0.5,
        rootMargin: '0px 0px -50px 0px'
    };

    const progressObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                animateProgressCircles();
                progressObserver.unobserve(entry.target);
            }
        });
    }, observerOptions);

    document.querySelectorAll('.progress-overview').forEach(el => {
        progressObserver.observe(el);
    });

    // ============================================================================
    // 5. TAB FUNCTIONALITY (Course Detail, Profile, etc.)
    // ============================================================================
    document.querySelectorAll('.tab').forEach(tab => {
        tab.addEventListener('click', function() {
            const targetTab = this.dataset.tab;

            // Remove active classes
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));

            // Add active classes
            this.classList.add('active');
            const targetContent = document.getElementById(targetTab);
            if (targetContent) {
                targetContent.classList.add('active');
            }
        });
    });

    // ============================================================================
    // 6. SEARCH & FILTER UI (Client-side visual feedback only)
    // ============================================================================
    const searchInput = document.getElementById('courseSearch');
    const categoryFilter = document.getElementById('categoryFilter');
    const difficultyFilter = document.getElementById('difficultyFilter');

    function handleSearchInput() {
        const term = searchInput?.value.toLowerCase();
        // Visual feedback - highlight search box
        searchInput.parentElement.classList.toggle('searching', !!term);
    }

    searchInput?.addEventListener('input', handleSearchInput);

    [categoryFilter, difficultyFilter].forEach(filter => {
        if (filter) {
            filter.addEventListener('change', function() {
                this.style.transform = 'scale(1.02)';
                setTimeout(() => {
                    this.style.transform = 'scale(1)';
                }, 150);
            });
        }
    });

    // ============================================================================
    // 7. AVATAR UPLOAD PREVIEW (Client-side only)
    // ============================================================================
    const avatarInput = document.getElementById('avatarInput');
    const profileAvatar = document.getElementById('profileAvatar');
    const avatarEdit = document.getElementById('avatarEdit');

    function setupAvatarPreview() {
        if (avatarInput && profileAvatar) {
            avatarInput.addEventListener('change', function(e) {
                const file = e.target.files[0];
                if (file && file.type.startsWith('image/')) {
                    const reader = new FileReader();
                    reader.onload = function(e) {
                        profileAvatar.src = e.target.result;
                        profileAvatar.classList.add('avatar-uploaded');
                    };
                    reader.readAsDataURL(file);
                }
            });
        }

        avatarEdit?.addEventListener('click', () => {
            avatarInput?.click();
        });
    }

    setupAvatarPreview();

    // ============================================================================
    // 8. NOTIFICATION BELL INTERACTIONS
    // ============================================================================
    const notificationBell = document.getElementById('notificationBell');

    notificationBell?.addEventListener('click', function() {
        this.classList.add('notified');
        const badge = this.querySelector('.notification-badge');
        if (badge) {
            badge.style.transform = 'scale(0)';
            setTimeout(() => {
                badge.style.transform = 'scale(1)';
            }, 200);
        }
    });

    // ============================================================================
    // 9. SCROLL ANIMATIONS & PARALLAX EFFECTS
    // ============================================================================
    function handleScrollAnimations() {
        const scrolled = window.pageYOffset;
        const navbar = document.querySelector('.navbar');

        // Navbar background opacity
        const opacity = Math.min(0.95, 0.8 + (scrolled * 0.0005));
        if (navbar) {
            navbar.style.background = `rgba(26, 26, 46, ${opacity})`;
        }

        // Hero floating elements
        document.querySelectorAll('.floating-card').forEach(card => {
            const speed = 0.5;
            card.style.transform = `translateY(${scrolled * speed}px)`;
        });
    }

    window.addEventListener('scroll', handleScrollAnimations);

    // ============================================================================
    // 10. COUNTER ANIMATIONS (Stats numbers)
    // ============================================================================
    function animateCounters() {
        document.querySelectorAll('.stat-number').forEach(counter => {
            const target = parseInt(counter.textContent.replace(/[^\d]/g, ''));
            const count = +counter.getAttribute('data-target') || target;
            const increment = count / 100;
            let current = 0;

            const timer = setInterval(() => {
                current += increment;
                if (current >= count) {
                    counter.textContent = counter.textContent.includes('K') ?
                        (count / 1000).toFixed(1) + 'K' : count.toLocaleString();
                    clearInterval(timer);
                } else {
                    counter.textContent = Math.floor(current).toLocaleString();
                }
            }, 20);
        });
    }

    const statsObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                animateCounters();
                statsObserver.unobserve(entry.target);
            }
        });
    });

    document.querySelectorAll('.hero-stats').forEach(el => {
        statsObserver.observe(el);
    });

    // ============================================================================
    // 11. TOOLTIP & HOVER EFFECTS
    // ============================================================================
    document.querySelectorAll('[title]').forEach(el => {
        el.addEventListener('mouseenter', function() {
            const tooltip = document.createElement('div');
            tooltip.className = 'tooltip';
            tooltip.textContent = this.title;
            this.title = '';
            document.body.appendChild(tooltip);

            const rect = this.getBoundingClientRect();
            tooltip.style.left = rect.left + 'px';
            tooltip.style.top = (rect.bottom + 5) + 'px';

            this._tooltip = tooltip;
        });

        el.addEventListener('mouseleave', function() {
            if (this._tooltip) {
                document.body.removeChild(this._tooltip);
                this._tooltip = null;
            }
        });
    });

    // ============================================================================
    // 12. KEYBOARD NAVIGATION
    // ============================================================================
    document.addEventListener('keydown', function(e) {
        // Escape closes mobile menu
        if (e.key === 'Escape') {
            navMenu.classList.remove('active');
        }

        // Ctrl+/ focuses search
        if (e.ctrlKey && e.key === '/') {
            e.preventDefault();
            searchInput?.focus();
        }
    });

    // ============================================================================
    // 13. PERFORMANCE OPTIMIZATIONS
    // ============================================================================
    // Debounce scroll events
    let ticking = false;
    function requestTick() {
        if (!ticking) {
            requestAnimationFrame(() => {
                handleScrollAnimations();
                ticking = false;
            });
            ticking = true;
        }
    }

    window.addEventListener('scroll', requestTick, { passive: true });

    // Resize observer for responsive recalculations
    let resizeTimer;
    window.addEventListener('resize', () => {
        clearTimeout(resizeTimer);
        resizeTimer = setTimeout(() => {
            if (window.innerWidth <= 768) {
                navMenu.classList.remove('active');
            }
        }, 250);
    });

    console.log('🎓 LearnSmart LMS JavaScript initialized successfully!');
});
// Quiz Timer & Progress
let quizTime = 900; // 15 minutes
const timerElement = document.getElementById('quizTimer');
if (timerElement) {
    const timerInterval = setInterval(() => {
        const minutes = Math.floor(quizTime / 60);
        const seconds = quizTime % 60;
        timerElement.textContent = `${minutes}:${seconds.toString().padStart(2, '0')}`;
        quizTime--;
        if (quizTime < 0) clearInterval(timerInterval);
    }, 1000);
}

// Activity Feed Filters
document.querySelectorAll('.filter-btn').forEach(btn => {
    btn.addEventListener('click', function() {
        document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
        this.classList.add('active');
    });
});

// Breadcrumb highlighting
document.querySelectorAll('.breadcrumb a').forEach(link => {
    link.addEventListener('mouseenter', () => link.style.color = 'var(--accent-primary)');
    link.addEventListener('mouseleave', () => link.style.color = 'var(--text-secondary)');
});
