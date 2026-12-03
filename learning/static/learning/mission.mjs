import { button, element } from './mission-dom.mjs';
import { mountGame } from './mission-game.mjs';
import { mountLab } from './mission-labs.mjs';
import { progressFor, saveProgress } from './mission-storage.mjs';

const data = JSON.parse(document.getElementById('mission-config').textContent);
const sections = ['briefing', 'lab', 'field', 'final'].map(name => document.getElementById(`mission-${name}`));
const stageButtons = [...document.querySelectorAll('[data-stage]')];
const gauge = document.getElementById('mission-progress');
const gaugeLabel = document.getElementById('mission-progress-label');
const briefingNext = document.getElementById('briefing-next');
const labNext = document.getElementById('lab-next');
const fieldNext = document.getElementById('field-next');
const result = document.getElementById('mission-result');
const gameHost = document.getElementById('mission-game');
let progress = progressFor(data.slug);
let stage;
let stopGame;

function updateProgress() {
    gauge.value = progress.completed;
    gaugeLabel.textContent = `${progress.completed} of 4 stages complete`;
    for (const [index, control] of stageButtons.entries()) {
        const number = index + 1;
        control.disabled = index > progress.completed;
        control.toggleAttribute('data-completed', number <= progress.completed);
        if (number === stage) control.setAttribute('aria-current', 'step');
        else control.removeAttribute('aria-current');
    }
}

function showStage(number, focus = true) {
    if (number > progress.completed + 1 || number === stage) return;
    stopGame?.();
    stage = number;
    sections.forEach((section, index) => { section.hidden = index !== stage - 1; });
    updateProgress();
    document.body.dataset.tutorContext = `mission:${data.slug}:${stage}`;
    document.dispatchEvent(new Event('mission-context'));
    if (stage === 4) {
        stopGame = mountGame(gameHost, data, progress.best, ({ score, passed, reason }) => {
            progress = saveProgress(data.slug, { best: score, completed: passed ? 4 : 3 });
            updateProgress();
            document.getElementById('mission-result-title').textContent =
                passed ? `✦ ${data.badge} earned` : reason;
            document.getElementById('mission-result-score').textContent = `Score: ${score} / 300 · Best: ${progress.best} / 300`;
            result.showModal();
        });
    }
    if (focus) sections[stage - 1].querySelector('h2').focus();
}

for (const control of stageButtons) {
    control.addEventListener('click', () => showStage(Number(control.dataset.stage)));
}

function completeStage(number) {
    progress = saveProgress(data.slug, { completed: number });
    showStage(number + 1);
}

briefingNext.addEventListener('click', () => completeStage(1));
labNext.addEventListener('click', () => completeStage(2));
fieldNext.addEventListener('click', () => completeStage(3));
result.addEventListener('close', () => gameHost.querySelector('.mission-button')?.focus());
mountLab(document.getElementById('lab-content'), data, () => { labNext.disabled = false; });
labNext.disabled = progress.completed < 2;

const field = document.getElementById('field-content');
const checked = new Set();
for (const [index, [question, options, answer, explanation]] of data.checks.entries()) {
    const group = element('fieldset', null, { class: 'field-question' });
    const feedback = element('p', '', { role: 'status' });
    const choices = element('div', null, { class: 'mission-options' });
    group.append(element('legend', question), choices, feedback);
    for (const [choiceIndex, option] of options.entries()) {
        choices.append(button(option, event => {
            if (choiceIndex !== answer) {
                feedback.textContent = 'Try again. Revisit the briefing or ask Mission Control for a hint.';
                return;
            }
            checked.add(index);
            feedback.textContent = `Correct. ${explanation}`;
            event.currentTarget.focus();
            for (const choice of choices.children) {
                if (choice !== event.currentTarget) choice.disabled = true;
            }
            fieldNext.disabled = progress.completed < 3 && checked.size < data.checks.length;
        }));
    }
    field.append(group);
}
fieldNext.disabled = progress.completed < 3;
document.getElementById('mission-controls').hidden = false;
briefingNext.hidden = false;
showStage(Math.min(4, progress.completed + 1), false);
