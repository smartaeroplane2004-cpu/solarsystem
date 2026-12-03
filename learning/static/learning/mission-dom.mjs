export function element(tag, text, attributes = {}) {
    const node = document.createElement(tag);
    if (text != null) node.textContent = text;
    for (const [name, value] of Object.entries(attributes)) node.setAttribute(name, value);
    return node;
}

export function button(text, action, className = 'mission-option') {
    const node = element('button', text, { type: 'button', class: className });
    node.addEventListener('click', action);
    return node;
}

export function shuffle(items) {
    const result = [...items];
    for (let index = result.length - 1; index > 0; index--) {
        const target = Math.floor(Math.random() * (index + 1));
        [result[index], result[target]] = [result[target], result[index]];
    }
    return result;
}
