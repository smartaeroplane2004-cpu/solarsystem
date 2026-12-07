(() => {
    const currency = new Intl.NumberFormat('en-AU', { style: 'currency', currency: 'AUD' });
    const now = new Date();
    const today = [now.getFullYear(), now.getMonth() + 1, now.getDate()].map(part => String(part).padStart(2, '0')).join('-');

    function validDate(day) {
        if (typeof day !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(day) || day < '1900-01-01') return false;
        const date = new Date(day + 'T00:00:00Z');
        return Number.isFinite(date.getTime()) && date.toISOString().slice(0, 10) === day;
    }

    function element(tag, text, className) {
        const node = document.createElement(tag);
        node.textContent = text;
        if (className) node.className = className;
        return node;
    }

    for (const sheet of document.querySelectorAll('[data-finance-sheet]')) {
        const key = 'study-hub.finance-sheet.v1.' + sheet.dataset.financeSheet;
        const find = selector => sheet.querySelector(selector);
        const form = find('form');
        const month = find('[data-sheet-month]');
        const submit = find('button[type=submit]');
        const cancel = find('[data-sheet-cancel]');
        const status = find('[data-sheet-status]');
        const list = find('[data-sheet-entries]');
        const { title, kind, amount, day } = form.elements;
        const labels = Object.fromEntries([...kind.options].map(option => [option.value, option.textContent]));
        let editing = null;
        let entries = read();

        function read() {
            try {
                const saved = JSON.parse(localStorage.getItem(key));
                return Array.isArray(saved) ? saved.filter(entry => entry && typeof entry.id === 'string'
                    && typeof entry.title === 'string' && Object.hasOwn(labels, entry.kind)
                    && Number.isInteger(entry.cents) && entry.cents > 0 && entry.cents <= 9999999
                    && (!month || validDate(entry.day))) : [];
            } catch {
                return [];
            }
        }

        function money(cents) {
            return currency.format(cents / 100);
        }

        function reset() {
            editing = null;
            form.reset();
            if (day) day.value = today;
            submit.textContent = 'Add entry';
            find('[data-sheet-form-title]').textContent = 'Add an entry';
            cancel.hidden = true;
        }

        function save(message) {
            try {
                localStorage.setItem(key, JSON.stringify(entries));
                status.textContent = message;
            } catch {
                status.textContent = 'Browser storage is unavailable. Changes may be lost when you close this page.';
            }
            render();
        }

        function action(label, entry, handler) {
            const button = element('button', label);
            button.type = 'button';
            button.setAttribute('aria-label', label + ' ' + entry.title);
            button.addEventListener('click', handler);
            return button;
        }

        function render() {
            const visible = month && month.value ? entries.filter(entry => entry.day.startsWith(month.value + '-')) : entries;
            const total = { positive: 0, negative: 0 };
            list.replaceChildren();
            for (const entry of visible) {
                total[entry.kind] += entry.cents;
                const row = element('li', '');
                const copy = element('div', '', 'timetable-task-copy');
                const controls = element('div', '', 'timetable-actions');
                controls.append(action('Edit', entry, () => {
                    editing = entry.id;
                    title.value = entry.title;
                    kind.value = entry.kind;
                    amount.value = (entry.cents / 100).toFixed(2);
                    if (day) day.value = entry.day;
                    submit.textContent = 'Save changes';
                    find('[data-sheet-form-title]').textContent = 'Edit entry';
                    cancel.hidden = false;
                    title.focus();
                }), action('Remove', entry, () => {
                    entries = entries.filter(item => item.id !== entry.id);
                    if (editing === entry.id) reset();
                    save('Entry removed.');
                    submit.focus();
                }));
                copy.append(element('h4', entry.title), element('p', labels[entry.kind] + (entry.day ? ' · ' + entry.day : '')), controls);
                row.append(element('strong', money(entry.cents)), copy);
                list.append(row);
            }
            if (!visible.length) list.append(element('li', 'No entries in this view.', 'notice-empty'));
            const difference = total.positive - total.negative;
            find('[data-sheet-positive]').textContent = money(total.positive);
            find('[data-sheet-negative]').textContent = money(total.negative);
            if (month) {
                find('[data-sheet-result-label]').textContent = difference > 0 ? 'Profit' : difference < 0 ? 'Loss' : 'Break-even';
            }
            find('[data-sheet-result]').textContent = money(month ? Math.abs(difference) : difference);
        }

        form.addEventListener('submit', event => {
            event.preventDefault();
            const name = title.value.trim();
            const match = /^(\d{1,5})(?:\.(\d{1,2}))?$/.exec(amount.value.trim());
            const cents = match ? Number(match[1]) * 100 + Number((match[2] || '').padEnd(2, '0')) : 0;
            if (!name || !cents || (day && !validDate(day.value))) {
                status.textContent = 'Enter a name and an amount above $0 with up to two decimal places.';
                return;
            }
            const item = { id: editing ?? crypto.randomUUID(), title: name, cents, kind: kind.value };
            if (day) {
                item.day = day.value;
                month.value = item.day.slice(0, 7);
            }
            entries = [...entries.filter(entry => entry.id !== item.id), item];
            reset();
            save('Entry saved.');
        });
        cancel.addEventListener('click', () => { reset(); title.focus(); });
        if (month) {
            month.value = today.slice(0, 7);
            month.addEventListener('change', render);
        }
        window.addEventListener('storage', event => {
            if (event.key === key || event.key === null) {
                entries = read();
                render();
            }
        });
        reset();
        sheet.hidden = false;
        render();
    }
})();
