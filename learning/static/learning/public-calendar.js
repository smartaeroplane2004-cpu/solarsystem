(() => {
    const get = id => document.getElementById(id);
    const settings = get('public-calendar-settings');
    const source = get('calendar-source');
    const custom = get('custom-calendar');
    const view = get('public-calendar-view');
    const frame = get('public-google-frame');
    const openLink = get('public-google-open');
    const form = get('guest-plan-form');
    const submitPlan = form.querySelector('[type="submit"]');
    const cancel = get('guest-plan-cancel');
    const list = get('guest-plans');
    const status = get('guest-plan-status');
    const settingsKey = 'study-hub.public-calendar.settings';
    const plansKey = 'study-hub.public-calendar.plans';
    const holidays = 'en.australian#holiday@group.v.calendar.google.com';
    const validId = /^[a-z0-9._+%#-]+@[a-z0-9.-]+$/i;
    const validDay = /^\d{4}-\d{2}-\d{2}$/;
    const validTime = /^([01]\d|2[0-3]):[0-5]\d$/;
    let editing = null;
    function isPlanDate(value) {
        if (typeof value !== 'string' || !validDay.test(value) || value < '1900-01-01' || value > '9998-12-31') return false;
        const date = new Date(value + 'T00:00:00Z');
        return Number.isFinite(date.getTime()) && date.toISOString().slice(0, 10) === value;
    }

    function restore(key, fallback) {
        try { return JSON.parse(localStorage.getItem(key)) ?? fallback; }
        catch { return fallback; }
    }
    function save(key, value) {
        try { localStorage.setItem(key, JSON.stringify(value)); return true; }
        catch { return false; }
    }
    function calendarId(raw) {
        const value = raw.trim();
        if (validId.test(value)) return value;
        try {
            const link = new URL(value);
            const id = link.searchParams.get('src');
            if (link.origin === 'https://calendar.google.com' && link.pathname === '/calendar/embed' && id && validId.test(id)) {
                return id;
            }
        } catch {
            // Report invalid input beside the form.
        }
        return null;
    }
    function showCalendar(id) {
        const url = new URL('https://calendar.google.com/calendar/embed');
        url.search = new URLSearchParams({ src: id, mode: view.value, showPrint: '0', showTabs: '0', showTz: '0' });
        if (frame.src !== url.href) frame.src = url.href;
        openLink.href = url.href;
    }
    function showCustomField() {
        const visible = source.value === 'custom';
        get('custom-calendar-field').hidden = !visible;
        custom.required = visible;
    }
    const preferences = restore(settingsKey, {});
    if (['AGENDA', 'MONTH', 'WEEK'].includes(preferences.mode)) view.value = preferences.mode;
    if (typeof preferences.id === 'string' && validId.test(preferences.id) && preferences.id !== holidays) {
        source.value = 'custom';
        custom.value = preferences.id;
        showCalendar(preferences.id);
    } else if (view.value !== 'AGENDA') {
        showCalendar(holidays);
    }
    showCustomField();
    source.addEventListener('change', showCustomField);
    settings.addEventListener('submit', event => {
        event.preventDefault();
        const id = source.value === 'holidays' ? holidays : calendarId(custom.value);
        const message = get('public-calendar-status');
        if (!id) {
            message.textContent = 'Enter a public Google Calendar ID or embed link.';
            custom.focus();
            return;
        }
        showCalendar(id);
        message.textContent = save(settingsKey, { id, mode: view.value }) ? 'Calendar view saved.' : 'Calendar updated for this visit.';
    });

    const savedPlans = restore(plansKey, []);
    let plans = Array.isArray(savedPlans) ? savedPlans.filter(plan => plan
        && typeof plan.id === 'string' && typeof plan.title === 'string' && isPlanDate(plan.day)
        && typeof plan.time === 'string' && (plan.time === '' || validTime.test(plan.time))) : [];
    function nextDay(day) {
        const date = new Date(day + 'T00:00:00Z');
        date.setUTCDate(date.getUTCDate() + 1);
        return date.toISOString().slice(0, 10).replaceAll('-', '');
    }
    function googleEvent(plan) {
        const day = plan.day.replaceAll('-', '');
        const url = new URL('https://calendar.google.com/calendar/render');
        const params = { action: 'TEMPLATE', text: plan.title, dates: day + '/' + nextDay(plan.day) };
        if (plan.time) {
            const start = new Date(plan.day + 'T' + plan.time);
            const end = new Date(start.getTime() + 30 * 60000);
            const stamp = date => date.toISOString().replace(/[-:]/g, '').replace('.000', '');
            params.dates = stamp(start) + '/' + stamp(end);
        }
        url.search = new URLSearchParams(params);
        return url.href;
    }
    function resetForm() {
        form.reset();
        editing = null;
        cancel.hidden = true;
        submitPlan.textContent = 'Add plan';
    }
    function renderPlans() {
        list.replaceChildren();
        for (const plan of [...plans].sort((a, b) => (a.day + a.time).localeCompare(b.day + b.time))) {
            const row = document.createElement('li');
            const date = document.createElement('time');
            date.dateTime = plan.day;
            date.textContent = new Intl.DateTimeFormat(undefined, { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' })
                .format(new Date(plan.day + 'T00:00:00Z')) + (plan.time ? ' · ' + plan.time : '');
            const copy = document.createElement('div');
            copy.className = 'timetable-task-copy';
            const title = document.createElement('h3');
            title.textContent = plan.title;
            const actions = document.createElement('div');
            actions.className = 'timetable-actions';
            const link = document.createElement('a');
            link.href = googleEvent(plan);
            link.target = '_blank';
            link.rel = 'noopener noreferrer';
            link.textContent = 'Add to Google Calendar';
            const edit = document.createElement('button');
            edit.type = 'button';
            edit.textContent = 'Edit';
            edit.addEventListener('click', () => {
                editing = plan.id;
                for (const key of ['title', 'day', 'time']) form.elements[key].value = plan[key];
                submitPlan.textContent = 'Save plan';
                cancel.hidden = false;
                form.elements.title.focus();
            });
            const remove = document.createElement('button');
            remove.type = 'button';
            remove.textContent = 'Remove';
            remove.addEventListener('click', () => {
                plans = plans.filter(item => item.id !== plan.id);
                if (editing === plan.id) resetForm();
                persistPlans('Plan removed.');
                submitPlan.focus();
            });
            actions.append(link, edit, remove);
            copy.append(title, actions);
            row.append(date, copy);
            list.append(row);
        }
        if (!plans.length) {
            const empty = document.createElement('li');
            empty.className = 'notice-empty';
            empty.textContent = 'Your plans will appear here.';
            list.append(empty);
        }
    }
    function persistPlans(message) {
        status.textContent = save(plansKey, plans) ? message : 'Browser storage is unavailable. Changes last for this visit.';
        renderPlans();
    }
    form.addEventListener('submit', event => {
        event.preventDefault();
        const [title, day, time] = ['title', 'day', 'time'].map(key => form.elements[key].value.trim());
        if (!title || !isPlanDate(day) || (time && !validTime.test(time))) {
            status.textContent = 'Enter a plan name and a date.';
            return;
        }
        const plan = { id: editing ?? crypto.randomUUID(), title, day, time };
        plans = [...plans.filter(item => item.id !== plan.id), plan];
        resetForm();
        persistPlans('Plan saved.');
    });
    cancel.addEventListener('click', () => { resetForm(); form.elements.title.focus(); });
    settings.hidden = false;
    form.hidden = false;
    renderPlans();
})();
