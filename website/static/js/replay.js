async function initializeReplay() {
    const canvas = document.getElementById("replayPlot");
    const play = document.getElementById("replayPlay");
    const seek = document.getElementById("replaySeek");
    const label = document.getElementById("replayState");
    const clock = document.getElementById("replayTime");
    const ctx = canvas.getContext("2d");
    let run;
    try {
        const response = await fetch("/static/demo/replay.json");
        if (!response.ok) throw new Error("Missing replay");
        run = await response.json();
    } catch {
        label.textContent = "Replay unavailable.";
        return;
    }
    const {route, frames} = run;
    const duration = frames[frames.length - 1][0];
    const points = route.concat(frames.map(frame => frame.slice(1, 3)));
    let left = Infinity, right = -Infinity, bottom = Infinity, top = -Infinity;
    for (const [x, y] of points) {
        left = Math.min(left, x); right = Math.max(right, x);
        bottom = Math.min(bottom, y); top = Math.max(top, y);
    }
    const scale = Math.min((canvas.width-80) / Math.max(right-left, 1),
                           (canvas.height-60) / Math.max(top-bottom, 1));
    const px = x => canvas.width/2 + (x - (left+right)/2)*scale;
    const py = y => canvas.height/2 - (y - (top+bottom)/2)*scale;
    const drawPath = (coords, color, width) => {
        ctx.beginPath();
        coords.forEach(([x, y], i) => i ? ctx.lineTo(px(x), py(y)) : ctx.moveTo(px(x), py(y)));
        ctx.strokeStyle = color;
        ctx.lineWidth = width;
        ctx.stroke();
    };
    const track = frames.map(frame => frame.slice(1, 3));
    function draw(time) {
        let i = 0;
        while (i+1 < frames.length && frames[i+1][0] <= time) ++i;
        const [, x, y, heading, state, tx, ty, leg] = frames[i];
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        drawPath(route, "#ffc06a", 6);
        drawPath(track.slice(0, i+1), "#51dec5", 3);
        ctx.strokeStyle = "#ffc06a"; ctx.lineWidth = 2;
        ctx.strokeRect(px(tx)-5, py(ty)-5, 10, 10);
        if (state === "PAUSED") {
            ctx.fillStyle = "#fa735e"; ctx.beginPath();
            ctx.arc(px(x + 0.5*Math.cos(heading)), py(y + 0.5*Math.sin(heading)), 8, 0, 2*Math.PI);
            ctx.fill();
        }
        ctx.save(); ctx.translate(px(x), py(y)); ctx.rotate(-heading);
        ctx.beginPath(); ctx.moveTo(12, 0); ctx.lineTo(-7, -7); ctx.lineTo(-7, 7);
        ctx.closePath(); ctx.fillStyle = "#86f1dd"; ctx.fill(); ctx.restore();
        const legLabel = leg === "return" ? "Return leg · " : leg === "outbound" ? "Outbound · " : "";
        label.textContent = legLabel + state.replaceAll("_", " ").toLowerCase() + " · target (" + tx + ", " + ty + ") m";
        clock.textContent = time.toFixed(1) + " s";
        seek.value = time;
    }
    let playing = false, start = 0, frameId;
    function pause() {
        playing = false;
        cancelAnimationFrame(frameId);
        play.textContent = Number(seek.value) >= duration ? "Replay" : "Play";
    }
    function tick(now) {
        const time = Math.min((now-start)/1000, duration);
        draw(time);
        if (time >= duration) pause();
        else frameId = requestAnimationFrame(tick);
    }
    play.onclick = () => {
        if (playing) { pause(); return; }
        const time = Number(seek.value) >= duration ? 0 : Number(seek.value);
        start = performance.now() - time*1000;
        play.textContent = "Pause";
        playing = true;
        frameId = requestAnimationFrame(tick);
    };
    seek.oninput = () => { pause(); draw(Number(seek.value)); };
    seek.max = duration;
    play.disabled = seek.disabled = false;
    draw(0);
}
document.addEventListener("DOMContentLoaded", initializeReplay);
