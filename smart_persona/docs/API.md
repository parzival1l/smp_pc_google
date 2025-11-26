# API Documentation

## Base URL
`http://localhost:8000`

## Authentication
Currently no authentication required (development mode).

---

## Conversations

### Ask a Persona

Start a conversation with a single persona.

**Endpoint:** `POST /conversations/ask`

**Request Body:**
```json
{
  "persona_id": "persona_123",
  "question": "What do you think about remote work?",
  "session_id": "optional_session_id"
}
```

**Response:**
```json
{
  "session_id": "abc-123",
  "response": "I really enjoy remote work because it gives me flexibility...",
  "confidence": 0.85,
  "question_type": "opinion",
  "metadata": {
    "constraints_applied": 3,
    "retries": 0
  }
}
```

---

## Focus Groups

### Run Focus Group

Simulate a focus group discussion with multiple personas.

**Endpoint:** `POST /focus-groups/run`

**Request Body:**
```json
{
  "persona_ids": ["persona_1", "persona_2", "persona_3"],
  "questions": [
    "What are your thoughts on sustainable products?",
    "Would you pay more for eco-friendly options?"
  ],
  "session_name": "Sustainability Discussion"
}
```

**Response:**
```json
{
  "session_id": "fg_456",
  "transcript": [
    {
      "speaker": "Facilitator",
      "type": "question",
      "content": "What are your thoughts on sustainable products?",
      "timestamp": "2025-11-26T13:00:00Z"
    },
    {
      "speaker": "Persona A",
      "type": "response",
      "content": "I think sustainability is very important...",
      "stance": "positive",
      "timestamp": "2025-11-26T13:00:05Z"
    }
  ],
  "summary": "The group showed strong support for sustainable products...",
  "participant_count": 3,
  "question_count": 2,
  "insights": [
    "Consensus on willingness to pay premium for sustainability",
    "Younger participants more environmentally conscious"
  ]
}
```

---

## Calibration

### Run Calibration Study

Compare synthetic personas against historical human data.

**Endpoint:** `POST /calibration/run`

**Request Body:**
```json
{
  "study_id": "coffee_preferences_2024",
  "persona_ids": ["persona_1", "persona_2", "persona_3", "persona_4", "persona_5"]
}
```

**Response:**
```json
{
  "report": {
    "study_id": "coffee_preferences_2024",
    "run_id": "run_1732644123",
    "timestamp": "2025-11-26T13:00:00Z",
    "overall_score": 0.82,
    "semantic_similarity": 0.82,
    "distribution_match": 0.0,
    "sample_size": 5,
    "details": {
      "question_results": [
        {
          "question": "Do you prefer coffee or tea?",
          "semantic_similarity": 0.82,
          "synthetic_responses": ["I prefer coffee...", "Tea is my favorite..."]
        }
      ]
    }
  },
  "markdown_summary": "# Calibration Report...\n"
}
```

---

## Health Check

### Check API Status

**Endpoint:** `GET /health`

**Response:**
```json
{
  "status": "healthy",
  "environment": "development"
}
```

---

## Error Codes

| Code | Description |
|------|-------------|
| 400 | Bad Request - Invalid parameters |
| 404 | Not Found - Resource doesn't exist |
| 500 | Internal Server Error - Check logs |

## Rate Limiting

Currently no rate limiting (development mode).

## OpenAPI/Swagger

Interactive API documentation available at `/docs`
