import { button, element, shuffle } from './mission-dom.mjs';
import { renderLab } from './arcade-labs.mjs';
import { mountArcade } from './arcade-engine.mjs';
import { createCoach } from './lesson-coach.mjs';
import { readTopic, saveTopic } from './arcade-storage.mjs';

const data = JSON.parse(document.getElementById('arcade-config').textContent);
const sections = [...document.querySelectorAll('[data-arcade-step]')];
const nav = [...document.querySelectorAll('[data-lesson-step]')];
const meter = document.querySelector('.arcade-progress progress');
const status = document.querySelector('.arcade-progress span');
const coach = createCoach();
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
    if (inlineChat) walkControls.hidden = step !== 0;
    const guidance = [
        ideaPrompt(),
        labNext.disabled ? 'Try the activity below. Notice what changes as you go.' : 'You’ve finished this activity. Ready to check what you learned?',
        'Think back to the example, then choose the answer that fits.',
        'Your game is unlocked. Put what you learned into practice!',
    ];
    const narration = [ideaNarration(), labNext.disabled ? data.lab[1] : guidance[1], question, data.instruction];
    coach.show(sections[step].querySelector('h2'), guidance[step], focus, narration[step]);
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
const walkControls = document.getElementById('walk-controls');
const inlineChat = document.getElementById('lesson-teacher-chat');
if (inlineChat) inlineChat.after(walkControls);
let idea = 0;
function ideaPrompt() {
    if (inlineChat) return ideas[idea].querySelector('.lesson-key-point').textContent.trim();
    if (idea === 0) return 'Start with the key point, then read the details below.';
    return 'Read this idea next. How does it connect to what you just learned?';
}

function ideaNarration() {
    return [...ideas[idea].querySelectorAll('p, li')].map(point => point.textContent.trim()).join(' ');
}

function showIdea() {
    ideas.forEach((article, index) => { article.hidden = index !== idea; });
    if (inlineChat) ideas[idea].querySelector('.lesson-key-point').classList.add('mission-sr');
    walkBack.disabled = idea === 0;
    walkNext.textContent = idea === ideas.length - 1 ? 'Continue to the activity' : 'Next idea';
    walkStatus.textContent = `Idea ${idea + 1} of ${ideas.length}`;
    if (step === 0) coach.say(ideaPrompt(), true, ideaNarration());
}
walkBack.addEventListener('click', () => { idea--; showIdea(); });
walkNext.addEventListener('click', () => {
    if (idea + 1 === ideas.length) completeStep(0);
    else { idea++; showIdea(); }
});
showIdea();

const labNext = document.getElementById('lab-continue');
labNext.disabled = progress.steps < 2;
renderLab(document.getElementById('topic-lab'), data, () => {
    if (!labNext.disabled) return;
    labNext.disabled = false;
    coach.say('Nice work. Ready to check what you learned?');
});
labNext.addEventListener('click', () => completeStep(1));

const checkHost = document.getElementById('topic-check');
const unlock = document.getElementById('unlock-game');
const [question, answer, wrongA, wrongB, explanation] = data.check;
const options = element('div', null, { class: 'arcade-step-actions' });
unlock.disabled = progress.steps < 3;
checkHost.append(element('p', question, { class: 'lesson-check-question' }), options);
for (const option of shuffle([answer, wrongA, wrongB])) {
    options.append(button(option, event => {
        if (option === answer) {
            coach.say(`Correct! ${explanation} You’re ready for the arcade.`);
            for (const choice of options.children) choice.disabled = choice !== event.currentTarget;
            event.currentTarget.classList.add('arcade-answer-correct');
            unlock.disabled = false;
        } else {
            coach.say('Take another look. Which part of the activity could help you decide?');
        }
    }, 'arcade-secondary'));
}
unlock.addEventListener('click', () => completeStep(2));

for (const control of nav) {
    control.addEventListener('click', () => showStep(Number(control.dataset.lessonStep)));
}
walkControls.hidden = false;
document.querySelector('.arcade-lesson-controls').hidden = false;
showStep(progress.steps, false);
