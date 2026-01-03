// ------------------------------
// Global variable to store summary
// ------------------------------
let currentSummary = [];

// ------------------------------
// Generate Summary
// ------------------------------
async function generateSummary() {
    const caseId = document.getElementById("case_id").value.trim();
    const judgmentText = document.getElementById("judgment_text").value.trim();
    const summaryLength = document.getElementById("summary_length").value;

    if (!caseId && !judgmentText) {
        alert("Please enter a Case ID or paste a judgment text.");
        return;
    }

    try {
        const response = await fetch("/api/summarize", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                case_id: caseId,
                judgment_text: judgmentText,
                n_sentences: summaryLength
            })
        });

        const data = await response.json();

        if (!data.success) {
            alert("Failed to generate summary.");
            return;
        }

        currentSummary = data.summary;

        displaySummary(currentSummary);

    } catch (error) {
        console.error("Error:", error);
        alert("An error occurred while generating the summary.");
    }
}

// ------------------------------
// Display Summary on UI
// ------------------------------
function displaySummary(summary) {
    const summaryBox = document.getElementById("summaryBox");
    const summaryContent = document.getElementById("summaryContent");

    summaryContent.innerHTML = "";

    summary.forEach((sentence, index) => {
        const p = document.createElement("p");
        p.innerHTML = `<strong>${index + 1}.</strong> ${sentence}`;
        summaryContent.appendChild(p);
    });

    summaryBox.style.display = "block";
}

// ------------------------------
// Download Summary as PDF
// ------------------------------
async function downloadPDF() {
    if (currentSummary.length === 0) {
        alert("Please generate a summary first.");
        return;
    }

    const caseId = document.getElementById("case_id").value.trim();
    const summaryLength = document.getElementById("summary_length").value;

    try {
        const response = await fetch("/api/download_pdf", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                case_id: caseId,
                n_sentences: summaryLength,
                summary: currentSummary
            })
        });

        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);

        const a = document.createElement("a");
        a.href = url;
        a.download = "judgment_summary.pdf";
        document.body.appendChild(a);
        a.click();
        a.remove();

        window.URL.revokeObjectURL(url);

    } catch (error) {
        console.error("Error:", error);
        alert("An error occurred while downloading the PDF.");
    }
}
