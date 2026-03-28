


# SAR Generation System

An MVP system for automated generation of Suspicious Activity Reports (SARs) focused on **rule-based fraud detection** and **horizontal scalability**. The system is designed to be modular, containerized, and easily extensible for future integration of machine learning and advanced analytics.

---

## Overview

This system detects suspicious financial activity using deterministic rules and generates structured SAR drafts using configurable LLM providers. It is built with a strong emphasis on:

* Horizontal scalability
* Modular architecture
* Clear auditability
* Human-in-the-loop review

---

## Core Features

* **Rule-Based Fraud Detection**
  Deterministic rules flag suspicious transactions with full transparency.

* **LLM-Based SAR Generation**
  Converts rule outputs into structured, human-readable SAR drafts.

* **Pluggable LLM Providers**
  Supports OpenAI-compatible APIs (Mistral, Ollama, etc.) via configuration.

* **Horizontally Scalable Architecture**
  Containerized services designed for distributed deployment.

* **Human-in-the-Loop Review**
  Generated SARs are reviewed and approved asynchronously by analysts.

* **Audit Trail**
  Tracks detection logic, generated explanations, and review actions.

* **Template-Based Reporting**
  Ensures consistent SAR formatting aligned with compliance expectations.

---

## Architecture

```
Customer / Transaction Data
            │
            ▼
┌──────────────────────────────┐
│ Rule-Based Detection Engine  │
└──────────────────────────────┘
            │
            ▼
┌──────────────────────────────┐
│   SAR Generation Layer       │
│ (Templates + LLM Interface)  │
└──────────────────────────────┘
            │
            ▼
┌──────────────────────────────┐
│     Review Module            │
└──────────────────────────────┘
            │
            ▼
┌──────────────────────────────┐
│   Analyst Approval Workflow  │
└──────────────────────────────┘
            │
            ▼
┌──────────────────────────────┐
│     SAR Repository           │
└──────────────────────────────┘
```

---

## Design Principles

* **Deterministic Core Logic**
  Fraud detection is rule-based to ensure full explainability and auditability.

* **Separation of Concerns**
  Detection, generation, and review are independent modules.

* **Provider-Agnostic LLM Layer**
  Uses OpenAI-compatible interfaces to support multiple backends.

* **Scalability First**
  Services are containerized and designed for horizontal scaling.

---

## Quick Start

### 1. Clone Repository

---

### 2. Install Dependencies

```bash
python -m venv venv
source venv/bin/activate

pip install -r requirements.txt
```

---

### 3. Configure LLM

Create `config/llm_config.json`:

```json
{
    "active_provider": "mistral",
    "providers": {
        "mistral": {
            "api_key": "YOUR_API_KEY",
            "base_url": "https://api.mistral.ai/v1",
            "model": "open-mixtral-8x7b"
        }
    },
    "generation": {
        "max_tokens": 1500,
        "temperature": 0.2
    }
}
```

---

## Docker Deployment

```bash
docker-compose up --build
```

---



## Scope and Limitations

This is an MVP with the following scope:

* Focus on rule-based fraud detection
* LLM used only for SAR text generation
* Designed for extensibility toward ML and explainability methods

---

## Future Enhancements

* Integration of ML-based fraud scoring models
* SHAP-based explainability for model decisions
* Real-time streaming ingestion
* Distributed processing pipelines
* Advanced compliance reporting features

---

## Compliance Note

This system assists in SAR generation but does not replace human judgment. All outputs should be reviewed by qualified compliance personnel before submission.
