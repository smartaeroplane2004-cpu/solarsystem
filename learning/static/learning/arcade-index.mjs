import { readTopic } from './arcade-storage.mjs';

function refresh() {
    for (const card of document.querySelectorAll('[data-arcade-topic]')) {
        const { steps, stars, best } = readTopic(card.dataset.arcadeTopic);
        const progress = stars ? `${stars} of 3 stars · Best ${best}`
            : ['Ready to start', '1 of 3 steps complete', '2 of 3 steps complete', 'Arcade unlocked'][steps];
        card.querySelector('[data-arcade-status]').textContent = progress;
    }
}

refresh();
window.addEventListener('storage', refresh);
window.addEventListener('pageshow', refresh);
