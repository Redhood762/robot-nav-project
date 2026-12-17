let recordingTimer = null;
let recordingSeconds = 0;

function formatTime(seconds) {

    const minutes = Math.floor(seconds / 60);
    const secs = seconds % 60;

    return (
        String(minutes).padStart(2, "0") +
        ":" +
        String(secs).padStart(2, "0")
    );

}

async function loadRoutes() {

    const routeList = document.getElementById("routeList");

    const routes = await getRoutes();

    routeList.innerHTML = "";

    if (routes.length === 0) {

        routeList.innerHTML = `
            <p class="empty-route">
                No routes available.
            </p>
        `;

        return;

    }

    routes.forEach(route => {

    const row = document.createElement("div");

    row.className = "route-row";

    row.innerHTML = `
        <span class="route-name"></span>

        <div class="route-actions">

            

            <button class="route-action delete-route">
                🗑
            </button>

        </div>
    `;

    row.querySelector(".route-name").textContent = route.name;

    const deleteButton = row.querySelector(".delete-route");

    deleteButton.addEventListener("click", async () => {

        const confirmed = confirm(
            `Delete route "${route.name}"?`
        );

        if (!confirmed) {

            return;

        }

        const result = await deleteRoute(route.name);

        if (!result.success) {

            alert("Unable to delete route.");

            return;

        }

        loadRoutes();

    });

    routeList.appendChild(row);

});

}

function showRouteManager() {

    document.getElementById("routeManagerView").classList.remove("hidden");
    document.getElementById("recordingView").classList.add("hidden");

    loadRoutes();

}

function showRecordingView(routeName) {

    document.getElementById("routeManagerView").classList.add("hidden");
    document.getElementById("recordingView").classList.remove("hidden");

    document.getElementById("recordingTitle").textContent =
        "Recording : " + routeName;

}

function openRouteModal() {

    document.getElementById("routeModal").classList.remove("hidden");

}

function closeRouteModal() {

    document.getElementById("routeModal").classList.add("hidden");

}

function initializeRoutePage() {

    const newRouteBtn = document.getElementById("newRouteBtn");
    const cancelBtn = document.getElementById("cancelRouteBtn");
    const startBtn = document.getElementById("startRecordingBtn");
    const stopBtn = document.getElementById("stopRecordingBtn");

    const routeNameInput = document.getElementById("routeName");

    newRouteBtn.addEventListener("click", () => {

        routeNameInput.value = "";

        openRouteModal();

    });

    cancelBtn.addEventListener("click", () => {

        closeRouteModal();

    });

    startBtn.addEventListener("click", async () => {

        const routeName = routeNameInput.value.trim();

        if (routeName === "") {

            alert("Please enter a route name.");

            return;

        }

        const result = await startRouteRecording(routeName);

        if (!result.success) {

            alert(result.message);

            return;

        }

        closeRouteModal();

        recordingSeconds = 0;

        document.getElementById("recordingTimer").textContent = "00:00";

        showRecordingView(routeName);

        recordingTimer = setInterval(() => {

            recordingSeconds++;

            document.getElementById("recordingTimer").textContent =
                formatTime(recordingSeconds);

        }, 1000);

    });

    stopBtn.addEventListener("click", () => {

        clearInterval(recordingTimer);

        recordingTimer = null;

        recordingSeconds = 0;

        routeNameInput.value = "";

        showRouteManager();

    });

    showRouteManager();

}