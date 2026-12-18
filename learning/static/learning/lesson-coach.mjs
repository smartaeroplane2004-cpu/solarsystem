/** Guide learners through the current step with text and optional browser speech. */
export function createCoach() {
    const card = document.getElementById('lesson-coach');
    const message = document.getElementById('lesson-coach-message');
    const voice = document.getElementById('lesson-voice');
    const replay = document.getElementById('lesson-replay');
    const speech = window.speechSynthesis;
    const supported = Boolean(speech && window.SpeechSynthesisUtterance);
    let enabled = false;

    function speak(words) {
        if (!enabled || !words) return;
        speech.cancel();
        const line = new SpeechSynthesisUtterance(words);
        line.lang = document.documentElement.lang || 'en';
        line.rate = 0.92;
        speech.speak(line);
    }

    function say(words, aloud = true) {
        message.textContent = words;
        if (aloud) speak(words);
    }

    if (supported) {
        voice.hidden = false;
        voice.addEventListener('click', () => {
            enabled = !enabled;
            voice.setAttribute('aria-pressed', String(enabled));
            replay.hidden = !enabled;
            if (enabled) speak(message.textContent);
            else speech.cancel();
        });
        replay.addEventListener('click', () => speak(message.textContent));
        document.addEventListener('lesson-teacher-reply', event => speak(event.detail));
        window.addEventListener('pagehide', () => {
            if (enabled) speech.cancel();
        });
    }

    return {
        show(heading, words, aloud) {
            card.hidden = false;
            // The arcade title is inside its illustrated launcher.
            (heading.closest('.arcade-game-launch') || heading).after(card);
            say(words, aloud);
        },
        say,
    };
}
