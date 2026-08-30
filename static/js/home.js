const searchForm = document.getElementById("destinationSearchForm");
const destinationInput = document.getElementById("destinationInput");
const toastMessage = document.getElementById("toastMessage");

function showToast(message) {
    if (!toastMessage) {
        alert(message);
        return;
    }

    toastMessage.textContent = message;
    toastMessage.classList.add("show");

    setTimeout(() => {
        toastMessage.classList.remove("show");
    }, 3500);
}

if (searchForm) {
    searchForm.addEventListener("submit", function(event) {
        event.preventDefault();

        const destinationName = destinationInput.value.trim();

        if (!destinationName) {
            showToast("Please enter a destination name or travel idea.");
            return;
        }

        window.location.href = "/search?query=" + encodeURIComponent(destinationName);
    });
}

const destinationButtons = document.querySelectorAll(".destination-button");

destinationButtons.forEach((button) => {
    button.addEventListener("click", () => {
        const destinationName = button.dataset.name;

        window.location.href = "/search?query=" + encodeURIComponent(destinationName);
    });
});

/* Popular destination cards */
const popularSimpleCards = document.querySelectorAll(".popular-simple-card");

popularSimpleCards.forEach((card) => {
    card.addEventListener("click", function () {
        const isLoggedIn = card.dataset.isLoggedIn;
        const detailUrl = card.dataset.detailUrl;

        if (isLoggedIn !== "true") {
            showToast("Please login to view full destination details.");
            return;
        }

        window.location.href = detailUrl;
    });
});

/* Personalized recommendation cards */
const recommendationCards = document.querySelectorAll(".recommendation-card");

recommendationCards.forEach((card) => {
    card.addEventListener("click", function () {
        window.location.href = card.dataset.detailUrl;
    });
});