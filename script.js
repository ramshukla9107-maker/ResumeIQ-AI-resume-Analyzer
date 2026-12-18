console.log("Resume IQ JavaScript Loaded!");
const analyzeBtn = document.getElementById("analyzeBtn");

analyzeBtn.addEventListener("click", async function () {
console.log("Analyze Button Clicked!");

const resume = document.getElementById("resumeFile").files[0];

const jobDescription = document.getElementById("jobDescription").value;

const message = document.getElementById("message");

if (!resume) {
    message.textContent = "Please upload your resume!";
    return;
}

if (!jobDescription.trim()) {
    message.textContent = "Please enter Job Description!";
    return;
}

const formData = new FormData();

formData.append("resume", resume);
formData.append("jobDescription", jobDescription);

message.textContent = "Analyzing your resume...";

analyzeBtn.disabled = true;

try {

    const response = await fetch("http://127.0.0.1:5000/analyze", {
        method: "POST",
        body: formData
    });

    const result = await response.json();

    if (!response.ok) {
        throw new Error(result.error);
    }

    console.log("AI Analysis:", result);

    message.textContent = "AI Analysis Completed!";

document.getElementById("resultSection").style.display = "block";

document.getElementById("resumeScore").textContent = result.resume_score + "/100";
document.getElementById("atsScore").textContent = result.ats_score + "/100";
document.getElementById("skillsMatch").textContent = result.skills_match + "%";

function showList(id, items) {
    const list = document.getElementById(id);
    list.innerHTML = "";

    items.forEach(item => {
        const li = document.createElement("li");
        li.textContent = item;
        list.appendChild(li);
    });
}

showList("strengths", result.strengths);
showList("weaknesses", result.weaknesses);
showList("missingSkills", result.missing_skills);
showList("suggestions", result.suggestions);

document.getElementById("summary").textContent = result.summary;

} catch (error) {

    console.error("Error:", error);

    message.textContent = "Error: " + error.message;

} finally {

    analyzeBtn.disabled = false;

}

});