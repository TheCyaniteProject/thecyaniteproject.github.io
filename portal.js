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

async function refreshAvatars() {
    const response = await fetch(
        "https://raw.githubusercontent.com/TheCyaniteProject/thecyaniteproject.github.io/main/resources/avatars.json",
        { cache: "no-cache" },
    );
    if (!response.ok) return;

    const avatars = await response.json();
    for (const image of document.querySelectorAll("[data-profile]")) {
        const url = avatars[image.dataset.profile];
        if (typeof url !== "string" || !url.startsWith("https://") || image.src === url) continue;

        const fallback = image.src;
        image.addEventListener("error", () => { image.src = fallback; }, { once: true });
        image.src = url;
    }
}

refreshAvatars().catch(() => { /* Keep the existing images if the refresh fails. */ });
