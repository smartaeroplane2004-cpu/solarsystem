import { progressFor } from './mission-storage.mjs';

function renderBadges() {
    const badges = document.querySelector('[data-mission-badges]');
    badges.replaceChildren();
    for (const card of document.querySelectorAll('[data-mission-card]')) {
        const { completed, best } = progressFor(card.dataset.missionCard);
        card.querySelector('progress').value = completed;
        card.querySelector('[data-mission-status]').textContent =
            `${completed} of 4 stages complete${best ? ` · Best: ${best}` : ''}`;
        if (completed === 4) {
            const badge = document.createElement('li');
            badge.textContent = `✦ ${card.dataset.badge}`;
            badges.append(badge);
        }
    }
    document.querySelector('[data-badge-empty]').hidden = badges.children.length > 0;
}

renderBadges();
window.addEventListener('pageshow', renderBadges);
window.addEventListener('storage', renderBadges);
