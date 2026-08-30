const aiSearchForm = document.getElementById("aiSearchForm");
const aiSearchInput = document.getElementById("aiSearchInput");
const loadingBox = document.getElementById("loadingBox");
const answerCard = document.getElementById("answerCard");
const aiAnswer = document.getElementById("aiAnswer");
const detectedLanguage = document.getElementById("detectedLanguage");
const resultsHeader = document.getElementById("resultsHeader");
const resultsGrid = document.getElementById("resultsGrid");
const exampleButtons = document.querySelectorAll(".examples button");
const ocrImageInput = document.getElementById("ocrImageInput");
const ocrStatus = document.getElementById("ocrStatus");

/*
    Auto resize textarea.
    Important:
    - Minimum height stays 48px.
    - Maximum height stays 150px.
    - OCR and AI Search buttons will not stretch.
*/
function autoResizeSearchInput() {
    if (!aiSearchInput) {
        return;
    }

    const minHeight = 48;
    const maxHeight = 150;

    aiSearchInput.style.height = minHeight + "px";

    const newHeight = Math.min(aiSearchInput.scrollHeight, maxHeight);

    aiSearchInput.style.height = Math.max(newHeight, minHeight) + "px";

    if (aiSearchInput.scrollHeight > maxHeight) {
        aiSearchInput.style.overflowY = "auto";
    } else {
        aiSearchInput.style.overflowY = "hidden";
    }
}

if (aiSearchInput) {
    aiSearchInput.addEventListener("input", autoResizeSearchInput);

    aiSearchInput.addEventListener("keydown", function(event) {
        if (event.key === "Enter" && !event.shiftKey) {
            event.preventDefault();

            if (aiSearchForm) {
                aiSearchForm.requestSubmit();
            }
        }
    });

    window.addEventListener("load", autoResizeSearchInput);
}

function userIsLoggedIn() {
    return typeof IS_USER_LOGGED_IN !== "undefined" && IS_USER_LOGGED_IN === "true";
}

function showLoading() {
    if (loadingBox) {
        loadingBox.style.display = "block";
    }

    if (answerCard) {
        answerCard.style.display = "none";
    }

    if (resultsHeader) {
        resultsHeader.style.display = "none";
    }

    if (resultsGrid) {
        resultsGrid.innerHTML = "";
    }
}

function hideLoading() {
    if (loadingBox) {
        loadingBox.style.display = "none";
    }
}

function shortText(text, length = 260) {
    if (!text) {
        return "No description available.";
    }

    if (text.length > length) {
        return text.substring(0, length) + "...";
    }

    return text;
}

function safeValue(value) {
    if (!value) {
        return "Not available";
    }

    return value;
}

function showMessage(message) {
    alert(message);
}

function showOCRStatus(message, type = "info") {
    if (!ocrStatus) {
        return;
    }

    ocrStatus.textContent = message;
    ocrStatus.className = "ocr-status " + type;
    ocrStatus.style.display = "block";
}

function redirectToLoginWithMessage() {
    showMessage("Please login to view full destination details.");
    window.location.href = "/login";
}

async function addToFavorites(destinationId, buttonElement) {
    if (!destinationId) {
        showMessage("Destination ID is missing.");
        return;
    }

    if (!userIsLoggedIn()) {
        showMessage("Please login before adding favorites.");
        window.location.href = "/login";
        return;
    }

    try {
        const response = await fetch("/api/favorites/add", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                destination_id: destinationId
            })
        });

        const data = await response.json();

        if (data.requires_login) {
            showMessage(data.message);
            window.location.href = "/login";
            return;
        }

        if (data.success) {
            buttonElement.textContent = "❤️ Favorited";
            buttonElement.classList.add("favorited");
            buttonElement.disabled = true;
        }

        showMessage(data.message);

    } catch (error) {
        showMessage("Something went wrong while adding favorite.");
    }
}

