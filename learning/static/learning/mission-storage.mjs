const prefix = 'study-hub.mission.v1.';
const memory = new Map();

export function progressFor(slug) {
    let saved = memory.get(slug);
    if (!saved) {
        try {
            saved = JSON.parse(localStorage.getItem(prefix + slug));
        } catch {
            // Continue for the current page when browser storage is unavailable.
        }
    }
    return {
        completed: Number.isInteger(saved?.completed) ? Math.min(4, Math.max(0, saved.completed)) : 0,
        best: Number.isInteger(saved?.best) ? Math.max(0, saved.best) : 0,
    };
}

export function saveProgress(slug, change) {
    const current = progressFor(slug);
    const next = {
        completed: Math.max(current.completed, change.completed ?? 0),
        best: Math.max(current.best, change.best ?? 0),
    };
    try {
        localStorage.setItem(prefix + slug, JSON.stringify(next));
        memory.delete(slug);
    } catch {
        memory.set(slug, next);
    }
    document.dispatchEvent(new CustomEvent('study-progress', { detail: {
        key: 'mission:' + slug, values: [change.completed ?? 0, 0],
    } }));
    return next;
}
