# CrisisMind AI — Requirements

## Functional Requirements
- User registration and login (JWT authentication).
- Incident collection from real-world sources (ReliefWeb, USGS, Open-Meteo).
- Incident search and filtering (by type, date, region, severity, source, keyword).
- Interactive global map with markers and popups.
- AI assistant using RAG (Qdrant + DeepSeek) with source citations.
- Transparent severity assessment.
- Incident analytics and dashboard charts.
- Incident details page with original source links and AI summary.

## Non-functional Requirements
- **Security**: JWT auth, hashed passwords, API key protection, input validation.
- **Reliability**: Error handling, retry logic for external APIs, fallback AI responses.
- **Scalability**: Modular FastAPI structure, container-ready with Docker.
- **Performance**: Efficient queries, pagination, indexed database columns, vector search via Qdrant.
- **Accessibility**: Responsive UI, clear contrast, semantic HTML.
- **Maintainability**: Clean folder structure, documented code, migration support.
- **Data Accuracy**: Preserve original source metadata, normalize dates/categories/coordinates, never fabricate facts.