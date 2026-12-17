function updateClock() {

    const mission = document.getElementById("missionTitle");

    const now = new Date();

    mission.textContent = now.toLocaleTimeString([], {
        hour: "2-digit",
        minute: "2-digit"
    });

}