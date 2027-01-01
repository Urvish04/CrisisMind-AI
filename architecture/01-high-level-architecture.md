# CrisisMind AI — High-Level System Architecture

## Data Flow

```text
External Disaster Sources
(ReliefWeb API, USGS Earthquake API, Open-Meteo API, OpenStreetMap)
          |
          v
   Data Collection Layer
   (Python ingestion scripts / FastAPI scheduler)
          |
          v
   Data Processing Layer
   (Cleaning, Normalization, Validation, Deduplication)
          |
          v
     FastAPI Backend
   (Auth, CRUD APIs, Business Logic, Severity Engine)
          |
     +----+------+
     |           |
     v           v
PostgreSQL    Qdrant Vector DB
(Structured   (Incident text embeddings
 records)      via Sentence Transformers)
     |           |
     +-----+-----+
           |
     AI Intelligence Engine
   (RAG pipeline + DeepSeek LLM + Source Citations)
           |
           v
     React Frontend (Vite)
   (Dashboard, Leaflet Map, Analytics, AI Chat, Incident Explorer)
           |
           v
     End User Browser