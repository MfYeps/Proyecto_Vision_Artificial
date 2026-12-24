

const API_URL = "http://127.0.0.1:5000";

// ==========================================
// 1. ELEMENTOS DE LA INTERFAZ
// ==========================================

// Cámara
const cameraStream = document.getElementById("camera-stream");
const videoPlaceholder = document.getElementById("video-placeholder");
const cameraStatus = document.getElementById("camera-status");

// Chat
const chatForm = document.getElementById("chat-form");
const chatInput = document.getElementById("chat-input");
const chatMessages = document.getElementById("chat-messages");
const sendButton = document.getElementById("send-button");

// Información del robot
const robotState = document.getElementById("robot-state");
const objectCount = document.getElementById("object-count");
const currentDestination = document.getElementById("current-destination");

// Variables de control
let videoActive = false;
let sendingMessage = false;


// ==========================================
// 2. ESTADO DE LA CÁMARA
// ==========================================

async function checkCamera() {
    try {
        // Solo hacemos una petición rápida tipo HEAD o GET simple 
        // a la raíz o a una ruta de estado para saber si Flask está vivo
        const response = await fetch(`${API_URL}/api/agent/text`, { method: "OPTIONS" }); 

        if (response.ok) {
            cameraStatus.textContent = "EN VIVO";
            cameraStatus.classList.add("connected");

            if (!videoActive) {
                videoActive = true;
                // Asignamos la ruta directa para que el navegador maneje los bytes del video
                cameraStream.src = `${API_URL}/api/camera/video_feed`;
                cameraStream.style.display = "block";
                videoPlaceholder.style.display = "none";
            }
        } else {
            disconnectCamera();
        }
    } catch (error) {
        disconnectCamera();
    }
}


// ==========================================
// 3. DESCONEXIÓN DE LA CÁMARA
// ==========================================

function disconnectCamera() {

    videoActive = false;

    cameraStream.removeAttribute("src");

    cameraStream.style.display = "none";
    videoPlaceholder.style.display = "flex";

    cameraStatus.textContent = "SIN CONEXIÓN";
    cameraStatus.classList.remove("connected");
}


// Si el navegador no puede cargar el video
cameraStream.onerror = function() {

    disconnectCamera();

};


// Consultar la cámara cada 2 segundos
checkCamera();

setInterval(checkCamera, 2000);


// ==========================================
// 4. MOSTRAR MENSAJES EN EL CHAT
// ==========================================

function addMessage(text, type) {

    const message = document.createElement("div");

    message.classList.add(
        "message",
        type === "user"
            ? "user-message"
            : "assistant-message"
    );

    // textContent evita interpretar mensajes como HTML
    message.textContent = text;

    chatMessages.appendChild(message);

    // Desplazar automáticamente al último mensaje
    chatMessages.scrollTop = chatMessages.scrollHeight;
}


// ==========================================
// 5. ACTUALIZAR ESTADO DEL ROBOT
// ==========================================

function updateRobotState(state) {

    if (!state) {
        return;
    }

    robotState.textContent = state;

}


// ==========================================
// 6. ACTUALIZAR INFORMACIÓN DEL ROBOT
// ==========================================

function updateRobotInfo(data) {

    // Estado del robot
    if (data.robot_state !== undefined) {
        updateRobotState(data.robot_state);
    }

    // Cantidad de objetos identificados
    if (Array.isArray(data.detected_objects)) {
        objectCount.textContent =
            data.detected_objects.length;
    }

    // Destino actual
    if (data.current_destination !== undefined) {

        currentDestination.textContent =
            data.current_destination || "Ninguno";
    }

}


// ==========================================
// 7. ENVIAR MENSAJES AL BACKEND
// ==========================================

async function sendMessage(prompt) {

    const response = await fetch(
        `${API_URL}/api/agent/text`,
        {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                prompt: prompt
            })
        }
    );

    const data = await response.json();

       if (!response.ok || !data.ok) {

        throw new Error(
            data.error ||
            data.message ||
            "No se pudo obtener una respuesta."
        );

    }
    return data;
}


// ==========================================
// 8. PROCESAR MENSAJES DEL CHAT
// ==========================================

chatForm.addEventListener(
    "submit",
    async function(event) {

        event.preventDefault();

        // Evitar enviar varias solicitudes simultáneas
        if (sendingMessage) {
            return;
        }

        const prompt = chatInput.value.trim();

        if (!prompt) {
            return;
        }

        // Mostrar mensaje del usuario
        addMessage(prompt, "user");

        // Limpiar entrada
        chatInput.value = "";

        // Bloquear envío mientras responde el backend
        sendingMessage = true;
        sendButton.disabled = true;
        chatInput.disabled = true;

        try {

            // Enviar mensaje a Flask
            const data = await sendMessage(prompt);

            // Mostrar respuesta de la IA o del backend
            addMessage(data.response, "assistant");

            // Actualizar indicadores del robot
            updateRobotInfo(data);

        } catch (error) {

            console.error(
                "Error al consultar el asistente:",
                error
            );

            addMessage(
                "No fue posible obtener una respuesta: " +
                error.message,
                "assistant"
            );

        } finally {

            // Habilitar nuevamente el chat
            sendingMessage = false;
            sendButton.disabled = false;
            chatInput.disabled = false;

            chatInput.focus();

        }

    }
);
