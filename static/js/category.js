const clickableCards = document.querySelectorAll(".clickable-card");
const favoriteButtons = document.querySelectorAll(".favorite-button");

function showMessage(message) {
    alert(message);
}

clickableCards.forEach((card) => {
    card.addEventListener("click", function (event) {
        const clickedInteractiveElement = event.target.closest("a, button, form");

        if (clickedInteractiveElement) {
            return;
        }

        window.location.href = card.dataset.detailUrl;
    });
});

async function addToFavorites(destinationId, buttonElement) {
    if (!destinationId) {
        showMessage("Destination ID is missing.");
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

favoriteButtons.forEach((button) => {
    button.addEventListener("click", function () {
        const destinationId = button.dataset.destinationId;

        addToFavorites(destinationId, button);
    });
});