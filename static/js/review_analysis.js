const reviewTextInput = document.getElementById("reviewTextInput");
const analyzeReviewButton = document.getElementById("analyzeReviewButton");
const reviewLoadingBox = document.getElementById("reviewLoadingBox");
const reviewResultBox = document.getElementById("reviewResultBox");

const finalSentimentBadge = document.getElementById("finalSentimentBadge");
const reviewSummaryText = document.getElementById("reviewSummaryText");

const positivePercent = document.getElementById("positivePercent");
const neutralPercent = document.getElementById("neutralPercent");
const negativePercent = document.getElementById("negativePercent");
const averageConfidence = document.getElementById("averageConfidence");

const keywordList = document.getElementById("keywordList");
const individualReviewList = document.getElementById("individualReviewList");

function showLoading() {
    reviewLoadingBox.style.display = "block";
    reviewResultBox.style.display = "none";
}

function hideLoading() {
    reviewLoadingBox.style.display = "none";
}

function capitalizeText(text) {
    if (!text) {
        return "";
    }

    return text.charAt(0).toUpperCase() + text.slice(1);
}

function renderReviewResults(data) {
    if (!data.success) {
        alert(data.message);
        return;
    }

    reviewResultBox.style.display = "block";

    const finalSentiment = data.final_sentiment;

    finalSentimentBadge.textContent = capitalizeText(finalSentiment);
    finalSentimentBadge.className = "review-final-sentiment " + finalSentiment;

    reviewSummaryText.textContent =
        `The AI model analyzed ${data.total_reviews} review(s). ` +
        `Overall sentiment is ${finalSentiment.toUpperCase()} with an average confidence of ${data.average_confidence}%.`;

    positivePercent.textContent = data.sentiment_percentages.positive + "%";
    neutralPercent.textContent = data.sentiment_percentages.neutral + "%";
    negativePercent.textContent = data.sentiment_percentages.negative + "%";
    averageConfidence.textContent = data.average_confidence + "%";

    keywordList.innerHTML = "";

    if (data.keywords && data.keywords.length > 0) {
        data.keywords.forEach((keyword) => {
            const span = document.createElement("span");
            span.textContent = `${keyword.word} (${keyword.count})`;
            keywordList.appendChild(span);
        });
    } else {
        keywordList.innerHTML = "<p>No keywords found.</p>";
    }

    individualReviewList.innerHTML = "";

    data.individual_results.forEach((item, index) => {
        const div = document.createElement("div");
        div.className = "single-review-result";

        div.innerHTML = `
            <div>
                <h3>Review ${index + 1}</h3>
                <p>${item.review_text}</p>
            </div>

            <div>
                <span class="single-sentiment ${item.sentiment}">
                    ${capitalizeText(item.sentiment)}
                </span>

                <small>${item.confidence}% confidence</small>
            </div>
        `;

        individualReviewList.appendChild(div);
    });
}

async function analyzeReviews() {
    const reviewText = reviewTextInput.value.trim();

    if (!reviewText) {
        alert("Please enter at least one review.");
        return;
    }

    showLoading();

    try {
        const response = await fetch("/api/review-analysis", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                review_text: reviewText
            })
        });

        const data = await response.json();

        hideLoading();
        renderReviewResults(data);

    } catch (error) {
        hideLoading();
        alert("Something went wrong while analyzing reviews.");
    }
}

analyzeReviewButton.addEventListener("click", analyzeReviews);