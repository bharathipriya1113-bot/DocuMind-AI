
const pdfFile = document.getElementById("pdfFile");
const uploadStatus = document.getElementById("uploadStatus");
const questionInput = document.getElementById("questionInput");
const chatArea = document.getElementById("chatArea");

let pdfUploaded = false;

// Display chat messages
function addMessage(message, type) {
    const welcome = chatArea.querySelector(".welcome");

    if (welcome) {
        welcome.remove();
    }

    const messageDiv = document.createElement("div");
    messageDiv.classList.add("message");

    if (type === "user") {
        messageDiv.classList.add("user-message");
    } else {
        messageDiv.classList.add("bot-message");
    }

    messageDiv.textContent = message;
    chatArea.appendChild(messageDiv);

    chatArea.scrollTop = chatArea.scrollHeight;
}

// Upload PDF
async function uploadPDF() {
    const file = pdfFile.files[0];

    if (!file) {
        uploadStatus.textContent = "Please select a PDF file.";
        return;
    }

    const formData = new FormData();
    formData.append("file", file);

    uploadStatus.textContent = "Uploading PDF...";

    try {
        const response = await fetch("/upload", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            pdfUploaded = false;
            uploadStatus.textContent = data.error || "Upload failed.";
            return;
        }

        pdfUploaded = true;
        uploadStatus.textContent =
            "✅ " + data.filename + " uploaded successfully!";

    } catch (error) {
        pdfUploaded = false;
        uploadStatus.textContent =
            "Unable to connect to the backend.";
        console.error(error);
    }
}

// Ask question from uploaded PDF
async function askQuestion() {
    const question = questionInput.value.trim();

    if (!pdfUploaded) {
        addMessage("Please upload a PDF first.", "bot");
        return;
    }

    if (!question) {
        return;
    }

    addMessage(question, "user");
    questionInput.value = "";

    addMessage("Thinking... Please wait.", "bot");

    const loadingMessage = chatArea.lastElementChild;

    try {
        const response = await fetch("/ask", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                question: question
            })
        });

        const data = await response.json();

        loadingMessage.textContent =
            data.answer || data.error || "No response received.";

    } catch (error) {
        loadingMessage.textContent =
            "Unable to connect to the backend.";
        console.error(error);
    }
}

// Send question when Enter is pressed
questionInput.addEventListener("keydown", function(event) {
    if (event.key === "Enter") {
        askQuestion();
    }
});
