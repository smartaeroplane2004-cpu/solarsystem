import { button, element, shuffle } from './mission-dom.mjs';

const rules = {
    decoder: ['Identify three planets from their probe telemetry.', 75],
    lineup: ['Sort three sets of planets in ascending order. Drag a planet or use the Move up and Move down buttons.', 120],
    equipment: ['Select the two pieces of equipment that meet each mission’s stated goals.', 90],
    choice: ['Answer three questions covering your mission skills.', 90],
};

function roundsFor(data) {
    const { game, planets, rounds } = data;
    const entries = Object.entries(planets);
    if (game === 'decoder') {
        return shuffle(entries).slice(0, 3).map(([answer, facts]) => ({
            prompt: 'Which planet sent this signal?',
            telemetry: [
                ['Mean temperature', `${facts[3]} °C`], ['Reference gravity', `${facts[0]} m/s²`],
                ['Atmosphere', facts[6]], ['Solar day', `${facts[5]} hours`],
            ],
            options: shuffle([answer, ...shuffle(entries.filter(([name]) => name !== answer)).slice(0, 3).map(([name]) => name)]),
            solution: [answer],
        }));
    }
    if (game === 'lineup') {
        return shuffle([['diameter', 1], ['distance from the Sun', 2], ['mean temperature', 3], ['orbital period', 4]])
            .slice(0, 3).map(([metric, index]) => {
                const selected = shuffle(entries).slice(0, 4);
                const solution = [...selected].sort((a, b) => a[1][index] - b[1][index]).map(([name]) => name);
                const options = selected.map(([name]) => name);
                if (options.every((name, position) => name === solution[position])) options.push(options.shift());
                return { prompt: `Order by ${metric}, lowest first.`, options, solution };
            });
    }
    if (game === 'equipment') {
        return shuffle(rounds).slice(0, 3).map(([prompt, solution]) => ({
            prompt, options: shuffle(data.lab_items.map(([name]) => name)), solution,
        }));
    }
    return shuffle(rounds).slice(0, 3).map(([prompt, options, answer, explanation]) => ({
        prompt, options: shuffle(options), solution: [options[answer]], explanation,
    }));
}

function sortControls(host, order, changed) {
    const list = element('ol', null, { class: 'lineup-list' });
    let dragged = null;
    function move(from, to) {
        if (from == null || to < 0 || to >= order.length || from === to) return;
        const [name] = order.splice(from, 1);
        order.splice(to, 0, name);
        render();
        list.children[to].querySelector('button:not(:disabled)')?.focus();
        changed(`${name} moved to position ${to + 1}.`);
    }
    function render() {
        list.replaceChildren();
        for (const [index, name] of order.entries()) {
            const row = element('li', null, { draggable: 'true' });
            const up = button('↑', () => move(index, index - 1));
            up.setAttribute('aria-label', `Move ${name} up`);
            up.disabled = index === 0;
            const down = button('↓', () => move(index, index + 1));
            down.setAttribute('aria-label', `Move ${name} down`);
            down.disabled = index === order.length - 1;
            row.append(element('span', name), up, down);
            row.addEventListener('dragstart', event => {
                dragged = index;
                event.dataTransfer.setData('text/plain', name);
                event.dataTransfer.effectAllowed = 'move';
            });
            row.addEventListener('dragover', event => event.preventDefault());
            row.addEventListener('drop', event => {
                event.preventDefault();
                move(dragged, index);
                dragged = null;
            });
            row.addEventListener('dragend', () => { dragged = null; });
            list.append(row);
        }
    }
    render();
    host.append(list);
}

function chooseControls(host, options, multiple) {
    const inputs = [];
    const choices = element('div', null, { class: 'game-choices' });
    for (const option of options) {
        const label = element('label', option);
        const input = element('input', null, { type: multiple ? 'checkbox' : 'radio', name: 'game-choice', value: option });
        label.prepend(input);
        choices.append(label);
        inputs.push(input);
    }
    host.append(choices);
    return () => inputs.filter(input => input.checked).map(input => input.value);
}

