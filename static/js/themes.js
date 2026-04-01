/* ========================================
   Data Academy — Theme Switching Engine
   ======================================== */

(function () {
    'use strict';

    const THEMES = ['professional', 'playful', 'futuristic', 'warm'];
    const STORAGE_KEY = 'data-academy-theme';

    let matrixAnimId = null;
    let fireAnimId = null;

    /* --- Core theme setter --- */
    function setTheme(theme) {
        if (!THEMES.includes(theme)) theme = 'professional';
        document.documentElement.setAttribute('data-theme', theme);
        localStorage.setItem(STORAGE_KEY, theme);

        // Update switcher button active states
        document.querySelectorAll('.theme-btn').forEach(btn => {
            btn.classList.toggle('active', btn.dataset.theme === theme);
        });

        // Toggle futuristic blobs
        const blobs = document.querySelector('.futuristic-blobs');
        if (blobs) {
            blobs.style.display = theme === 'futuristic' ? 'block' : 'none';
        }

        // Warm micro-copy replacements
        applyWarmCopy(theme === 'warm');

        // Start/stop background canvases
        toggleMatrixCanvas(theme === 'professional');
        toggleFireCanvas(theme === 'warm');

        // Dispatch custom event
        window.dispatchEvent(new CustomEvent('themechange', { detail: { theme } }));
    }

    /* --- Warm micro-copy --- */
    function applyWarmCopy(isWarm) {
        document.querySelectorAll('.warm-copy').forEach(el => {
            el.style.display = isWarm ? 'inline' : 'none';
        });
        document.querySelectorAll('.default-copy').forEach(el => {
            el.style.display = isWarm ? 'none' : 'inline';
        });
    }

    /* ========================================
       Matrix / Data Rain (Professional theme)
       Subtle falling green characters
       ======================================== */
    function toggleMatrixCanvas(active) {
        const canvas = document.getElementById('matrix-canvas');
        if (!canvas) return;

        if (!active) {
            if (matrixAnimId) { cancelAnimationFrame(matrixAnimId); matrixAnimId = null; }
            return;
        }
        if (matrixAnimId) return; // already running

        const ctx = canvas.getContext('2d');
        canvas.width = window.innerWidth;
        canvas.height = window.innerHeight;

        const chars = '01アイウエオカキクケコ{}[]<>|/\\=+-*%$#@!?.,:;データ分析工学';
        const fontSize = 12;
        const columns = Math.floor(canvas.width / fontSize);
        const drops = new Array(columns).fill(0).map(() => Math.random() * -100);

        function drawMatrix() {
            ctx.fillStyle = 'rgba(12, 22, 14, 0.06)';
            ctx.fillRect(0, 0, canvas.width, canvas.height);

            ctx.fillStyle = 'rgba(34, 197, 94, 0.15)';
            ctx.font = fontSize + 'px monospace';

            for (let i = 0; i < drops.length; i++) {
                if (Math.random() > 0.97) { // sparse — only ~3% of columns active per frame
                    const char = chars[Math.floor(Math.random() * chars.length)];
                    const x = i * fontSize;
                    const y = drops[i] * fontSize;
                    ctx.fillText(char, x, y);
                }
                drops[i]++;
                if (drops[i] * fontSize > canvas.height && Math.random() > 0.98) {
                    drops[i] = 0;
                }
            }
            matrixAnimId = requestAnimationFrame(drawMatrix);
        }
        drawMatrix();

        // Handle resize
        window._matrixResize = () => {
            canvas.width = window.innerWidth;
            canvas.height = window.innerHeight;
        };
        window.addEventListener('resize', window._matrixResize);
    }

    /* ========================================
       Fire Particles (Warm theme)
       Subtle ember particles drifting upward
       ======================================== */
    function toggleFireCanvas(active) {
        const canvas = document.getElementById('fire-canvas');
        if (!canvas) return;

        if (!active) {
            if (fireAnimId) { cancelAnimationFrame(fireAnimId); fireAnimId = null; }
            const ctx = canvas.getContext('2d');
            if (ctx) ctx.clearRect(0, 0, canvas.width, canvas.height);
            return;
        }
        if (fireAnimId) return; // already running

        const ctx = canvas.getContext('2d');
        canvas.width = window.innerWidth;
        canvas.height = window.innerHeight;

        const particles = [];
        const maxParticles = 120;

        function spawnParticle() {
            const r = Math.random();
            let color;
            if (r > 0.6) color = 'rgba(234, 110, 50,';       // bright orange
            else if (r > 0.3) color = 'rgba(220, 80, 30,';    // deep ember
            else if (r > 0.1) color = 'rgba(255, 160, 60,';   // golden amber
            else color = 'rgba(255, 200, 80,';                 // hot yellow spark

            particles.push({
                x: Math.random() * canvas.width,
                y: canvas.height + 10,
                vx: (Math.random() - 0.5) * 0.6,
                vy: -(Math.random() * 1.5 + 0.4),
                size: Math.random() * 4 + 1.5,
                life: 1,
                decay: Math.random() * 0.004 + 0.0015,
                color: color,
            });
        }

        function drawFire() {
            ctx.clearRect(0, 0, canvas.width, canvas.height);

            // Spawn new particles more aggressively
            if (particles.length < maxParticles) {
                if (Math.random() > 0.3) spawnParticle();
                if (Math.random() > 0.6) spawnParticle();
            }

            for (let i = particles.length - 1; i >= 0; i--) {
                const p = particles[i];
                p.x += p.vx + Math.sin(p.y * 0.01) * 0.4;
                p.y += p.vy;
                p.life -= p.decay;

                if (p.life <= 0) {
                    particles.splice(i, 1);
                    continue;
                }

                const alpha = p.life * 0.55;
                ctx.beginPath();
                ctx.arc(p.x, p.y, p.size * p.life, 0, Math.PI * 2);
                ctx.fillStyle = p.color + alpha + ')';
                ctx.fill();

                // Larger glow halo
                ctx.beginPath();
                ctx.arc(p.x, p.y, p.size * p.life * 3, 0, Math.PI * 2);
                ctx.fillStyle = p.color + (alpha * 0.2) + ')';
                ctx.fill();
            }

            fireAnimId = requestAnimationFrame(drawFire);
        }
        drawFire();

        window._fireResize = () => {
            canvas.width = window.innerWidth;
            canvas.height = window.innerHeight;
        };
        window.addEventListener('resize', window._fireResize);
    }

    /* --- Confetti (playful theme) --- */
    function launchConfetti() {
        const currentTheme = document.documentElement.getAttribute('data-theme');
        if (currentTheme !== 'playful') return;

        const canvas = document.createElement('canvas');
        canvas.id = 'confetti-canvas';
        document.body.appendChild(canvas);
        const ctx = canvas.getContext('2d');
        canvas.width = window.innerWidth;
        canvas.height = window.innerHeight;

        const colors = ['#8b5cf6', '#34d399', '#fbbf24', '#fb7185', '#60a5fa', '#f472b6'];
        const particles = [];

        for (let i = 0; i < 80; i++) {
            particles.push({
                x: canvas.width / 2 + (Math.random() - 0.5) * 200,
                y: canvas.height / 2,
                vx: (Math.random() - 0.5) * 12,
                vy: (Math.random() - 1) * 14 - 4,
                color: colors[Math.floor(Math.random() * colors.length)],
                size: Math.random() * 6 + 3,
                rotation: Math.random() * 360,
                rotationSpeed: (Math.random() - 0.5) * 12,
                gravity: 0.25,
                opacity: 1,
            });
        }

        let frame = 0;
        function animate() {
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            let alive = false;
            particles.forEach(p => {
                p.x += p.vx;
                p.vy += p.gravity;
                p.y += p.vy;
                p.rotation += p.rotationSpeed;
                p.opacity -= 0.008;
                if (p.opacity <= 0) return;
                alive = true;

                ctx.save();
                ctx.translate(p.x, p.y);
                ctx.rotate((p.rotation * Math.PI) / 180);
                ctx.globalAlpha = p.opacity;
                ctx.fillStyle = p.color;
                ctx.fillRect(-p.size / 2, -p.size / 2, p.size, p.size * 0.6);
                ctx.restore();
            });
            frame++;
            if (alive && frame < 180) {
                requestAnimationFrame(animate);
            } else {
                canvas.remove();
            }
        }
        requestAnimationFrame(animate);
    }

    /* --- XP counter animation --- */
    function animateXpCounter(element, targetValue) {
        const start = parseInt(element.textContent) || 0;
        const diff = targetValue - start;
        if (diff === 0) return;

        const duration = 800;
        const startTime = performance.now();

        function tick(now) {
            const elapsed = now - startTime;
            const progress = Math.min(elapsed / duration, 1);
            const eased = 1 - Math.pow(1 - progress, 3);
            element.textContent = Math.round(start + diff * eased);

            if (progress < 1) {
                requestAnimationFrame(tick);
            } else {
                element.textContent = targetValue;
                element.classList.add('xp-pop');
                element.addEventListener('animationend', () => {
                    element.classList.remove('xp-pop');
                }, { once: true });
            }
        }
        requestAnimationFrame(tick);
    }

    /* --- Initialize on DOM ready --- */
    function init() {
        // Bind switcher buttons
        document.querySelectorAll('.theme-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                setTheme(btn.dataset.theme);
            });
        });

        // Mark active theme button
        const current = localStorage.getItem(STORAGE_KEY) || 'professional';
        document.querySelectorAll('.theme-btn').forEach(btn => {
            btn.classList.toggle('active', btn.dataset.theme === current);
        });

        // Warm copy on load
        applyWarmCopy(current === 'warm');

        // Start background canvases for current theme
        toggleMatrixCanvas(current === 'professional');
        toggleFireCanvas(current === 'warm');

        // XP counters — animate if playful
        if (current === 'playful') {
            document.querySelectorAll('.xp-counter').forEach(el => {
                const val = parseInt(el.textContent) || 0;
                el.textContent = '0';
                animateXpCounter(el, val);
            });
        }

        // Re-trigger stagger animations on theme change
        window.addEventListener('themechange', () => {
            document.querySelectorAll('.stagger-fade').forEach(el => {
                el.style.animation = 'none';
                el.offsetHeight;
                el.style.animation = '';
            });
        });
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }

    window.setTheme = setTheme;
    window.launchConfetti = launchConfetti;
    window.animateXpCounter = animateXpCounter;
})();
