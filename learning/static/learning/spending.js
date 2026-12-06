(() => {
    const get = id => document.getElementById(id);
    const form = get('spending-form');
    const month = get('spending-month');
    const status = get('spending-status');
    const submit = form.querySelector('button[type=submit]');
    const cancel = get('spending-cancel');
    const entriesList = get('spending-entries');
    const purposeList = get('spending-purposes');
    const displayAmount = new Intl.NumberFormat('en-AU', { style: 'currency', currency: 'AUD' });
    const purposes = [...form.elements.purpose.options].map(option => option.value);
    const key = 'study-hub.spending.v1';
    const now = new Date();
    const today = [now.getFullYear(), now.getMonth() + 1, now.getDate()].map(part => String(part).padStart(2, '0')).join('-');
    let editing = null;

    function validDate(day) {
        if (!/^\d{4}-\d{2}-\d{2}$/.test(day) || day < '1900-01-01') return false;
        const value = new Date(day + 'T00:00:00Z');
        return Number.isFinite(value.getTime()) && value.toISOString().slice(0, 10) === day;
    }

    function readEntries() {
        try {
            const saved = JSON.parse(localStorage.getItem(key));
            if (Array.isArray(saved)) return saved.filter(item => item
                && typeof item.id === 'string' && typeof item.title === 'string'
                && typeof item.day === 'string' && validDate(item.day)
                && Number.isInteger(item.cents) && item.cents > 0 && item.cents <= 9999999
                && purposes.includes(item.purpose));
        } catch {
            // Keep the tracker usable when browser storage is limited.
        }
        return [];
    }

    let entries = readEntries();

    function make(tag, text, className) {
        const node = document.createElement(tag);
        if (text) node.textContent = text;
        if (className) node.className = className;
        return node;
    }

    function action(label, title, handler) {
        const control = make('button', label);
        control.type = 'button';
        control.setAttribute('aria-label', label + ' ' + title);
        control.addEventListener('click', handler);
        return control;
    }

    function reset() {
        editing = null;
        form.reset();
        form.elements.day.value = today;
        submit.textContent = 'Add spending';
        cancel.hidden = true;
        get('spending-form-title').textContent = 'Add spending';
    }

    function persist(message) {
        try {
            localStorage.setItem(key, JSON.stringify(entries));
            status.textContent = message;
        } catch {
            status.textContent = 'Browser storage is unavailable. Changes may be lost when you close this page.';
        }
        render();
    }

    function render() {
        const visible = entries.filter(item => !month.value || item.day.startsWith(month.value + '-'))
            .sort((a, b) => b.day.localeCompare(a.day));
        const totals = new Map(purposes.map(purpose => [purpose, 0]));
        let total = 0;
        entriesList.replaceChildren();
        purposeList.replaceChildren();
        for (const item of visible) {
            total += item.cents;
            totals.set(item.purpose, totals.get(item.purpose) + item.cents);
            const row = make('li');
            const amount = make('strong', displayAmount.format(item.cents / 100));
            const copy = make('div', '', 'timetable-task-copy');
            const controls = make('div', '', 'timetable-actions');
            controls.append(
                action('Edit', item.title, () => {
                    editing = item.id;
                    form.elements.title.value = item.title;
                    form.elements.amount.value = (item.cents / 100).toFixed(2);
                    form.elements.purpose.value = item.purpose;
                    form.elements.day.value = item.day;
                    submit.textContent = 'Save changes';
                    cancel.hidden = false;
                    get('spending-form-title').textContent = 'Edit spending';
                    form.elements.title.focus();
                }),
                action('Remove', item.title, () => {
                    entries = entries.filter(entry => entry.id !== item.id);
                    if (editing === item.id) reset();
                    persist('Entry removed.');
                    submit.focus();
                }),
            );
            copy.append(make('h4', item.title), make('p', item.purpose + ' · ' + item.day), controls);
            row.append(amount, copy);
            entriesList.append(row);
        }
        get('spending-total').textContent = 'Total spent: ' + displayAmount.format(total / 100);
        for (const [purpose, cents] of totals) {
            if (cents) purposeList.append(make('li', purpose + ': ' + displayAmount.format(cents / 100)));
        }
        if (!visible.length) entriesList.append(make('li', 'No spending in this view.', 'notice-empty'));
    }

    form.addEventListener('submit', event => {
        event.preventDefault();
        const { title, amount, purpose, day } = form.elements;
        const name = title.value.trim();
        const match = /^(\d{1,5})(?:\.(\d{1,2}))?$/.exec(amount.value.trim());
        const cents = match ? Number(match[1]) * 100 + Number((match[2] || '').padEnd(2, '0')) : 0;
        if (!name || !cents || !validDate(day.value) || !purposes.includes(purpose.value)) {
            status.textContent = 'Enter a name, valid date and an amount above $0 with up to two decimal places.';
            return;
        }
        const item = { id: editing ?? crypto.randomUUID(), title: name, cents, purpose: purpose.value, day: day.value };
        entries = [...entries.filter(entry => entry.id !== item.id), item];
        month.value = item.day.slice(0, 7);
        reset();
        persist('Spending saved.');
    });

    cancel.addEventListener('click', () => { reset(); form.elements.title.focus(); });
    month.addEventListener('change', render);
    window.addEventListener('storage', event => {
        if (event.key === key || event.key === null) {
            entries = readEntries();
            render();
        }
    });
    reset();
    month.value = today.slice(0, 7);
    get('spending-app').hidden = false;
    render();
})();
