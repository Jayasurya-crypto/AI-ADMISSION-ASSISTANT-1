
const userInput = document.getElementById("userInput");
const sendBtn = document.getElementById("sendBtn");
const chatMessages = document.getElementById("chatMessages");

// Display messages
function addMessage(message, className) {
    const div = document.createElement("div");
    div.className = className;
    div.textContent = message;

    chatMessages.appendChild(div);
    chatMessages.scrollTop = chatMessages.scrollHeight;

    return div;
}

// Send message to AI
async function sendMessage() {
    const question = userInput.value.trim();

    if (!question || sendBtn.disabled) {
        return;
    }

    addMessage(question, "user-message");
    userInput.value = "";

    const loading = addMessage("Thinking...", "bot-message");

    sendBtn.disabled = true;

    try {
        const response = await fetch("/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                question: question
            })
        });

        const data = await response.json();

        if (!response.ok) {
            loading.textContent =
                "I'm unable to generate an answer right now. Please try again in a moment.";
        } else {
            loading.textContent =
                data.answer ||
                "I couldn't find an answer. Please try asking differently.";
        }

    } catch (error) {
        loading.textContent =
            "Unable to connect right now. Please check your internet connection and try again.";

        console.error("Chat error:", error);

    } finally {
        sendBtn.disabled = false;
        userInput.focus();
    }
}

// Send button click
sendBtn.addEventListener("click", sendMessage);

// Enter key
userInput.addEventListener("keydown", function(event) {
    if (event.key === "Enter") {
        sendMessage();
    }
});
