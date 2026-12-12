const info = document.getElementById("info");
const cycleDuration = () => 10 + Math.floor(Math.random() * 21);
let duration = cycleDuration();
let cycleStart = performance.now() - (1 + Math.floor(Math.random() * 10)) * 1000;

function updateTimer() {
    const now = performance.now();
    let seconds = Math.floor((now - cycleStart) / 1000);
    if (seconds > duration) {
        cycleStart = now;
        duration = cycleDuration();
        seconds = 0;
    }
    info.textContent = `Time since last gay thought | 0 days \u00B7 0 minutes \u00B7 ${seconds} ${seconds === 1 ? "second" : "seconds"} ago`;
}

updateTimer();
setInterval(updateTimer, 100);
