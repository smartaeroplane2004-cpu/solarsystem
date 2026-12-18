import { button, element, shuffle } from './mission-dom.mjs';
import { renderLab } from './arcade-labs.mjs';
import { mountArcade } from './arcade-engine.mjs';
import { readTopic, saveTopic } from './arcade-storage.mjs';

const data = JSON.parse(document.getElementById('arcade-config').textContent);
const sections = [...document.querySelectorAll('[data-arcade-step]')];
const nav = [...document.querySelectorAll('[data-lesson-step]')];
const meter = document.querySelector('.arcade-progress progress');
const status = document.querySelector('.arcade-progress span');
let progress = readTopic(data.key);
let step;
let stopArcade;

function showStep(index, focus = true) {
    if (index > progress.steps || index === step) return;
    stopArcade?.();
    stopArcade = null;
    step = index;
    document.body.dataset.tutorContext = data.key + ([':explore', ':lab', ':check', ':arcade'][index]);
    document.dispatchEvent(new Event('mission-context'));
    sections.forEach((section, position) => { section.hidden = position !== step; });
    nav.forEach((control, position) => {
        control.disabled = position > progress.steps;
        if (position === step) control.setAttribute('aria-current', 'step');
        else control.removeAttribute('aria-current');
    });
    meter.value = progress.steps;
    status.textContent = `${progress.steps} of 3 steps complete`;
    if (step === 3) {
        stopArcade = mountArcade(document.getElementById('topic-game'), data, progress, (score, stars) => {
            progress = saveTopic(data.key, { best: score, stars });
            return progress;
        });
    }
    if (focus) sections[step].querySelector('h2').focus();
}

function completeStep(index) {
    progress = saveTopic(data.key, { steps: index + 1 });
    showStep(index + 1);
}

const ideas = [...document.querySelectorAll('[data-walk-page]')];
const walkNext = document.getElementById('walk-next');
const walkBack = document.getElementById('walk-back');
const walkStatus = document.getElementById('walk-status');
let idea = 0;
function showIdea() {
    ideas.forEach((article, index) => { article.hidden = index !== idea; });
    walkBack.disabled = idea === 0;
    walkNext.textContent = idea === ideas.length - 1 ? 'Continue to the activity' : 'Next idea';
    walkStatus.textContent = `Idea ${idea + 1} of ${ideas.length}`;
}
walkBack.addEventListener('click', () => { idea--; showIdea(); });
walkNext.addEventListener('click', () => {
    if (idea + 1 === ideas.length) completeStep(0);
    else { idea++; showIdea(); }
});
showIdea();

const labNext = document.getElementById('lab-continue');
labNext.disabled = progress.steps < 2;
renderLab(document.getElementById('topic-lab'), data, () => { labNext.disabled = false; });
labNext.addEventListener('click', () => completeStep(1));

const checkHost = document.getElementById('topic-check');
const unlock = document.getElementById('unlock-game');
const [question, answer, wrongA, wrongB, explanation] = data.check;
const options = element('div', null, { class: 'arcade-step-actions' });
const response = element('p', '', { role: 'status' });
unlock.disabled = progress.steps < 3;
checkHost.append(element('p', question), options, response);
for (const option of shuffle([answer, wrongA, wrongB])) {
    options.append(button(option, event => {
        if (option === answer) {
            response.textContent = `Correct! ${explanation}`;
            for (const choice of options.children) choice.disabled = choice !== event.currentTarget;
            event.currentTarget.classList.add('arcade-answer-correct');
            unlock.disabled = false;
        } else {
            response.textContent = 'Try another answer. You can revisit the activity for a clue.';
        }
    }, 'arcade-secondary'));
}
unlock.addEventListener('click', () => completeStep(2));

for (const control of nav) {
    control.addEventListener('click', () => showStep(Number(control.dataset.lessonStep)));
}
document.getElementById('walk-controls').hidden = false;
document.querySelector('.arcade-lesson-controls').hidden = false;
showStep(progress.steps, false);
