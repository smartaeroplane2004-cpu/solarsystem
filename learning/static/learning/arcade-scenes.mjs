const palettes = {
    fishing: ['#9be7e2', '#2978ab'],
    hoops: ['#564696', '#e2a267'],
    blaster: ['#493791', '#9b77d1'],
    race: ['#191744', '#5245a7'],
    treasure: ['#8cded4', '#ecc789'],
};

export function targetPosition(mode, index, time, still) {
    const phase = time * 2.4 + index * 1.6;
    const swing = still ? 0 : Math.sin(phase);
    if (mode === 'race') return { x: 300 + swing * 48, y: 56 + index * 83, bonus: Math.abs(swing) < 0.32 };
    const x = 104 + index * 196;
    if (mode === 'fishing') return { x: x + 20 * swing, y: 153 + index % 2 * 40 + 14 * swing, bonus: swing > 0.2 };
    if (mode === 'hoops') return { x: x + 27 * swing, y: 103 + index % 2 * 23 + 21 * swing, bonus: Math.abs(swing) < 0.27 };
    if (mode === 'blaster') return { x, y: 150 + 27 * swing, bonus: swing < 0 };
    return { x, y: 154 + index % 2 * 38, bonus: true };
}

function ellipse(ctx, x, y, rx, ry, fill) {
    ctx.beginPath();
    ctx.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2);
    ctx.fillStyle = fill;
    ctx.fill();
}

function stroke(ctx, points, color, width = 3) {
    ctx.beginPath();
    ctx.moveTo(...points[0]);
    for (const point of points.slice(1)) ctx.lineTo(...point);
    ctx.strokeStyle = color;
    ctx.lineWidth = width;
    ctx.stroke();
}

function background(ctx, mode, time, distance) {
    const [top, bottom] = palettes[mode];
    const gradient = ctx.createLinearGradient(0, 0, 0, 280);
    gradient.addColorStop(0, top);
    gradient.addColorStop(1, bottom);
    ctx.fillStyle = gradient;
    ctx.fillRect(0, 0, 600, 280);
    if (mode === 'fishing') {
        ctx.fillStyle = '#358fbb';
        ctx.fillRect(0, 66, 600, 214);
        for (let index = 0; index < 12; index++) {
            const x = (index * 71 + time * 18) % 600;
            stroke(ctx, [[x, 83 + index * 16], [x + 32, 83 + index * 16]], '#99e5dd', 2);
        }
        ellipse(ctx, 48, 64, 96, 17, '#65bb8c');
        ellipse(ctx, 541, 71, 76, 16, '#65bb8c');
    } else if (mode === 'hoops' || mode === 'blaster') {
        const floor = mode === 'hoops' ? '#f6b875' : '#7565b9';
        ctx.fillStyle = floor;
        ctx.fillRect(0, 214, 600, 66);
        stroke(ctx, [[0, 224], [600, 224]], '#ffefcb', 3);
        for (let index = 1; index < 6; index++) {
            stroke(ctx, [[240 + index * 20, 214], [index * 100 - 22, 280]], '#fff0ca6e', 2);
        }
    } else if (mode === 'race') {
        for (let index = 0; index < 35; index++) {
            const x = (1400 + index * 71 - time * (14 + distance * 24) % 600) % 600;
            ellipse(ctx, x, index * 43 % 280, distance > 1 ? 3.5 : 1.8, 1.5, '#d7e3ff');
        }
        for (const y of [97, 181]) stroke(ctx, [[0, y], [600, y]], '#aa9cf477', 1);
        ellipse(ctx, Math.min(105 + distance * 86, 465), 255, 24, 8, '#69efdb');
        ellipse(ctx, Math.min(105 + distance * 86, 465) + 18, 255, 8, 5, '#f7dc79');
    } else {
        ellipse(ctx, 294, 228, 315, 104, '#ffe098');
        ellipse(ctx, 47, 38, 19, 19, '#fff3bf');
        stroke(ctx, [[50, 141], [45, 92], [67, 58]], '#8f5f4d', 8);
        stroke(ctx, [[30, 63], [67, 58], [98, 74]], '#2b9b80', 10);
    }
}

function prop(ctx, mode, x, y, bonus) {
    const tint = bonus ? '#fff2a2' : '#bd97e2';
    if (mode === 'fishing') {
        ellipse(ctx, x, y + 23, 62, 17, '#b0f2e8aa');
        stroke(ctx, [[x - 34, y], [x - 58, y - 21], [x - 58, y + 20], [x - 34, y]], '#ffc977', 6);
        ellipse(ctx, x + 2, y, 49, 26, tint);
    } else if (mode === 'hoops') {
        ctx.fillStyle = tint;
        ctx.fillRect(x - 51, y - 29, 102, 58);
        stroke(ctx, [[x - 33, y + 20], [x - 14, y + 57], [x + 14, y + 57], [x + 33, y + 20]], '#f9edfd', 3);
        ellipse(ctx, x, y + 25, 33, 7, '#fb815c');
    } else if (mode === 'blaster') {
        stroke(ctx, [[x, y + 22], [x, 232]], '#ebdef9', 6);
        ellipse(ctx, x, y, 46, 43, '#ff9ec7');
        ellipse(ctx, x, y, 35, 33, tint);
    } else if (mode === 'treasure') {
        ctx.fillStyle = '#af6b49';
        ctx.fillRect(x - 49, y - 14, 98, 51);
        ellipse(ctx, x, y - 14, 49, 22, '#cc925c');
        stroke(ctx, [[x - 49, y + 10], [x + 49, y + 10]], '#fff2a2', 4);
    } else {
        stroke(ctx, [[x - 58, y], [x - 86, y], [x - 92, y + 8]], '#92eccb', 4);
        ellipse(ctx, x, y, 57, 26, tint);
    }
}

export function drawScene(canvas, mode, time, positions, effect, distance) {
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    ctx.setTransform(canvas.width / 600, 0, 0, canvas.height / 280, 0, 0);
    background(ctx, mode, time, distance);
    for (const position of positions) prop(ctx, mode, position.x, position.y, position.bonus);
    if (!effect) return;
    const { x, y, progress, correct } = effect;
    const color = correct ? '#fff1a5' : '#f8b3d8';
    const origin = [300, 275];
    const at = [origin[0] + (x - origin[0]) * progress, origin[1] + (y - origin[1]) * progress];
    if (mode === 'fishing') stroke(ctx, [origin, at], '#e8fbfa', 2);
    if (mode === 'hoops') ellipse(ctx, at[0], at[1] - Math.sin(Math.PI * progress) * 90, 11, 11, '#ff944c');
    if (mode === 'blaster') stroke(ctx, [[at[0] - 14, at[1] + 17], at], '#90f6f1', 8);
    if (mode === 'race') stroke(ctx, [[0, y], [x * progress, y]], color, 5);
    if (mode === 'treasure' || progress > 0.77) {
        for (let index = 0; index < 9; index++) {
            const angle = index * Math.PI * 2 / 9;
            ellipse(ctx, x + Math.cos(angle) * progress * 50, y + Math.sin(angle) * progress * 45, 4, 4, color);
        }
    }
}
