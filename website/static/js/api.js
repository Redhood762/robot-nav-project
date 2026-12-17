async function getRobotStatus() {

    const response = await fetch("/api/status");

    if (!response.ok) {

        throw new Error("Failed to fetch robot status.");

    }

    return await response.json();

}

async function startRouteRecording(routeName) {

    const response = await fetch("/api/routes/start", {

        method: "POST",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify({
            route_name: routeName
        })

    });

    return await response.json();

}

async function getRoutes() {

    const response = await fetch("/api/routes");

    if (!response.ok) {

        throw new Error("Failed to fetch routes.");

    }

    return await response.json();

}
async function deleteRoute(routeName) {

    const response = await fetch(

        "/api/routes/" + encodeURIComponent(routeName),

        {

            method: "DELETE"

        }

    );

    return await response.json();

}
async function getEvents() {

    const response = await fetch("/api/events");

    if (!response.ok) {

        throw new Error("Failed to fetch events.");

    }

    return await response.json();

}