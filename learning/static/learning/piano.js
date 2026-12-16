(() => {
    const get = id => document.getElementById(id);
    const storageKey = 'study-hub.piano-tasks.v1';
    const status = get('piano-status');
    const dialog = get('piano-edit');
    const titleInput = get('piano-title');
    const notesInput = get('piano-notes');
    const dueInput = get('piano-due');
    let editing = null;

    function readTasks() {
        try {
            const saved = JSON.parse(localStorage.getItem(storageKey));
            return Array.isArray(saved) ? saved.filter(task => task && typeof task.id === 'string'
                && typeof task.title === 'string' && typeof task.notes === 'string'
                && typeof task.due === 'string' && typeof task.done === 'boolean') : [];
        } catch {
            return [];
        }
    }

    let tasks = readTasks();

    function node(tag, text, className) {
        const element = document.createElement(tag);
        element.textContent = text;
        if (className) element.className = className;
        return element;
    }

    function save(message) {
        try {
            localStorage.setItem(storageKey, JSON.stringify(tasks));
            status.textContent = message;
        } catch {
            status.textContent = 'Browser storage is unavailable. Changes may be lost when you close this page.';
        }
        render();
    }

    function button(label, task, handler) {
        const control = node('button', label);
        control.type = 'button';
        control.setAttribute('aria-label', label + ' ' + task.title);
        control.addEventListener('click', handler);
        return control;
    }

    function rowFor(task) {
        const row = node('li', '');
        const toggle = document.createElement('input');
        toggle.type = 'checkbox';
        toggle.checked = task.done;
        toggle.setAttribute('aria-label', (task.done ? 'Reopen ' : 'Complete ') + task.title);
        toggle.addEventListener('change', () => {
            task.done = toggle.checked;
            if (task.done) get('piano-completed').open = true;
            save(task.done ? 'Task completed.' : 'Task reopened.');
            document.getElementById('piano-task-' + task.id)?.focus();
        });
        toggle.id = 'piano-task-' + task.id;
        const content = node('div', '', 'timetable-task-copy');
        content.append(node('h3', task.title));
        if (task.due) {
            const due = node('time', 'Due ' + task.due, 'timetable-status');
            due.dateTime = task.due;
            content.append(due);
        }
        if (task.notes) content.append(node('p', task.notes, 'timetable-notes'));
        const actions = node('div', '', 'timetable-actions');
        actions.append(button('Edit', task, () => {
            editing = task.id;
            titleInput.value = task.title;
            notesInput.value = task.notes;
            dueInput.value = task.due;
            dialog.showModal();
            titleInput.focus();
        }), button('Delete', task, () => {
            tasks = tasks.filter(item => item.id !== task.id);
            save('Task deleted.');
            get('piano-message').focus();
        }));
        content.append(actions);
        row.append(toggle, content);
        return row;
    }

    function render() {
        const open = tasks.filter(task => !task.done)
            .sort((left, right) => (left.due || '9999-12-31').localeCompare(right.due || '9999-12-31'));
        const done = tasks.filter(task => task.done);
        get('piano-open').replaceChildren(...open.map(rowFor));
        get('piano-done').replaceChildren(...done.map(rowFor));
        if (!open.length) get('piano-open').append(node('li', 'No tasks to practise yet.', 'notice-empty'));
        get('piano-completed').hidden = !done.length;
        get('piano-completed-count').textContent = 'Completed (' + done.length + ')';
        get('piano-progress').textContent = done.length + ' of ' + tasks.length + ' complete';
    }

    get('piano-import').addEventListener('submit', event => {
        event.preventDefault();
        const input = get('piano-message');
        const text = input.value.trim();
        if (!text) {
            status.textContent = 'Paste or type some practice instructions first.';
            return;
        }
        const split = get('piano-split').checked;
        const messages = split
            ? text.split(/\r?\n/).map(line => line.trim().replace(/^(?:[-*•]\s+|\d+[.)]\s+)/, '').trim()).filter(Boolean)
            : [text];
        if (!messages.length) {
            status.textContent = 'Include at least one line of practice instructions.';
            return;
        }
        const imported = messages.map(message => {
            const firstLine = message.split(/\r?\n/, 1)[0];
            return {
                id: crypto.randomUUID(), title: firstLine.slice(0, 120),
                notes: message === firstLine && firstLine.length <= 120 ? '' : message,
                due: '', done: false,
            };
        });
        tasks.push(...imported);
        input.value = '';
        save(imported.length === 1 ? 'Practice task added.' : imported.length + ' practice tasks added.');
    });

    get('piano-edit-form').addEventListener('submit', event => {
        event.preventDefault();
        const task = tasks.find(item => item.id === editing);
        if (!task) {
            dialog.close();
            return;
        }
        const title = titleInput.value.trim();
        if (!title) {
            titleInput.focus();
            return;
        }
        Object.assign(task, { title, notes: notesInput.value.trim(), due: dueInput.value });
        dialog.close();
        save('Task updated.');
        document.getElementById('piano-task-' + task.id)?.focus();
    });
    get('piano-cancel').addEventListener('click', () => dialog.close());
    window.addEventListener('storage', event => {
        if (event.key === storageKey || event.key === null) {
            tasks = readTasks();
            render();
        }
    });
    get('piano-checklist').hidden = false;
    render();
})();
