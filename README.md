# Tourist Spot Information and Review Analysis System for Sri Lanka

## Project Description

The **Tourist Spot Information and Review Analysis System** is a web-based application designed to help tourists explore Sri Lanka. It leverages Artificial Intelligence (AI) and Natural Language Processing (NLP) to provide a centralized platform for destination discovery, multilingual search, and automated review analysis.

---

## Key Features

| Feature | Description | AI Technology Used |
|---------|-------------|---------------------|
| AI Semantic Search | Search for destinations using natural language queries in English, Sinhala, and Tamil. | LaBSE (Language-agnostic BERT Sentence Embedding) |
| OCR Image Search | Upload an image (e.g., a signboard) and the system extracts text to search for destinations. | Tesseract OCR |
| AI Review Sentiment Analysis | Automatically classifies user reviews as Positive, Neutral, or Negative. | TF-IDF + Logistic Regression |
| Personalized Recommendations | Suggests destinations based on user search history and favorites. | Content-Based Filtering |
| Sentiment Dashboard | Visualizes the sentiment distribution of reviews using interactive charts. | Chart.js |
| Admin Dashboard | Manage destinations, categories, and users. | Role-Based Access Control |
| Destination Information | Provides entry fees, opening hours, best visiting times, and detailed descriptions. | MongoDB |

---

## AI Models Used

| Model | Purpose |
|-------|---------|
| LaBSE (Multilingual Sentence Embedding) | Understands the meaning of search queries in multiple languages (109 languages, 768 dimensions). |
| Cosine Similarity | Ranks the best matching destinations based on vector similarity. |
| Tesseract OCR | Extracts text from uploaded images (signs, brochures) in English, Sinhala, and Tamil. |
| TF-IDF Vectorizer | Converts review text into numerical features for machine learning. |
| Logistic Regression | Classifies reviews as Positive, Neutral, or Negative. |
| Sentiment Analysis Pipeline | Combines TF-IDF and Logistic Regression into a single, efficient pipeline. |
| Language Detection Logic | Detects whether the user is searching in English, Sinhala, or Tamil. |

---

## Model Performance

| Metric | Logistic Regression | Multinomial Naive Bayes |
|--------|--------------------|-------------------------|
| Accuracy | 87.79% | 86.21% |
| Macro Precision | 0.877 | 0.869 |
| Macro Recall | 0.875 | 0.856 |
| Macro F1-Score | 0.876 | 0.859 |
| Winner | Selected | - |

### Classification Report (Logistic Regression)

| Sentiment | Precision | Recall | F1-Score | Support |
|-----------|-----------|--------|----------|---------|
| Negative | 0.92 | 0.86 | 0.89 | 226 |
| Neutral | 0.80 | 0.85 | 0.83 | 212 |
| Positive | 0.91 | 0.92 | 0.91 | 258 |

---

## System Architecture

The system follows a Three-Tier Architecture:
