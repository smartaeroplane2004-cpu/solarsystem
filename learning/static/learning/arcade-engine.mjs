import { button, element, shuffle } from './mission-dom.mjs';
import { drawScene, targetPosition } from './arcade-scenes.mjs';

const timing = { fishing: 15, hoops: 18, blaster: 13, race: 18, treasure: 20 };
const actions = { fishing: 'Cast at', hoops: 'Shoot at', blaster: 'Pop', race: 'Boost through', treasure: 'Open' };
const successes = { fishing: 'Great catch!', hoops: 'Swish!', blaster: 'Target popped!', race: 'Speed boost!', treasure: 'Gem found!' };

function toggleLabel(text, checked) {
    const label = element('label', text, { class: 'arcade-toggle' });
    const input = element('input', null, { type: 'checkbox' });
    input.checked = checked;
    label.prepend(input);
    return [label, input];
}

function confetti(host) {
    const layer = element('div', null, { class: 'arcade-confetti', 'aria-hidden': 'true' });
    for (let index = 0; index < 20; index++) {
        const star = element('span', index % 2 ? '✦' : '★');
        star.style.setProperty('--x', `${Math.cos(index * 2.4) * (60 + index * 7)}px`);
        star.style.setProperty('--y', `${Math.sin(index * 2.4) * (40 + index * 4)}px`);
        star.style.setProperty('--tint', ['#f5aa47', '#8757df', '#3dbaa8', '#e775a4'][index % 4]);
        layer.append(star);
    }
    host.append(layer);
}

export function mountArcade(host, data, progress, saveScore) {
    const mode = data.game;
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const [timerLabel, timed] = toggleLabel('Use countdown', true);
    const [soundLabel, muted] = toggleLabel('Mute sounds', true);
    const [motionLabel, motionOff] = toggleLabel('Keep answers still', still);
    const controls = element('div', null, { class: 'arcade-step-actions' });
    const stats = element('p', null, { class: 'arcade-score' });
    const clock = element('p', '', { role: 'timer', class: 'arcade-clock' });
    const prompt = element('h3', '', { class: 'arcade-game-prompt', tabindex: '-1' });
    const feedback = element('p', '', { role: 'status', class: 'arcade-feedback' });
    const arena = element('div', null, { class: `arcade-arena arcade-arena-${mode}`, 'aria-label': 'Answer arena', role: 'group' });
    const canvas = element('canvas', null, { 'aria-hidden': 'true', width: 600, height: 280 });
    const choices = element('div', null, { class: 'arcade-game-choices' });
    const start = button('Play', begin, 'arcade-primary');
    const next = button('Next round', advance, 'arcade-primary');
    const finishPanel = element('div', null, { class: 'arcade-finish' });
    const total = data.rounds.length;
    let rounds = [];
    let activeButtons = [];
    let roundIndex = 0;
    let correctCount = 0;
    let combo = 0;
    let score = 0;
    let best = progress.best;
    let deadline = 0;
    let startedAt = 0;
    let frame = 0;
    let locked = true;
    let effect;
    let audio;
    let lastClock = '';

    function tone(success) {
        if (muted.checked) return;
        const Audio = window.AudioContext || window.webkitAudioContext;
        if (!Audio) return;
        try {
            audio ??= new Audio();
            void audio.resume().catch(() => {});
            for (const [index, frequency] of (success ? [440, 555, 660] : [220, 165]).entries()) {
                const oscillator = audio.createOscillator();
                const gain = audio.createGain();
                const startTime = audio.currentTime + index * 0.07;
                oscillator.frequency.value = frequency;
                gain.gain.setValueAtTime(0.045, startTime);
                gain.gain.exponentialRampToValueAtTime(0.001, startTime + 0.16);
                oscillator.connect(gain);
                gain.connect(audio.destination);
                oscillator.start(startTime);
                oscillator.stop(startTime + 0.17);
            }
        } catch {
            // Audio may stay unavailable under browser autoplay or device restrictions.
        }
    }

    function updateStats() {
        stats.textContent = `Score ${score} · Combo ${combo} · Best ${best}`;
    }

    function setClock(value) {
        if (lastClock !== value) {
            lastClock = value;
            clock.textContent = value;
        }
    }

    function positionsAt(now) {
        return activeButtons.map((_, index) => targetPosition(mode, index, (now - startedAt) / 1000, motionOff.checked));
    }

    function paint(now) {
        const ratio = Math.min(window.devicePixelRatio || 1, 3);
        const width = Math.max(1, Math.round(arena.clientWidth * ratio));
        const height = Math.max(1, Math.round(arena.clientHeight * ratio));
        if (canvas.width !== width || canvas.height !== height) {
            canvas.width = width;
            canvas.height = height;
        }
        const positions = effect?.positions ?? positionsAt(now);
        for (const [index, position] of positions.entries()) {
            const control = activeButtons[index];
            control.style.left = `${position.x / 6}%`;
            control.style.top = `${position.y / 2.8}%`;
            control.toggleAttribute('data-lined-up', position.bonus);
        }
        const sceneTime = motionOff.checked ? 0 : (now - startedAt) / 1000;
        const animation = effect ? { ...effect, progress: motionOff.checked ? 1 : Math.min(1, (now - effect.start) / 450) } : null;
        drawScene(canvas, mode, sceneTime, positions, animation, correctCount);
        if (!locked && deadline) {
            const remaining = Math.ceil((deadline - now) / 1000);
            setClock(`${Math.max(0, remaining)}s remaining`);
            if (remaining <= 0) resolveRound(null);
        }
        if (!locked || (animation && animation.progress < 1)) frame = requestAnimationFrame(paint);
    }

    function begin() {
        rounds = shuffle(data.rounds);
        roundIndex = 0;
        correctCount = 0;
        score = 0;
        combo = 0;
        start.hidden = true;
        timerLabel.hidden = true;
        finishPanel.hidden = true;
        finishPanel.replaceChildren();
        arena.hidden = false;
        updateStats();
        openRound();
    }

    function openRound() {
        const [question, ...answers] = rounds[roundIndex];
        locked = false;
        effect = null;
        next.hidden = true;
        prompt.textContent = `Round ${roundIndex + 1} of ${total} · ${question}`;
        feedback.textContent = '';
        activeButtons = shuffle(answers.slice(0, 3)).map((answer, index) => {
            const target = button(answer, () => resolveRound(index), 'arcade-answer-target');
            target.dataset.answer = answer;
            target.setAttribute('aria-label', `${index + 1}. ${actions[mode]} ${answer}`);
            return target;
        });
        choices.replaceChildren(...activeButtons);
        startedAt = performance.now();
        deadline = timed.checked ? startedAt + timing[mode] * 1000 : 0;
        setClock(timed.checked ? `${timing[mode]}s remaining` : 'Untimed round');
        cancelAnimationFrame(frame);
        paint(startedAt);
        prompt.focus();
    }

    function resolveRound(index) {
        if (locked) return;
        locked = true;
        const now = performance.now();
        if (deadline && now >= deadline) index = null;
        const [, answer, , , explanation] = rounds[roundIndex];
        const selected = index == null ? null : activeButtons[index].dataset.answer;
        const correct = selected === answer;
        const poses = positionsAt(now);
        if (index !== null) effect = { ...poses[index], positions: poses, start: now, correct };
        for (const control of activeButtons) control.disabled = true;
        if (correct) {
            combo++;
            correctCount++;
            const bonus = !motionOff.checked && mode !== 'treasure' && poses[index].bonus ? 25 : 0;
            score += 100 + (combo - 1) * 20 + bonus;
            feedback.textContent = `${successes[mode]}${bonus ? ' +25 timing bonus.' : ''} ${explanation}`;
        } else {
            combo = 0;
            feedback.textContent = `${selected ? 'Missed that one.' : 'Time ran out.'} The answer was ${answer}. ${explanation}`;
        }
        tone(correct);
        setClock('');
        updateStats();
        next.textContent = roundIndex + 1 === total ? 'See results' : 'Next round';
        next.hidden = false;
        next.focus();
        cancelAnimationFrame(frame);
        frame = requestAnimationFrame(paint);
    }

    function advance() {
        roundIndex++;
        if (roundIndex < total) {
            openRound();
            return;
        }
        cancelAnimationFrame(frame);
        const result = saveScore(score, correctCount);
        best = result.best;
        updateStats();
        arena.hidden = true;
        next.hidden = true;
        timerLabel.hidden = false;
        prompt.textContent = '';
        finishPanel.replaceChildren(
            element('h3', correctCount ? `${'★'.repeat(correctCount)} ${correctCount} of ${total} stars!` : 'Try another run'),
            element('p', `Score ${score} · High score ${best}`),
        );
        if (correctCount) confetti(finishPanel);
        finishPanel.hidden = false;
        start.textContent = 'Play again';
        start.hidden = false;
        start.focus();
    }

    host.addEventListener('keydown', keyboardTarget);
    function keyboardTarget(event) {
        if (!locked && !event.repeat && ['1', '2', '3'].includes(event.key)) {
            event.preventDefault();
            resolveRound(Number(event.key) - 1);
        }
    }
    controls.append(timerLabel, soundLabel, motionLabel);
    arena.append(canvas, choices);
    next.hidden = arena.hidden = finishPanel.hidden = true;
    host.replaceChildren(controls, stats, start, clock, prompt, arena, feedback, next, finishPanel);
    updateStats();
    return () => {
        locked = true;
        cancelAnimationFrame(frame);
        host.removeEventListener('keydown', keyboardTarget);
        if (audio) void audio.close().catch(() => {});
    };
}
