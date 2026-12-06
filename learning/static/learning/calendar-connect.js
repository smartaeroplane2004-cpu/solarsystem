(() => {
    const button = document.getElementById('calendar-copy');
    const field = document.getElementById('calendar-subscription');
    const panel = document.getElementById('calendar-link-panel');
    const status = document.getElementById('calendar-copy-status');

    button.hidden = false;
    button.addEventListener('click', async () => {
        try {
            await navigator.clipboard.writeText(field.value);
            button.textContent = 'Copy link again';
            status.textContent = 'Link copied! Open Google Calendar below.';
        } catch {
            panel.open = true;
            field.focus();
            field.select();
            status.textContent = 'Copy the selected link, then open Google Calendar.';
        }
    });
})();
