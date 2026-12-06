(() => {
    const format = new Intl.DateTimeFormat(undefined, { dateStyle: 'medium', timeStyle: 'short' });
    for (const item of document.querySelectorAll('[data-schedule-time]')) {
        const value = new Date(item.dateTime);
        if (Number.isFinite(value.getTime())) item.textContent = format.format(value);
    }
})();
