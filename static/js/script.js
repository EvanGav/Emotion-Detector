const emotionMap = {
    angry: "Angry",
    disgust: "Disgust",
    fear: "Fear",
    happy: "Happy",
    sad: "Sad",
    surprise: "Surprise",
    neutral: "Neutral"
};

let currentBase64 = null;

const fileInput = document.getElementById("file-input");
// When user selects a file, read it as base64 and show preview
fileInput.addEventListener("change", (e) => {
    const file = e.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = (ev) => {
        currentBase64 = ev.target.result;

        const preview = document.getElementById("preview");
        const placeholder = document.getElementById("placeholder-text");
        // Show preview and hide placeholder
        preview.src = currentBase64;
        preview.style.display = "block";
        placeholder.style.display = "none";

        document.getElementById("btn-analyze").disabled = false;
    };
    reader.readAsDataURL(file);
});


document.getElementById("btn-analyze").addEventListener("click", async () => {
    if (!currentBase64) {
        alert("Please select an image.");
        return;
    }

    // Disable button and show loading state
    const btn = document.getElementById("btn-analyze");
    btn.disabled = true;
    btn.textContent = "Analyzing...";

    try {
        // Send the base64 image to the server for analysis
        const res = await fetch("/analyze", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ image_base64: currentBase64 })
        });

        const data = await res.json();
        // If analysis is successful, show results. Otherwise, show error message.
        if (data.success) {
            showResults(data);
        } else {
            alert("Error : " + (data.error || "Unable to analyze the image"));
        }
    } 
    catch (err) {
        alert("Connection error : " + err.message);
    }
    // Re-enable button and reset text 
    finally {
        btn.textContent = "Analyze Emotion";
        btn.disabled = false;
    }
});

function showResults(data) {
    // Hide upload section and show results section
    document.getElementById("upload-section").classList.add("d-none");
    document.getElementById("results").classList.remove("d-none");
    // Set the analyzed image (can be the same as preview or a processed version from the server)
    document.getElementById("result-image").src = currentBase64;
    // Show dominant emotion with its score
    const dominantEl = document.getElementById("dominant");
    const emotionName = emotionMap[data.dominant_emotion] || data.dominant_emotion;
    dominantEl.textContent = `${emotionName} (${data.dominant_score}%)`;
    dominantEl.className = `badge fs-3 py-3 px-5 ${data.dominant_emotion}`;
    
    const list = document.getElementById("emotions-list");
    list.innerHTML = "";

    const sorted = Object.entries(data.all_emotions) // Convert emotion scores to array of [emotion, score]
        .sort((a, b) => b[1] - a[1]);
    // For each emotion, create a bar with its name and percentage
    sorted.forEach(([emotion, score]) => {
        const name = emotionMap[emotion] || emotion;
        const html = `
            <div class="emotion-item">
                <div class="emotion-bar ${emotion}" style="width: ${score}%">
                    <div class="emotion-name">${name}</div>
                    <div class="emotion-percentage">${Math.round(score)}%</div>
                </div>
            </div>`;
        list.innerHTML += html;
    });
}

// When user clicks "Upload" button, reset everything to allow a new analysis
document.getElementById("btn-upload").addEventListener("click", () => {
    document.getElementById("upload-section").classList.remove("d-none");
    document.getElementById("results").classList.add("d-none");
    // Reset preview and placeholder
    const preview = document.getElementById("preview");
    const placeholder = document.getElementById("placeholder-text");

    preview.style.display = "none";
    placeholder.style.display = "block";

    currentBase64 = null;
    document.getElementById("file-input").value = "";   // Reset the file input
    document.getElementById("btn-analyze").disabled = true;
});