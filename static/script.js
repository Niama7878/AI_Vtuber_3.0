let configData = {};
let mediaRecorder;
let audioChunks = [];
let isRecording = false;
let isAiBusy = false;
let isShowingTempMsg = false; 

document.addEventListener("DOMContentLoaded", () => {
    loadConfig();
    setupSSE(); 
    setupAudioRecording();
});

async function loadConfig() {
    try {
        const res = await fetch("/api/config");
        const data = await res.json();
        
        configData = data.config;
        document.getElementById("role-text").value = data.role;
        
        document.getElementById("conf-lang").value = configData.language || "en";
        document.getElementById("conf-limit").value = configData.conversation_limit || 10;
        document.getElementById("conf-bili-url").value = configData.bili_live_url || "";
        document.getElementById("conf-yt-id").value = configData.yt_live_id || "";
        document.getElementById("conf-max-msg").value = configData.max_messages || 5;

    } catch (e) {
        logToTerminal("Error loading config: " + e, "error");
    }
}

async function saveConfig() {
    const newConfig = { ...configData };
    newConfig.language = document.getElementById("conf-lang").value;
    newConfig.conversation_limit = parseInt(document.getElementById("conf-limit").value);
    newConfig.bili_live_url = document.getElementById("conf-bili-url").value;
    newConfig.yt_live_id = document.getElementById("conf-yt-id").value;
    newConfig.max_messages = parseInt(document.getElementById("conf-max-msg").value);

    const roleText = document.getElementById("role-text").value;

    try {
        const res = await fetch("/api/config", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ config: newConfig, role: roleText })
        });
        if (res.ok) {
            logToTerminal("Configuration Saved successfully.");
        } else {
            logToTerminal("Failed to save configuration.");
        }
    } catch (e) {
        logToTerminal("Error saving: " + e, "error");
    }
}

async function toggleService(service) {
    const btn = document.getElementById(`btn-${service}`);
    const isRunning = btn.classList.contains("active");
    const action = isRunning ? "stop" : "start";

    btn.innerText = "Processing...";
    btn.disabled = true;

    try {
        const res = await fetch("/api/control", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ service: service, action: action })
        });
        const data = await res.json();
        if (data.status === "success") {
            logToTerminal(`Command sent: ${action.toUpperCase()} ${service.toUpperCase()}`);
        } else {
            logToTerminal(`Error: ${data.error}`);
            btn.disabled = false; 
        }
    } catch (e) {
        logToTerminal(`Request failed: ${e}`);
        btn.disabled = false;
    }
}

function setupSSE() {
    const evtSource = new EventSource("/api/events");
    
    evtSource.addEventListener("log", function(e) {
        if(e.data) logToTerminal(e.data);
    });

    evtSource.addEventListener("status", function(e) {
        try {
            const status = JSON.parse(e.data);
            updateStatusUI("bili", status.bili);
            updateStatusUI("yt", status.yt);
            
            isAiBusy = status.ai_busy;
            updateAiStatusUI();
        } catch (err) {
            console.error("Status parse error", err);
        }
    });
}

function updateStatusUI(service, isRunning) {
    const indicator = document.getElementById(`status-${service}`);
    const btn = document.getElementById(`btn-${service}`);

    btn.disabled = false;

    if (isRunning) {
        indicator.textContent = "ONLINE";
        indicator.classList.remove("offline");
        indicator.classList.add("online");
        
        btn.textContent = "Stop";
        btn.classList.add("active"); 
    } else {
        indicator.textContent = "OFFLINE";
        indicator.classList.remove("online");
        indicator.classList.add("offline");
        
        btn.textContent = "Start";
        btn.classList.remove("active"); 
    }
}

function updateAiStatusUI() {
    const btn = document.getElementById("record-btn");
    const statusTxt = document.getElementById("voice-status");
    
    if (isRecording || isShowingTempMsg) return;

    if (isAiBusy) {
        btn.disabled = true;
        btn.classList.add("disabled");
        statusTxt.textContent = "AI is Responding...";
    } else {
        btn.disabled = false;
        btn.classList.remove("disabled");
        statusTxt.textContent = "Tap to speak";
    }
}

function showTempStatus(message, duration = 2000) {
    const statusTxt = document.getElementById("voice-status");
    
    isShowingTempMsg = true; 
    statusTxt.textContent = message;

    setTimeout(() => {
        isShowingTempMsg = false;
        updateAiStatusUI(); 
    }, duration);
}

