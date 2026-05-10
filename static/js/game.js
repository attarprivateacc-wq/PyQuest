// PyQuest Game JavaScript
document.addEventListener('DOMContentLoaded', () => {
    // Animate elements on scroll
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('visible');
            }
        });
    }, { threshold: 0.1 });

    document.querySelectorAll('.glass, .stat-card, .category-card, .instruction-card, .level-node').forEach(el => {
        el.style.opacity = '0';
        el.style.transform = 'translateY(20px)';
        el.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
        observer.observe(el);
    });

    // Add visible class styles
    const style = document.createElement('style');
    style.textContent = '.visible { opacity: 1 !important; transform: translateY(0) !important; }';
    document.head.appendChild(style);

    // Quiz option selection feedback
    document.querySelectorAll('.option-label').forEach(label => {
        label.addEventListener('click', () => {
            const name = label.querySelector('input').name;
            document.querySelectorAll(`input[name="${name}"]`).forEach(inp => {
                inp.closest('.option-label').classList.remove('selected');
            });
            label.classList.add('selected');
        });
    });

    // Particles effect for hero
    const heroParticles = document.querySelector('.hero-particles');
    if (heroParticles) {
        for (let i = 0; i < 30; i++) {
            const p = document.createElement('div');
            p.style.cssText = `
                position:absolute; width:${Math.random()*4+1}px; height:${Math.random()*4+1}px;
                background:rgba(0,255,136,${Math.random()*0.5+0.1}); border-radius:50%;
                left:${Math.random()*100}%; top:${Math.random()*100}%;
                animation: particleFloat ${Math.random()*3+2}s ease-in-out infinite alternate;
                animation-delay: ${Math.random()*2}s;
            `;
            heroParticles.appendChild(p);
        }
        const pStyle = document.createElement('style');
        pStyle.textContent = `
            .hero-particles { position:absolute; top:0; left:0; width:100%; height:100%; overflow:hidden; pointer-events:none; }
            @keyframes particleFloat { from{transform:translateY(0) translateX(0)} to{transform:translateY(-30px) translateX(10px)} }
        `;
        document.head.appendChild(pStyle);
    }

    // Progress bar animation on load
    document.querySelectorAll('.progress-fill').forEach(bar => {
        const width = bar.style.width;
        bar.style.width = '0';
        setTimeout(() => { bar.style.width = width; }, 300);
    });
});