function renderResults(data) {
    if (!answerCard || !aiAnswer || !detectedLanguage || !resultsHeader || !resultsGrid) {
        return;
    }

    answerCard.style.display = "block";
    aiAnswer.textContent = data.message;
    detectedLanguage.textContent = "Detected language: " + data.language_name;

    if (!data.success || !data.results || data.results.length === 0) {
        resultsHeader.style.display = "none";
        resultsGrid.innerHTML = "";
        return;
    }

    resultsHeader.style.display = "block";
    resultsGrid.innerHTML = "";

    data.results.forEach((place) => {
        const card = document.createElement("div");
        card.className = "result-card clickable-card";
        card.dataset.detailUrl = `/destination/${place.mongo_id}`;

        card.innerHTML = `
            <div class="result-image">
                ${
                    place.image_url
                        ? `<img src="${place.image_url}" alt="${place.image_alt_text || place.destination_name}">`
                        : `<div class="favorite-placeholder">${place.destination_name}</div>`
                }
            </div>

            <div class="result-content">
                <div class="result-top">
                    <h3>${place.destination_name}</h3>
                    <span class="score-badge">${place.similarity_score}% match</span>
                </div>

                <p class="meta">${place.location}, ${place.district}</p>

                <span class="category">${place.category}</span>

                <p class="description">
                    ${shortText(place.description)}
                </p>

                <div class="info-grid">
                    <div class="info-box">
                        <strong>Best Time</strong>
                        <span>${safeValue(place.best_visiting_time)}</span>
                    </div>

                    <div class="info-box">
                        <strong>Open Time</strong>
                        <span>${safeValue(place.in_time)} - ${safeValue(place.out_time)}</span>
                    </div>

                    <div class="info-box">
                        <strong>Local Fee</strong>
                        <span>${safeValue(place.entry_fee_local)}</span>
                    </div>

                    <div class="info-box">
                        <strong>Foreign Fee</strong>
                        <span>${safeValue(place.entry_fee_foreign)}</span>
                    </div>
                </div>

                <div class="tips-box">
                    <strong>Practical Tips</strong>
                    <p>${shortText(place.practical_tips, 180)}</p>
                </div>

                <div class="result-actions">
                    ${place.map_url ? `<a class="map-link" href="${place.map_url}" target="_blank">Open Map</a>` : ""}

                    <button
                        type="button"
                        class="favorite-button"
                        data-destination-id="${place.mongo_id}"
                    >
                        🤍 Add Favorite
                    </button>
                </div>
            </div>
        `;

        resultsGrid.appendChild(card);
    });

    const cards = document.querySelectorAll(".clickable-card");

    cards.forEach((card) => {
        card.addEventListener("click", function(event) {
            const clickedInteractiveElement = event.target.closest("a, button, form");

            if (clickedInteractiveElement) {
                return;
            }

            if (!userIsLoggedIn()) {
                redirectToLoginWithMessage();
                return;
            }

            window.location.href = card.dataset.detailUrl;
        });
    });

    const favoriteButtons = document.querySelectorAll(".favorite-button");

    favoriteButtons.forEach((button) => {
        button.addEventListener("click", function(event) {
            event.stopPropagation();

            const destinationId = button.dataset.destinationId;

            addToFavorites(destinationId, button);
        });
    });
}

async function performSearch(query) {
    if (!query.trim()) {
        alert("Please enter your search query.");
        return;
    }

    showLoading();

    try {
        const response = await fetch("/api/nlp-search", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                query: query,
                top_k: 10
            })
        });

        const data = await response.json();

        hideLoading();
        renderResults(data);

    } catch (error) {
        hideLoading();

        if (answerCard) {
            answerCard.style.display = "block";
        }

        if (aiAnswer) {
            aiAnswer.textContent = "Something went wrong. Please check your Flask server and MongoDB connection.";
        }

        if (detectedLanguage) {
            detectedLanguage.textContent = "";
        }

        if (resultsHeader) {
            resultsHeader.style.display = "none";
        }

        if (resultsGrid) {
            resultsGrid.innerHTML = "";
        }
    }
}

async function performOCR(file) {
    if (!file) {
        return;
    }

    const allowedTypes = [
        "image/png",
        "image/jpeg",
        "image/jpg",
        "image/webp",
        "image/bmp"
    ];

    if (!allowedTypes.includes(file.type)) {
        showOCRStatus("Please upload a valid image file.", "error");
        return;
    }

    showOCRStatus("OCR is reading the image. Please wait...", "loading");

    const formData = new FormData();
    formData.append("ocr_image", file);

    try {
        const response = await fetch("/api/ocr/extract", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!data.success) {
            showOCRStatus(data.message, "error");
            return;
        }

        aiSearchInput.value = data.text;
        autoResizeSearchInput();

        showOCRStatus("OCR text detected and added to the search bar.", "success");

        aiSearchInput.focus();

    } catch (error) {
        showOCRStatus("OCR failed. Please try again.", "error");
    }
}

if (ocrImageInput) {
    ocrImageInput.addEventListener("change", function() {
        const file = ocrImageInput.files[0];

        performOCR(file);

        ocrImageInput.value = "";
    });
}

if (aiSearchForm) {
    aiSearchForm.addEventListener("submit", function(event) {
        event.preventDefault();

        const query = aiSearchInput.value.trim();

        performSearch(query);
    });
}

exampleButtons.forEach((button) => {
    button.addEventListener("click", () => {
        const query = button.dataset.query;

        aiSearchInput.value = query;
        autoResizeSearchInput();
        performSearch(query);
    });
});

window.addEventListener("load", () => {
    autoResizeSearchInput();

    if (!aiSearchInput) {
        return;
    }

    const initialQuery = aiSearchInput.value.trim();

    if (initialQuery) {
        performSearch(initialQuery);
    }
});