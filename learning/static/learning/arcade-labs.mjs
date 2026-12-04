import { button, element } from './mission-dom.mjs';

const control = (text, action) => button(text, action, 'arcade-secondary');

function fraction(host, complete) {
    const bar = element('div', null, { class: 'arcade-fraction', role: 'group', 'aria-label': 'Four equal parts' });
    const count = element('p', '0/4 shaded', { role: 'status', class: 'arcade-lab-output' });
    const shaded = new Set();
    for (let index = 0; index < 4; index++) {
        const piece = control('¼', () => {
            if (shaded.has(index)) shaded.delete(index);
            else shaded.add(index);
            piece.setAttribute('aria-pressed', String(shaded.has(index)));
            count.textContent = `${shaded.size}/4 shaded${shaded.size === 2 ? ' · You shaded half!' : ''}`;
            if (shaded.size === 2) complete();
        });
        piece.setAttribute('aria-label', `Shade quarter ${index + 1}`);
        piece.setAttribute('aria-pressed', 'false');
        bar.append(piece);
    }
    host.append(bar, count);
}

function counters(host, complete) {
    const tray = element('div', null, { class: 'arcade-tiles', 'aria-hidden': 'true' });
    const status = element('p', '', { role: 'status' });
    const controls = element('div', null, { class: 'arcade-step-actions' });
    let amount = 4;
    let reachedSeven = false;
    function render() {
        tray.replaceChildren(...Array.from({ length: amount }, () => element('span', '●')));
        if (amount === 7) reachedSeven = true;
        if (reachedSeven && amount === 4) complete();
        status.textContent = `${amount} counters. ${reachedSeven ? 'Now try returning to four.' : 'Try reaching seven.'}`;
        if (reachedSeven && amount === 4) status.textContent = '4 counters. You added three and took three away.';
    }
    for (const delta of [1, -1]) {
        controls.append(control(delta === 1 ? 'Add one' : 'Remove one', () => {
            amount = Math.max(0, Math.min(20, amount + delta));
            render();
        }));
    }
    render();
    host.append(controls, tray, status);
}

function array(host, groups, complete) {
    const tray = element('div', null, { class: 'arcade-tiles arcade-array', 'aria-hidden': 'true' });
    const controls = element('div', null, { class: 'arcade-step-actions' });
    const status = element('p', '', { role: 'status' });
    let width = 2;
    let height = 2;
    function render() {
        tray.style.setProperty('--columns', width);
        tray.replaceChildren(...Array.from({ length: width * height }, () => element('span', groups ? '●' : '■')));
        status.textContent = groups
            ? `${height} groups × ${width} counters = ${width * height} counters.`
            : `${width} columns × ${height} rows = ${width * height} square tiles.`;
        if (width === 4 && height === 3) complete();
        else status.textContent += groups ? ' Build three groups of four.' : ' Build a 4 by 3 rectangle.';
    }
    controls.append(
        control(groups ? 'Change group size' : 'Change width', () => { width = width % 6 + 1; render(); }),
        control(groups ? 'Change number of groups' : 'Change height', () => { height = height % 6 + 1; render(); }),
    );
    render();
    host.append(controls, tray, status);
}

function reveal(host, parts, complete) {
    const grid = element('div', null, { class: 'arcade-lab-parts' });
    const output = element('div', null, { class: 'arcade-lab-output', 'aria-live': 'polite' });
    const opened = new Set();
    for (const [index, [label, explanation]] of parts.entries()) {
        const tile = control(label, () => {
            if (opened.has(index)) return;
            opened.add(index);
            tile.setAttribute('aria-pressed', 'true');
            output.append(element('p', explanation));
            if (opened.size === parts.length) complete();
        });
        tile.setAttribute('aria-pressed', 'false');
        grid.append(tile);
    }
    host.append(grid, output);
}

export function renderLab(host, data, complete) {
    const [, instruction, parts] = data.lab;
    host.append(element('p', instruction));
    const interactive = {
        'mathematics:foundations-2': () => fraction(host, complete),
        'mathematics:foundations-4': () => array(host, false, complete),
        'mathematics:foundations-5': () => counters(host, complete),
        'mathematics:foundations-6': () => array(host, true, complete),
    };
    if (interactive[data.key]) interactive[data.key]();
    else reveal(host, parts, complete);
}
