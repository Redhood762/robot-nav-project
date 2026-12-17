function updateDashboard(robot) {
    const battery = robot.battery == null ? "—" : robot.battery + "%";
    document.getElementById("battery").textContent = battery;
    document.getElementById("batteryHome").textContent = battery;
    document.getElementById("robotConnection").textContent = robot.connected ? "Robot online" : "Robot offline";
    document.getElementById("robotStatusHome").textContent = robot.status;
    document.getElementById("missionHome").textContent = robot.mission || "No active mission";
}

async function refreshDashboard() {

    try {

        const robot = await getRobotStatus();

        updateDashboard(robot);

    }
    catch (error) {

        console.error(error);

    }

}



function initializeDashboard() {

    startNavigation();

    initializeRoutePage();

    updateClock();

    setInterval(updateClock, 1000);

    refreshDashboard();

    setInterval(refreshDashboard, 1000);

    loadEvents();

}



document.addEventListener("DOMContentLoaded", initializeDashboard);