# DukaanOS AI

### Your Business. Your Voice.

A voice-first digital khata assistant for Indian kirana stores
and small businesses.

Built for the Scaler x Wispr Flow Build for Bharat Hackathon.

## Problem

Small shopkeepers frequently manage customer credit using
paper notebooks, manual calculations and memory.

Traditional digital bookkeeping applications require typing
and navigating multiple screens, creating friction during
busy business hours.

## Solution

DukaanOS AI enables shopkeepers to manage customer credit
and repayments through natural Hindi, Hinglish and English
instructions.

The assistant converts conversational instructions into
structured financial transactions, requests confirmation,
and updates a persistent digital ledger.

## Core Features

- Voice-based credit recording
- Voice-based repayment recording
- Customer balance inquiries
- Transaction confirmation before saving through the assistant
- Conversational amount correction
- Transaction cancellation
- Duplicate transaction protection
- Persistent PostgreSQL financial ledger
- Real-time dashboard refresh
- Text input fallback
- Local LLM inference
- One-command Docker deployment

## Example Conversation

Shopkeeper: Ramesh ne 450 rupaye ka udhaar liya.

Assistant: Ramesh ke naam 450 rupaye ka udhaar record kar doon?

Shopkeeper: Nahi, 350.

Assistant: Ramesh ke naam 350 rupaye ka udhaar record kar doon?

Shopkeeper: Haan kar do.

Assistant: Transaction record ho gaya.

## Architecture

```mermaid
flowchart TD
    A[Shopkeeper] --> B[Browser Speech Recognition]
    B --> C[React Frontend]
    C --> D[Nginx Reverse Proxy]
    D --> E[FastAPI Backend]
    E --> F[Conversation Engine]
    F --> G[Ollama Qwen2.5 3B]
    G --> F
    F --> H[Validation and Confirmation]
    H --> I[Financial Ledger Service]
    I --> J[(PostgreSQL)]
    F --> C
    C --> K[Browser Speech Synthesis]
```

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite, Lucide React |
| Backend | Python, FastAPI |
| Validation | Pydantic |
| ORM | SQLAlchemy |
| Database | PostgreSQL 16 |
| LLM | Qwen2.5:3B |
| AI Runtime | Ollama |
| Voice | Browser Web Speech API |
| Reverse Proxy | Nginx |
| Deployment | Docker Compose |

## Getting Started

### Prerequisites

- Docker Desktop or Docker Engine with Compose v2
- Modern browser with microphone support
- Internet connection for initial image and model downloads
- 16 GB RAM recommended
- Sufficient disk space for Docker images and AI models

### Start the Application

From the repository root:

```bash
docker compose up --build -d --wait
```

The first startup automatically downloads the required
Docker images and Qwen2.5 model.

The model is approximately 1.9 GB. The Ollama runtime
image requires additional disk space.

### Access the Application

- Application: http://localhost:8080
- API documentation: http://localhost:8000/docs
- Backend health: http://localhost:8000/health

### Verify Services

```bash
docker compose ps -a
```

The model-init container should exit successfully with code 0.

### Stop the Application

```bash
docker compose down
```

Financial records and downloaded models are retained
in persistent Docker volumes.

Do not use docker compose down -v unless you intentionally
want to delete the stored data.

## Try the Voice Workflow

1. Open the application.
2. Add a customer named Ramesh.
3. Select Hindi as the voice language.
4. Allow microphone access.
5. Speak: Ramesh ne 450 rupaye ka udhaar liya.
6. Correct the amount by saying: Nahi, 350.
7. Confirm by saying: Haan kar do.
8. Verify the updated customer balance.
9. Ask: Ramesh ka kitna udhaar baaki hai.

Text input is available when speech recognition is unavailable.

## Financial Safety

The conversational workflow separates AI interpretation
from financial execution.

- Structured intent validation
- Explicit confirmation before conversational writes
- Positive amount validation
- Repayment balance validation
- Database transaction handling
- Customer row locking
- Idempotency keys
- Cancellation without financial writes

The LLM extracts intent rather than directly modifying
the database.

## API Endpoints

| Method | Endpoint |
|---|---|
| GET | /health |
| GET | /api/v1/customers |
| POST | /api/v1/customers |
| GET | /api/v1/customers/{id}/balance |
| GET | /api/v1/transactions |
| POST | /api/v1/transactions |
| POST | /api/v1/ai/interpret |
| POST | /api/v1/conversation/message |

## Testing

Verified development and integration scenarios include:

- Credit recording
- Repayment recording
- Balance calculation
- Hindi intent extraction
- Transaction correction
- Explicit confirmation
- Duplicate confirmation protection
- Transaction cancellation
- Docker service health
- Containerized AI inference
- Nginx reverse proxy connectivity
- Database persistence across deployment

## Current Limitations

This is a functional hackathon MVP, not a production
financial platform.

- Browser speech recognition may require internet access.
- Voice accuracy depends on browser and language support.
- Conversation state is currently stored in memory.
- Authentication and multi-tenant isolation are not implemented.
- Direct transaction endpoints require additional authorization
  and server-managed confirmation controls.
- Fresh installation on an independent machine is not yet verified.
- Docker image tags should be pinned for production releases.
- Demonstration credentials must be replaced before public deployment.

Use synthetic customer data only.

## Product Roadmap

### Phase 1 - Voice-First Khata

- Conversational credit and repayment management
- Multilingual interaction
- Persistent financial records

### Phase 2 - Small Business Operations

- Customer reminders
- Daily sales summaries
- Improved Indic speech recognition
- Offline-capable workflows
- Inventory management

### Phase 3 - Production Platform

- Authentication and tenant isolation
- Audit logging
- Automated backups
- Persistent conversation state
- Security hardening
- Monitoring and observability

## Vision

Make digital business management accessible to every
Indian shopkeeper, regardless of typing skills or
technical experience.

## Author

Kaif Islam

Built for Bharat.
