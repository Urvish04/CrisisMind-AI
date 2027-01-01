# CrisisMind AI — REST API Design

Base URL (local): `http://127.0.0.1:8000/api/v1`

## 1. Authentication
| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | Register a new user |
| POST | `/auth/login` | Login and receive JWT access token |
| GET | `/auth/me` | Get current logged-in user profile (protected) |

## 2. Incident Management
| Method | Endpoint | Description |
|---|---|---|
| GET | `/incidents` | List incidents (supports search, filters, pagination) |
| GET | `/incidents/{id}` | Get full incident details |
| POST | `/incidents` | Create incident (protected) |
| PUT | `/incidents/{id}` | Update incident (protected) |
| DELETE | `/incidents/{id}` | Delete incident (protected / admin) |

### Query Filters for `GET /incidents`
- `disaster_type` (earthquake, flood, wildfire, storm, other)
- `country` / `region`
- `start_date`, `end_date`
- `min_severity`, `max_severity`
- `source`
- `q` (keyword search)
- `page`, `limit`

## 3. Reports
| Method | Endpoint | Description |
|---|---|---|
| GET | `/incidents/{id}/reports` | List reports linked to an incident |
| POST | `/incidents/{id}/reports` | Add a report to an incident |

## 4. Disaster Analytics
| Method | Endpoint | Description |
|---|---|---|
| GET | `/analytics/summary` | Total counts, category breakdown, severity distribution, data freshness |
| GET | `/analytics/trends` | Historical incident trends over time |

## 5. AI Assistant & RAG
| Method | Endpoint | Description |
|---|---|---|
| POST | `/ai/chat` | Ask a question; returns RAG answer with source citations |
| POST | `/ai/summarize/{incident_id}` | Generate AI summary for an incident |

## 6. Severity Assessment
| Method | Endpoint | Description |
|---|---|---|
| GET | `/incidents/{id}/severity` | Get transparent rule-based severity breakdown |
| POST | `/incidents/{id}/severity/recalculate` | Recalculate severity score |

## 7. Data Ingestion
| Method | Endpoint | Description |
|---|---|---|
| POST | `/ingestion/reliefweb` | Fetch & normalize ReliefWeb data |
| POST | `/ingestion/usgs` | Fetch & normalize USGS earthquake data |
| POST | `/ingestion/weather` | Fetch Open-Meteo context |
| GET | `/ingestion/logs` | View ingestion run logs |

## 8. System Health
| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check API, PostgreSQL, and Qdrant connectivity |