export function mountGame(host, data, best, onFinish) {
    const [instruction, seconds] = rules[data.game];
    const timed = element('input', null, { type: 'checkbox', checked: '' });
    const timerChoice = element('label', ' Use countdown', { class: 'game-timer-choice' });
    timerChoice.prepend(timed);
    const scoreboard = element('p', `Best score: ${best} / 300`, { class: 'game-score' });
    const timer = element('p', '', { role: 'timer', class: 'game-timer' });
    const announcement = element('p', '', { role: 'status', class: 'game-announcement' });
    const play = element('div', null, { class: 'game-round' });
    const start = button('Start challenge', begin, 'mission-button');
    let interval;
    let rounds;
    let current;
    let correct;
    let deadline;
    let bestScore = best;

    function stop() {
        clearInterval(interval);
        interval = null;
    }

    function finish(reason) {
        stop();
        deadline = null;
        timer.textContent = '';
        play.replaceChildren(element('p', reason));
        start.hidden = false;
        start.textContent = 'Play again';
        timerChoice.hidden = false;
        const score = correct * 100;
        bestScore = Math.max(bestScore, score);
        scoreboard.textContent = `Best score: ${bestScore} / 300`;
        onFinish({ score, passed: correct >= 2, reason });
    }

    function tick() {
        const remaining = Math.max(0, Math.ceil((deadline - Date.now()) / 1000));
        timer.textContent = `${remaining}s remaining`;
        if (!remaining) finish(data.game === 'decoder' ? 'The signal faded.' : 'Time expired.');
    }

    function begin() {
        rounds = roundsFor(data);
        current = 0;
        correct = 0;
        start.hidden = true;
        timerChoice.hidden = true;
        announcement.textContent = '';
        deadline = timed.checked ? Date.now() + seconds * 1000 : null;
        if (deadline) {
            tick();
            interval = setInterval(tick, 250);
        } else {
            timer.textContent = 'Untimed';
        }
        showRound();
    }

    function showRound() {
        const round = rounds[current];
        const sorting = data.game === 'lineup';
        const multiple = data.game === 'equipment';
        const heading = element('h4', `Round ${current + 1} of ${rounds.length} · Score ${correct * 100}`, { tabindex: '-1' });
        const form = element('form');
        form.append(element('p', round.prompt));
        if (round.telemetry) {
            const telemetry = element('dl', null, { class: 'game-telemetry' });
            for (const [label, value] of round.telemetry) {
                const item = element('div');
                item.append(element('dt', label), element('dd', value));
                telemetry.append(item);
            }
            form.append(telemetry);
        }
        const order = [...round.options];
        if (sorting) sortControls(form, order, message => { announcement.textContent = message; });
        const selected = sorting ? () => order : chooseControls(form, round.options, multiple);
        const submit = element('button', 'Submit answer', { type: 'submit', class: 'mission-button' });
        form.append(submit);
        form.addEventListener('submit', event => {
            event.preventDefault();
            if (deadline && Date.now() >= deadline) {
                tick();
                return;
            }
            const answer = selected();
            if (!sorting && answer.length !== round.solution.length) {
                announcement.textContent = multiple ? 'Select exactly two items.' : 'Select one answer.';
                return;
            }
            const matches = sorting
                ? answer.every((name, index) => name === round.solution[index])
                : round.solution.every(name => answer.includes(name));
            if (matches) correct++;
            const detail = round.explanation || `Correct response: ${round.solution.join(sorting ? ' → ' : ', ')}.`;
            announcement.textContent = `${matches ? 'Correct.' : 'That response did not match.'} ${detail}`;
            current++;
            if (current === rounds.length) finish('Round complete.');
            else showRound();
        });
        play.replaceChildren(heading, form);
        heading.focus();
    }

    host.replaceChildren(element('p', `${instruction} Score at least 200 / 300 to earn the badge.`),
        scoreboard, timerChoice, start, timer, play, announcement);
    return stop;
}
