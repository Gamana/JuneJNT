(function () {
    "use strict";

    const root = document.getElementById("jobify-chatbot");
    if (!root) return;

    const role = root.dataset.role;
    const storageKey = "jobify-chatbot-" + role;
    const toggle = document.getElementById("jobify-chatbot-toggle");
    const windowElement = document.getElementById("jobify-chatbot-window");
    const messagesElement = document.getElementById("jobify-chatbot-messages");
    const suggestionsElement = document.getElementById("jobify-chatbot-suggestions");
    const form = document.getElementById("jobify-chatbot-form");
    const input = document.getElementById("jobify-chatbot-input");
    const roleLabel = document.getElementById("jobify-chatbot-role-label");

    const suggestions = role === "ADMIN" ? [
        "How many jobs are currently posted?",
        "Which job has the highest applications?",
        "Show inactive job postings",
    ] : [
        "Find Python Developer jobs",
        "Show freshers jobs with Java skills",
        "What is my application status?",
    ];

    function getCookie(name) {
        const match = document.cookie.match(new RegExp("(?:^|; )" + name + "=([^;]*)"));
        return match ? decodeURIComponent(match[1]) : "";
    }

    function saveMessages(messages) {
        sessionStorage.setItem(storageKey, JSON.stringify(messages));
    }

    function loadMessages() {
        try {
            return JSON.parse(sessionStorage.getItem(storageKey) || "[]");
        } catch (error) {
            console.error("Unable to restore chatbot history.", error);
            return [];
        }
    }

    function addMessage(sender, text) {
        const element = document.createElement("div");
        element.className = "jobify-chatbot-message " + sender;
        element.textContent = text;
        messagesElement.appendChild(element);
        messagesElement.scrollTop = messagesElement.scrollHeight;
    }

    function renderMessages(messages) {
        messagesElement.innerHTML = "";
        messages.forEach(function (message) {
            addMessage(message.sender, message.text);
        });
        if (messages.length === 0) {
            const welcome = role === "ADMIN"
                ? "Welcome, Admin. I can help with job statistics, applications, and job management."
                : "Welcome! I can help you find jobs, check eligibility, and track your applications.";
            addMessage("bot", welcome);
        }
    }

    function renderSuggestions() {
        suggestionsElement.innerHTML = "";
        suggestions.forEach(function (suggestion) {
            const button = document.createElement("button");
            button.type = "button";
            button.textContent = suggestion;
            button.addEventListener("click", function () {
                input.value = suggestion;
                form.dispatchEvent(new Event("submit", { bubbles: true, cancelable: true }));
            });
            suggestionsElement.appendChild(button);
        });
    }

    async function sendMessage(message) {
        const messages = loadMessages();
        messages.push({ sender: "user", text: message });
        saveMessages(messages);
        addMessage("user", message);

        const typing = document.createElement("div");
        typing.className = "jobify-chatbot-typing";
        typing.textContent = "Jobify Assistant is typing...";
        messagesElement.appendChild(typing);

        try {
            const response = await fetch("/api/chatbot/message", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": getCookie("csrftoken"),
                },
                credentials: "same-origin",
                body: JSON.stringify({ message: message }),
            });
            const payload = await response.json();
            typing.remove();
            if (!payload.success) {
                throw new Error(payload.error || "Unable to contact the assistant.");
            }
            const updatedMessages = loadMessages();
            updatedMessages.push({ sender: "bot", text: payload.response });
            saveMessages(updatedMessages);
            addMessage("bot", payload.response);
        } catch (error) {
            typing.remove();
            addMessage("bot", error.message);
        }
    }

    toggle.addEventListener("click", function () {
        windowElement.hidden = false;
        toggle.hidden = true;
        input.focus();
    });

    document.getElementById("jobify-chatbot-close").addEventListener("click", function () {
        windowElement.hidden = true;
        toggle.hidden = false;
    });

    document.getElementById("jobify-chatbot-clear").addEventListener("click", async function () {
        sessionStorage.removeItem(storageKey);
        renderMessages([]);
        try {
            await fetch("/api/chatbot/clear", {
                method: "POST",
                headers: { "X-CSRFToken": getCookie("csrftoken") },
                credentials: "same-origin",
            });
        } catch (error) {
            addMessage("bot", "Chat cleared locally, but server history could not be cleared.");
            console.error("Unable to clear chatbot server history.", error);
        }
    });

    form.addEventListener("submit", function (event) {
        event.preventDefault();
        const message = input.value.trim();
        if (!message) return;
        input.value = "";
        sendMessage(message);
    });

    input.addEventListener("keydown", function (event) {
        if (event.key === "Enter" && !event.shiftKey) {
            event.preventDefault();
            form.dispatchEvent(new Event("submit", { bubbles: true, cancelable: true }));
        }
    });

    roleLabel.textContent = role === "ADMIN" ? "Admin assistant" : "Job seeker assistant";
    renderMessages(loadMessages());
    renderSuggestions();
})();
