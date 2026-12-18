(() => {
    'use strict';
    const navigation = document.querySelector('.hub-navigation');
    if (navigation) {
        document.addEventListener('click', event => {
            if (!navigation.contains(event.target) || event.target.closest('.hub-menu-panel a')) {
                navigation.querySelector('details[open]')?.removeAttribute('open');
            }
        });
        navigation.addEventListener('keydown', event => {
            if (event.key !== 'Escape') return;
            const menu = navigation.querySelector('details[open]');
            if (!menu) return;
            menu.open = false;
            menu.querySelector('summary').focus();
        });
    }
    const spark = document.getElementById('new-prompt');
    if (spark) {
        const prompts = [
            'What would you like to discover about Jupiter?',
            'If you could visit one planet, which would you choose — and why?',
            'What questions would you ask an astronaut about Earth?',
            'What would you look for first on a map of our Solar System?',
            'How would you describe your favourite planet to a friend?',
        ];
        let promptIndex = 0;
        spark.hidden = false;
        spark.addEventListener('click', () => {
            promptIndex = (promptIndex + 1) % prompts.length;
            document.getElementById('discovery-prompt').textContent = prompts[promptIndex];
        });
    }
    const tool = document.getElementById('focus-tool');
    if (!tool) return;
    tool.hidden = false;
    const duration = document.getElementById('focus-duration');
    const clock = document.getElementById('focus-clock');
    const toggle = document.getElementById('focus-toggle');
    const reset = document.getElementById('focus-reset');
    const status = document.getElementById('focus-status');
    let remaining = Number(duration.value) * 60;
    let deadline = 0;
    let interval = null;
    function render() {
        clock.textContent = `${String(Math.floor(remaining / 60)).padStart(2, '0')}:${String(remaining % 60).padStart(2, '0')}`;
    }
    function stop() {
        clearInterval(interval);
        interval = null;
        duration.disabled = false;
    }
    function tick() {
        remaining = Math.max(0, Math.ceil((deadline - Date.now()) / 1000));
        render();
        if (remaining === 0) {
            stop();
            toggle.textContent = 'Start again';
            status.textContent = 'Session complete. Take a breath — you earned a break.';
        }
    }
    function restart() {
        stop();
        remaining = Number(duration.value) * 60;
        toggle.textContent = 'Start focus';
        status.textContent = 'A small step makes a good start.';
        render();
    }
    toggle.addEventListener('click', () => {
        if (interval !== null) {
            tick();
            stop();
            if (remaining > 0) {
                toggle.textContent = 'Resume';
                status.textContent = 'Paused. Pick up whenever you’re ready.';
            }
        } else {
            if (remaining === 0) remaining = Number(duration.value) * 60;
            deadline = Date.now() + remaining * 1000;
            duration.disabled = true;
            interval = setInterval(tick, 250);
            toggle.textContent = 'Pause';
            status.textContent = 'Focus time. Follow one question at a time.';
            render();
        }
    });
    reset.addEventListener('click', restart);
    duration.addEventListener('change', restart);
    document.addEventListener('visibilitychange', () => { if (interval !== null) tick(); });
})();
