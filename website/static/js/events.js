async function loadEvents() {
    const list = document.getElementById("eventList");
    const events = await getEvents();
    list.replaceChildren();
    if (!events.length) list.textContent = "No events recorded.";
    for (const event of events) {
        const row = document.createElement("div");
        row.className = "route-row";
        row.textContent = event.type + " · " + event.time;
        list.appendChild(row);
    }
}
