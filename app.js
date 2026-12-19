let patients = [];

async function registerPatient(event) {
    event.preventDefault();

    const name = document.getElementById("patientName").value.trim();
    const age = document.getElementById("patientAge").value;
    const complaint = document.getElementById("complaint").value.trim();
const priority = document.getElementById("patientPriority").value;
    const vitals = {
        heartRate: document.getElementById("heartRate").value || null,
        oxygen: document.getElementById("oxygen").value || null,
        temperature: document.getElementById("temperature").value || null,
        bloodPressure: document.getElementById("bloodPressure").value || null,
        respiratoryRate: document.getElementById("respiratoryRate").value || null
    };

    if (!name || !age || !complaint) {
        alert("Please complete all required details.");
        return;
    }

    try {
        const response = await fetch("/register", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ name, age, complaint, vitals, priority })
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.message || "Registration failed");
        }

        await loadPatients();

        document.getElementById("patientForm").reset();

        alert("Patient saved successfully! ID: " + result.patient_id);

    } catch (error) {
        console.error("Registration error:", error);
        alert("Could not save patient: " + error.message);
    }
}

async function loadPatients() {
    try {
        const response = await fetch("/patients");
        const result = await response.json();

        if (!response.ok) {
            throw new Error("Unable to load patients");
        }

        patients = result.patients.map(patient => ({
            id: patient.patient_id,
            name: patient.name,
            age: patient.age,
            complaint: patient.complaint,
            vitals: {
                heartRate: patient.heart_rate,
                oxygen: patient.oxygen,
                temperature: patient.temperature,
                bloodPressure: patient.blood_pressure,
                respiratoryRate: patient.respiratory_rate
            },
            status: patient.status,
            registeredAt: patient.registered_at
        }));
function populatePatientDropdown() {
    const dropdown = document.getElementById("historyPatient");

    if (!dropdown) return;

    dropdown.innerHTML = `
        <option value="">Select a patient</option>
    `;

    patients.forEach(patient => {
        const option = document.createElement("option");

        option.value = patient.id;
        option.textContent = patient.id + " - " + patient.name;

        dropdown.appendChild(option);
    });
}
renderPatients();
updateStatistics();
populatePatientDropdown();

    } catch (error) {
        console.error("Patient loading error:", error);
    }
}

function renderPatients() {
    const queue = document.getElementById("patientQueue");

    if (!queue) return;

    if (patients.length === 0) {
        queue.innerHTML = "<p>No patients registered yet.</p>";
        return;
    }

    queue.innerHTML = patients.map(patient => `
        <div class="patient-row">
            <div>
                <strong>${escapeHTML(patient.name)}</strong>
                <p>${escapeHTML(patient.id)} · Age ${patient.age}</p>
                <p>${escapeHTML(patient.complaint)}</p>
                <p>Heart Rate: ${escapeHTML(patient.vitals.heartRate ?? "Not recorded")} BPM</p>
                <p>SpO₂: ${escapeHTML(patient.vitals.oxygen ?? "Not recorded")}%</p>
                <p>Temperature: ${escapeHTML(patient.vitals.temperature ?? "Not recorded")} °C</p>
                <p>Blood Pressure: ${escapeHTML(patient.vitals.bloodPressure ?? "Not recorded")}</p>
                <p>Respiratory Rate: ${escapeHTML(patient.vitals.respiratoryRate ?? "Not recorded")}</p>
                <small>Registered: ${escapeHTML(patient.registeredAt)}</small>
            </div>
            <span class="status-label">${escapeHTML(patient.status)}</span>
        </div>
    `).join("");
}
function updateStatistics() {
    const total = document.getElementById("totalPatients");
    const waiting = document.getElementById("waitingPatients");

    if (total) total.textContent = patients.length;
    if (waiting) waiting.textContent = patients.length;
}

function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[character]);
}
async function analyzeComplaint() {
    const complaint = document.getElementById("complaint").value.trim();

    if (!complaint) {
        alert("Please enter the patient's complaint first.");
        return;
    }

    const resultBox = document.getElementById("analysisResult");
    const mode = document.getElementById("analysisMode");
    const summary = document.getElementById("analysisSummary");
    const missing = document.getElementById("missingInformation");
    const notice = document.getElementById("analysisNotice");

    resultBox.style.display = "block";
    mode.textContent = "Analyzing...";
    summary.textContent = "";
    missing.innerHTML = "";
    notice.textContent = "";

    try {
        const response = await fetch("/analyze-complaint", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ complaint })
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.message || "Analysis failed.");
        }

        mode.textContent = "Mode: " + data.mode;
        summary.textContent = data.summary;

        data.missing_information.forEach(item => {
            const li = document.createElement("li");
            li.textContent = item;
            missing.appendChild(li);
        });

        notice.textContent = data.notice;

    } catch (error) {
        mode.textContent = "Analysis unavailable";
        notice.textContent = error.message;
    }
}
async function analyzeComplaint() {
    const complaint = document.getElementById("complaint").value.trim();

    if (!complaint) {
        alert("Please enter the patient's complaint first.");
        return;
    }

    const resultBox = document.getElementById("analysisResult");
    const mode = document.getElementById("analysisMode");
    const summary = document.getElementById("analysisSummary");
    const missing = document.getElementById("missingInformation");
    const notice = document.getElementById("analysisNotice");

    resultBox.style.display = "block";
    mode.textContent = "Analyzing...";
    summary.textContent = "";
    missing.innerHTML = "";
    notice.textContent = "";

    try {
        const response = await fetch("/analyze-complaint", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ complaint })
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.message || "Analysis failed.");
        }

        mode.textContent = "Mode: " + data.mode;
        summary.textContent = data.summary;

        data.missing_information.forEach(item => {
            const li = document.createElement("li");
            li.textContent = item;
            missing.appendChild(li);
        });

        notice.textContent = data.notice;

    } catch (error) {
        mode.textContent = "Analysis unavailable";
        notice.textContent = error.message;
    }
}
async function classifyPriority() {
    const complaint = document.getElementById("complaint").value.trim();

    if (!complaint) {
        alert("Please enter the patient's complaint first.");
        return;
    }

    const resultBox = document.getElementById("priorityResult");
    const status = document.getElementById("priorityStatus");
    const flagsList = document.getElementById("priorityFlags");
    const notice = document.getElementById("priorityNotice");

    resultBox.style.display = "block";
    status.textContent = "Checking demo warning rules...";
    flagsList.innerHTML = "";
    notice.textContent = "";

    try {
        const response = await fetch("/classify-priority", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                complaint,
                oxygen: document.getElementById("oxygen").value || null,
                heartRate: document.getElementById("heartRate").value || null,
                respiratoryRate: document.getElementById("respiratoryRate").value || null
            })
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.message || "Unable to check warning flags.");
        }

        status.textContent = data.status;

        if (data.flags.length === 0) {
            const li = document.createElement("li");
            li.textContent = "No configured demo warning was triggered.";
            flagsList.appendChild(li);
        } else {
            data.flags.forEach(flag => {
                const li = document.createElement("li");
                li.textContent = flag;
                flagsList.appendChild(li);
            });
        }

        notice.textContent = data.notice;

    } catch (error) {
        status.textContent = "Assessment unavailable";
        notice.textContent = error.message;
    }
}
document.addEventListener("DOMContentLoaded", loadPatients);