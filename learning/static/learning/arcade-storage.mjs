const prefix = 'study-hub.arcade.v1.';
const memory = new Map();

export function readTopic(key) {
    let stored;
    try { stored = JSON.parse(localStorage.getItem(prefix + key)); } catch {}
    const record = memory.get(key) ?? stored;
    return {
        steps: Number.isInteger(record?.steps) ? Math.max(0, Math.min(3, record.steps)) : 0,
        best: Number.isInteger(record?.best) ? Math.max(0, record.best) : 0,
        stars: Number.isInteger(record?.stars) ? Math.max(0, Math.min(3, record.stars)) : 0,
    };
}

export function saveTopic(key, changes) {
    const previous = readTopic(key);
    const record = {
        steps: Math.max(previous.steps, changes.steps ?? 0),
        best: Math.max(previous.best, changes.best ?? 0),
        stars: Math.max(previous.stars, changes.stars ?? 0),
    };
    try {
        localStorage.setItem(prefix + key, JSON.stringify(record));
        memory.delete(key);
    } catch {
        memory.set(key, record);
    }
    document.dispatchEvent(new CustomEvent('study-progress', { detail: {
        key, values: [changes.steps ?? (changes.stars === undefined ? 0 : 3), changes.stars ?? 0],
    } }));
    return record;
}
