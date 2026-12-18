(() => {
    const { body } = document;
    const endpoint = body.dataset.chatUrl;
    if (!endpoint) return;

    const widget = document.createElement('aside');
    widget.className = 'mission-tutor';
    widget.setAttribute('aria-label', 'Mission Control AI');
    widget.innerHTML = `
        <section class="tutor-panel" id="mission-tutor-panel" hidden>
            <div class="tutor-heading"><h2>Mission Control AI</h2><button type="button" class="tutor-close" aria-label="Close tutor">×</button></div>
            <p class="tutor-context"></p>
            <div class="tutor-messages" role="log" aria-label="Tutor conversation" tabindex="0"></div>
            <div class="tutor-prompts" aria-label="Suggested prompts"></div>
            <p class="tutor-status" role="status"></p>
            <form class="tutor-form">
                <label class="mission-sr" for="mission-tutor-message">Message</label>
                <input id="mission-tutor-message" maxlength="800" required placeholder="Ask for a hint…">
                <button type="submit" disabled>Send</button>
            </form>
        </section>
        <button type="button" class="tutor-toggle" aria-controls="mission-tutor-panel" aria-expanded="false">✦ Mission Control AI</button>`;
    const inlineChat = document.getElementById('lesson-teacher-chat');
    if (inlineChat) {
        widget.classList.add('mission-tutor-inline');
        inlineChat.append(widget);
    } else {
        body.append(widget);
    }
    const panel = widget.querySelector('.tutor-panel');
    const toggle = widget.querySelector('.tutor-toggle');
    const form = widget.querySelector('form');
    const input = form.querySelector('input');
    const sendButton = form.querySelector('button');
    const messages = widget.querySelector('.tutor-messages');
    const prompts = widget.querySelector('.tutor-prompts');
    const status = widget.querySelector('.tutor-status');
    const contextLine = widget.querySelector('.tutor-context');
    const teacherButton = document.querySelector('[data-open-teacher]');
    if (inlineChat) {
        widget.setAttribute('aria-label', 'English Teacher chat');
        widget.querySelector('.tutor-heading').hidden = true;
        toggle.hidden = true;
        panel.hidden = false;
        input.placeholder = 'Ask about this part of the lesson…';
    }
    if (teacherButton) {
        teacherButton.hidden = false;
        const title = teacherButton.closest('#lesson-coach').getAttribute('aria-label');
        widget.querySelector('.tutor-heading h2').textContent = title;
        toggle.textContent = '✦ ' + title;
        teacherButton.addEventListener('click', () => setOpen(true));
    }
    const lessons = [...document.querySelectorAll('[data-tutor-lesson]')];
    const atlasName = body.dataset.tutorAtlas && document.getElementById('name');
    const farView = document.getElementById('system-view');
    let context;
    let manualContext;
    let contextRequest;
    let replyRequest;
    let csrfToken;
    let history = [];

    function currentContext() {
        const base = body.dataset.tutorContext;
        if (manualContext) return manualContext;
        if (atlasName) {
            if (farView && !farView.hidden) return 'science';
            return atlasName.textContent ? `planet:${atlasName.textContent.trim().toLowerCase()}` : base;
        }
        if (!lessons.length) return base;
        const visible = lessons.findLast(heading => heading.getBoundingClientRect().top <= innerHeight * 0.42);
        return visible ? `${base}:${visible.id}` : base;
    }

    function addMessage(role, value) {
        const line = document.createElement('p');
        line.className = `tutor-message tutor-message-${role}`;
        line.textContent = value;
        messages.append(line);
        if (inlineChat && messages.children.length > 32) messages.firstElementChild.remove();
        messages.scrollTop = messages.scrollHeight;
    }

    async function loadContext() {
        if (panel.hidden) return;
        const next = currentContext();
        if (next === context) return;
        context = next;
        contextRequest?.abort();
        replyRequest?.abort();
        const controller = new AbortController();
        contextRequest = controller;
        csrfToken = null;
        sendButton.disabled = true;
        if (!inlineChat) {
            history = [];
            messages.replaceChildren();
        }
        prompts.replaceChildren();
        contextLine.textContent = '';
        status.textContent = 'Connecting…';
        try {
            const response = await fetch(`${endpoint}?context=${encodeURIComponent(context)}`, { signal: controller.signal });
            if (!response.ok) throw new Error();
            const data = await response.json();
            if (contextRequest !== controller) return;
            csrfToken = data.csrfToken;
            sendButton.disabled = Boolean(replyRequest);
            contextLine.textContent = `${data.persona} · ${data.label}`;
            for (const prompt of data.prompts) {
                const button = document.createElement('button');
                button.type = 'button';
                button.textContent = prompt;
                button.addEventListener('click', () => send(prompt));
                prompts.append(button);
            }
            status.textContent = '';
        } catch (error) {
            if (error.name !== 'AbortError') {
                context = null;
                status.textContent = inlineChat ? 'Chat is temporarily unavailable. You can keep going with the lesson.'
                    : 'Connection unavailable. Close and reopen the tutor to retry.';
            }
        }
    }

    async function send(value) {
        const message = value.trim();
        if (!message || !csrfToken || replyRequest) return;
        const controller = new AbortController();
        replyRequest = controller;
        input.value = '';
        addMessage('user', message);
        status.textContent = 'Receiving transmission…';
        sendButton.disabled = true;
        try {
            const response = await fetch(endpoint, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrfToken },
                body: JSON.stringify({ context, message, history }),
                signal: controller.signal,
            });
            const data = await response.json().catch(() => ({}));
            if (!response.ok) throw new Error(data.error || 'Try sending your message again.');
            if (controller.signal.aborted) return;
            addMessage('assistant', data.reply);
            if (teacherButton || inlineChat) {
                document.dispatchEvent(new CustomEvent('lesson-teacher-reply', { detail: data.reply }));
            }
            history = [...history, { role: 'user', content: message }, { role: 'assistant', content: data.reply }].slice(-6);
            status.textContent = {
                live: 'Live tutor',
                practice: 'Practice mode · guided prompts',
                guest: 'Practice mode · sign in to use the live tutor',
            }[data.mode];
        } catch (error) {
            if (error.name !== 'AbortError') {
                input.value = message;
                status.textContent = error.message;
            }
        } finally {
            if (replyRequest === controller) {
                replyRequest = null;
                sendButton.disabled = !csrfToken;
            }
        }
    }

    function setOpen(open) {
        panel.hidden = !open;
        toggle.setAttribute('aria-expanded', String(open));
        if (open) {
            loadContext();
            input.focus();
        } else {
            toggle.focus();
        }
    }

    toggle.addEventListener('click', () => setOpen(panel.hidden));
    widget.querySelector('.tutor-close').addEventListener('click', () => setOpen(false));
    panel.addEventListener('keydown', event => {
        if (!inlineChat && event.key === 'Escape') setOpen(false);
    });
    form.addEventListener('submit', event => {
        event.preventDefault();
        send(input.value);
    });
    document.addEventListener('mission-context', loadContext);
    if (inlineChat) {
        document.addEventListener('lesson-teacher-guide', event => addMessage('assistant', event.detail));
        const existingGuide = document.getElementById('lesson-coach-message').textContent;
        if (existingGuide) addMessage('assistant', existingGuide);
        loadContext();
    }
    window.addEventListener('hashchange', loadContext);
    if (lessons.length) {
        let frame;
        window.addEventListener('scroll', () => {
            if (panel.hidden || frame) return;
            frame = requestAnimationFrame(() => {
                frame = null;
                loadContext();
            });
        }, { passive: true });
    }
    if (atlasName && farView) {
        const observer = new MutationObserver(() => {
            manualContext = null;
            loadContext();
        });
        observer.observe(atlasName, { childList: true });
        observer.observe(farView, { attributes: true, attributeFilter: ['hidden'] });
        document.getElementById('tutor-sun')?.addEventListener('click', () => {
            manualContext = 'planet:sun';
            setOpen(true);
        });
    }
})();
