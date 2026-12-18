import { readTopic } from './arcade-storage.mjs';
import { progressFor } from './mission-storage.mjs';

const form = document.querySelector('[data-league-sync]');
const importButton = document.getElementById('league-import');

async function sendProgress(items) {
    const response = await fetch(form.dataset.leagueSync, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': form.elements.csrfmiddlewaretoken.value,
        },
        body: JSON.stringify(items),
        keepalive: true,
    });
    if (!response.ok) throw new Error('Could not sync progress.');
}

if (form) {
    document.addEventListener('study-progress', event => {
        const { key, values } = event.detail;
        sendProgress({ [key]: values }).catch(() => {
            // The browser copy stays available for a manual import.
        });
    });
}

if (form && importButton) {
    const keys = JSON.parse(document.getElementById('league-progress-keys').textContent);
    const status = document.getElementById('league-sync-status');
    importButton.hidden = false;
    importButton.addEventListener('click', async () => {
        importButton.disabled = true;
        status.textContent = 'Importing progress…';
        const items = {};
        for (const key of keys.topics) {
            const { steps, stars } = readTopic(key);
            if (steps || stars) items[key] = [steps, stars];
        }
        for (const slug of keys.missions) {
            const { completed } = progressFor(slug);
            if (completed) items['mission:' + slug] = [completed, 0];
        }
        try {
            await sendProgress(items);
            window.location.reload();
        } catch {
            status.textContent = 'Could not import progress. Try again.';
            importButton.disabled = false;
        }
    });
}
