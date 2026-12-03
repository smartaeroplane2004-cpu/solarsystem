import { button, element } from './mission-dom.mjs';

function select(label, items) {
    const wrapper = element('label', label, { class: 'mission-control' });
    const input = element('select');
    for (const item of items) input.append(element('option', item));
    wrapper.append(input);
    return [wrapper, input];
}

function range(label, min, max, start) {
    const wrapper = element('label', label, { class: 'mission-control' });
    const input = element('input', null, { type: 'range', min, max, value: start });
    wrapper.append(input);
    return [wrapper, input];
}

function gravity(host, planets, complete) {
    const [planetLabel, planet] = select('Destination', Object.keys(planets));
    planet.value = 'Earth';
    const [massLabel, mass] = range('Lander mass (kg)', 10, 150, 60);
    const output = element('output', null, { class: 'lab-output' });
    const update = () => {
        const acceleration = planets[planet.value][0];
        output.textContent = `${mass.value} kg × ${acceleration} m/s² = ${(mass.value * acceleration).toFixed(1)} N on ${planet.value}`;
    };
    update();
    for (const input of [planet, mass]) input.addEventListener('input', () => {
        update();
        complete();
    });
    host.append(element('p', 'Adjust the mass or select a destination. Compare the weight of the same lander on two worlds.'), planetLabel, massLabel, output,
        element('p', 'For giant planets, the reference gravity is measured near the visible cloud level.'));
}

function comparison(host, planets, complete) {
    const names = Object.keys(planets);
    const [destination, planet] = range('Planet, ordered by distance from the Sun', 0, names.length - 1, 2);
    const [metricLabel, metric] = select('Compare against Earth', ['Diameter', 'Distance from the Sun', 'Orbital period']);
    const output = element('output', null, { class: 'lab-output' });
    const chart = ['Earth', 'Selected planet'].map(name => {
        const meter = element('progress', null, { max: 100, 'aria-label': name });
        return [element('label', name, { class: 'mission-control' }), meter];
    });
    const update = () => {
        const name = names[Number(planet.value)];
        const column = [1, 2, 4][metric.selectedIndex];
        const units = ['km', 'million km', 'Earth days'][metric.selectedIndex];
        const current = planets[name][column];
        const reference = planets.Earth[column];
        const max = Math.max(current, reference);
        output.textContent = `${name}: ${current.toLocaleString()} ${units} · Earth: ${reference.toLocaleString()} ${units}`;
        planet.setAttribute('aria-valuetext', name);
        chart[0][1].value = reference / max * 100;
        chart[1][1].value = current / max * 100;
    };
    for (const [label, meter] of chart) label.append(meter);
    update();
    for (const input of [planet, metric]) input.addEventListener('input', () => {
        update();
        complete();
    });
    host.append(element('p', 'Move along the Solar System and look for a planet that is smaller than Earth but farther from the Sun.'),
        destination, metricLabel, output, ...chart.map(([label]) => label));
}

function expansion(host, complete) {
    const [aLabel, a] = range('Outside factor a', -5, 5, 2);
    const [bLabel, b] = range('Constant b', -5, 5, 3);
    const output = element('output', null, { class: 'lab-output' });
    const update = () => {
        const product = Number(a.value) * Number(b.value);
        const signed = value => value < 0 ? `− ${Math.abs(value)}` : `+ ${value}`;
        output.textContent = `${a.value}(x ${signed(Number(b.value))}) = ${a.value} × x ${signed(product)}`;
    };
    update();
    for (const input of [a, b]) input.addEventListener('input', () => {
        update();
        complete();
    });
    host.append(element('p', 'Adjust the factors in a(x + b). Watch how a changes the x term and multiplies the constant. Try making one factor negative.'),
        aLabel, bLabel, output);
}

function segments(host, data, complete) {
    const output = element('p', 'Choose an item to inspect it.', { class: 'lab-output', 'aria-live': 'polite' });
    const controls = element('div', null, { class: 'mission-options' });
    const visited = new Set();
    const choices = [];
    for (const [title, detail] of data.lab_items) {
        const choice = button(title, () => {
            for (const peer of choices) peer.setAttribute('aria-pressed', String(peer === choice));
            output.textContent = detail;
            visited.add(title);
            if (visited.size >= 2) complete();
        });
        choice.setAttribute('aria-pressed', 'false');
        choices.push(choice);
        controls.append(choice);
    }
    host.append(element('p', 'Inspect at least two items and compare the jobs they do.'), controls, output);
}

export function mountLab(host, data, complete) {
    const labs = {
        gravity: () => gravity(host, data.planets, complete),
        comparison: () => comparison(host, data.planets, complete),
        expansion: () => expansion(host, complete),
        segments: () => segments(host, data, complete),
        equipment: () => segments(host, data, complete),
    };
    labs[data.lab]();
}
