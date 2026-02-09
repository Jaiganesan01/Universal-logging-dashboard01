async function loadLogs() {
    try {
        const level = document.getElementById("levelFilter")?.value || "";
        const response = await fetch("/get-logs");
        let logs = await response.json();

        if (level) {
            logs = logs.filter(log => log.level === level);
        }

        const tableBody = document.getElementById("logTable");
        tableBody.innerHTML = "";

        logs.reverse().forEach(log => {
            const row = document.createElement("tr");

            row.innerHTML = `
                <td>${log.timestamp}</td>
                <td>${log.application}</td>
                <td class="level-${log.level}">${log.level}</td>
                <td>${log.message}</td>
            `;

            tableBody.appendChild(row);
        });

    } catch (err) {
        console.error("Error loading logs:", err);
    }
}

loadLogs();
setInterval(loadLogs, 5000);
