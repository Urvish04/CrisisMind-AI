# CrisisMind AI — Database ER Diagram (PostgreSQL)

## Entities and Relationships

```text
Users (1) ──────< (N) Reports
Users (1) ──────< (N) SavedSearches (optional)

DataSources (1) ──────< (N) Reports
DataSources (1) ──────< (N) Incidents

Incidents (1) ──────< (N) Reports
Incidents (1) ──────< (N) IncidentUpdates
Incidents (1) ──────< (N) AIAnalyses

Incidents (N) >────── (1) DataSources (primary source)