async function setBackendRecordState(action) {
    try {
        await fetch("/api/record/state", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ action: action }) 
        });
    } catch(e) {
        console.error("Failed to set record state:", e);
    }
}

function setupAudioRecording() {
    const btn = document.getElementById("record-btn");
    const cancelBtn = document.getElementById("cancel-btn");
    const statusTxt = document.getElementById("voice-status");

    if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
        navigator.mediaDevices.getUserMedia({ audio: true })
        .then(stream => {
            mediaRecorder = new MediaRecorder(stream);
            
            mediaRecorder.ondataavailable = e => {
                if (e.data.size > 0) audioChunks.push(e.data);
            };
        })
        .catch(err => {
            console.error("Mic access denied", err);
            statusTxt.textContent = "Mic Access Denied";
            btn.disabled = true;
        });
    } else {
        statusTxt.textContent = "Not Supported";
        btn.disabled = true;
    }

    const startRecording = async () => {
        if (!mediaRecorder || isAiBusy) return;
        
        await setBackendRecordState("lock");

        audioChunks = [];
        mediaRecorder.start();
        isRecording = true;
        
        btn.classList.add("recording");
        cancelBtn.classList.remove("hidden"); 
        statusTxt.textContent = "Recording...";
        
        btn.innerHTML = '<i class="fa-solid fa-stop"></i>';
    };

    const stopRecording = () => {
        if (!mediaRecorder || !isRecording) return;
        
        mediaRecorder.onstop = uploadAudio;
        mediaRecorder.stop();
    };

    const cancelRecording = async () => {
        if (!mediaRecorder || !isRecording) return;

        mediaRecorder.onstop = null; 
        mediaRecorder.stop();
        
        await setBackendRecordState("unlock");
        logToTerminal("Recording Cancelled.");

        resetUI(true); 
        showTempStatus("Cancelled", 1500); 
    };

    const resetUI = (skipTextUpdate = false) => {
        isRecording = false;
        btn.classList.remove("recording");
        cancelBtn.classList.add("hidden");
        btn.innerHTML = '<i class="fa-solid fa-microphone"></i>';
        
        if (!skipTextUpdate) {
            if(isAiBusy) {
                statusTxt.textContent = "AI is Responding...";
                btn.disabled = true;
                btn.classList.add("disabled");
            } else {
                statusTxt.textContent = "Processing..."; 
            }
        }
    };

    btn.onclick = () => {
        if (isRecording) {
            stopRecording();
        } else {
            startRecording();
        }
    };

    cancelBtn.onclick = (e) => {
        e.stopPropagation(); 
        cancelRecording();
    }
}

async function uploadAudio() {
    const statusTxt = document.getElementById("voice-status");
    const btn = document.getElementById("record-btn");
    const cancelBtn = document.getElementById("cancel-btn");
    
    isRecording = false;
    btn.classList.remove("recording");
    cancelBtn.classList.add("hidden");
    btn.innerHTML = '<i class="fa-solid fa-microphone"></i>';
    
    btn.disabled = true;
    btn.classList.add("disabled");
    
    isShowingTempMsg = true;
    statusTxt.textContent = "Sending...";

    const blob = new Blob(audioChunks, { type: "audio/webm" });
    const formData = new FormData();
    formData.append("audio_file", blob, "voice_input.webm");

    try {
        const res = await fetch("/api/chat/audio", {
            method: "POST",
            body: formData
        });
        
        if (res.ok) {
            showTempStatus("Sent!", 2000);
        } else {
            showTempStatus("Error Sending", 2000);
            logToTerminal("Audio upload failed", "error");
        }
    } catch (e) {
        showTempStatus("Error", 2000);
        logToTerminal("Network error sending audio: " + e, "error");
    } finally {
        await setBackendRecordState("unlock");
    }
}

function logToTerminal(msg, type="info") {
    const win = document.getElementById("log-window");
    const div = document.createElement("div");
    div.className = "log-entry";
    div.innerText = `> ${msg}`;
    if (type === "error") div.style.color = "#ff5555";
    
    win.appendChild(div);
    win.scrollTop = win.scrollHeight;
    
    if (win.childElementCount > 200) {
        win.removeChild(win.firstChild);
    }
}

function clearLogs() {
    document.getElementById("log-window").innerHTML = "";
}