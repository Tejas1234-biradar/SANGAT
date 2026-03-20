# SAR Generation System

An intelligent, scalable system for automated generation of Suspicious Activity Reports (SARs) using machine learning-based fraud detection and configurable LLM providers.

## Features

- **Environment-Aware LLM Integration**: Pluggable LLM providers supporting OpenAI, Mistral, Ollama, and custom enterprise models
- **ML-Powered Fraud Detection**: Random Forest/XGBoost models for suspicious activity identification
- **Explainable AI**: SHAP values provide transparent reasoning for fraud flags
- **Horizontally Scalable Architecture**: Containerized design with proper data isolation
- **Human-in-the-Loop Review**: Asynchronous analyst review and approval workflow
- **Comprehensive Audit Trail**: Full tracking of detection, generation, and review processes
- **Template-Based Generation**: Standardized SAR drafts with configurable templates

## 🏗️ Architecture

```
┌─────────────────┐      ┌──────────────────────────────────────┐
│   Customer DB   │      │        Docker Container              │
│   Transaction   │──────▶  ┌────────────────────────────────┐  │
│      DB         │      │  │  Suspicious Activity Detection │  │
└─────────────────┘      │  │  (Random Forest/XGBoost)       │  │
                         │  └────────────────────────────────┘  │
                         │               │                       │
                         │               ▼                       │
                         │  ┌────────────────────────────────┐  │
                         │  │      LLM Interface             │  │
                         │  │   (Config-Based Switching)     │  │
                         │  └────────────────────────────────┘  │
                         │               │                       │
                         │               ▼                       │
                         │  ┌────────────────────────────────┐  │
                         │  │   SAR Generation Model         │  │
                         │  │   (Uses Templates + LLM)       │  │
                         │  └────────────────────────────────┘  │
                         │               │                       │
                         │               ▼                       │
                         │  ┌────────────────────────────────┐  │
                         │  │      Review Module             │  │
                         │  └────────────────────────────────┘  │
                         └──────────────────────────────────────┘
                                        │
                                        ▼
                         ┌──────────────────────────────────┐
                         │   Human Analyst (Async Review)   │
                         └──────────────────────────────────┘
                                        │
                                        ▼
                         ┌──────────────────────────────────┐
                         │     Bank SAR Repository          │
                         └──────────────────────────────────┘
```

## 📋 Prerequisites

- **Python**: 3.9+
- **Docker**: 20.10+ (optional, for containerized deployment)
- **Database**: PostgreSQL 13+ or MySQL 8.0+
- **LLM Provider**: At least one of:
  - OpenAI API account
  - Mistral AI API account
  - Ollama (local installation)
  - Enterprise ML model endpoint

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/sar-generation-system.git
cd sar-generation-system
```

### 2. Install Dependencies

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install requirements
pip install -r requirements.txt
```

### 3. Configure LLM Providers

Create `config/llm_config.json`:

```json
{
    "active_provider": "mistral",
    "providers": {
        "openai": {
            "api_key": "YOUR_OPENAI_API_KEY",
            "base_url": "https://api.openai.com/v1",
            "model": "gpt-4o"
        },
        "mistral": {
            "api_key": "YOUR_MISTRAL_API_KEY",
            "base_url": "https://api.mistral.ai/v1",
            "model": "mistral-large-latest"
        },
        "ollama": {
            "api_key": "none",
            "base_url": "http://localhost:11434/v1",
            "model": "llama3.1:8b"
        }
    },
    "generation": {
        "max_tokens": 1500,
        "temperature": 0.2
    }
}
```

### 4. Set Up Database

```bash
# Update database connection in config/database.yml
cp config/database.example.yml config/database.yml

# Run migrations
python manage.py migrate
```

### 5. Run the System

```bash
# Start the detection service
python src/detection_service.py

# Start the SAR generation service
python src/sar_generation_service.py

# Start the review interface
python src/review_service.py
```

## 🐳 Docker Deployment

### Build and Run

```bash
# Build the Docker image
docker build -t sar-generation-system .

# Run with docker-compose
docker-compose up -d
```

### Docker Compose Configuration

```yaml
version: '3.8'

services:
  sar-detector:
    build: .
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/sar_db
      - LLM_CONFIG_PATH=/app/config/llm_config.json
    volumes:
      - ./config:/app/config
      - ./data:/app/data
    depends_on:
      - db
  
  db:
    image: postgres:15
    environment:
      - POSTGRES_DB=sar_db
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=pass
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```







## 🧪 Testing

```bash
# Run unit tests
pytest tests/unit/

# Run integration tests
pytest tests/integration/

# Run with coverage
pytest --cov=src tests/

# Test LLM providers
python tests/test_llm_providers.py
```

## 📁 Project Structure

```
sar-generation-system/
├── config/
│   ├── llm_config.json          # LLM provider configuration
│   ├── detection_config.yml     # ML model configuration
│   └── database.yml             # Database settings
├── src/
│   ├── detection/
│   │   ├── fraud_detector.py    # ML-based fraud detection
│   │   └── explainability.py    # SHAP explanations
│   ├── llm/
│   │   ├── interface.py         # LLM abstraction layer
│   │   ├── providers/           # Provider implementations
│   │   │   ├── openai.py
│   │   │   ├── mistral.py
│   │   │   ├── ollama.py
│   │   │   └── enterprise.py
│   │   └── factory.py           # Provider factory
│   ├── generation/
│   │   ├── sar_generator.py     # SAR generation logic
│   │   └── templates.py         # SAR templates
│   ├── review/
│   │   └── review_module.py     # Human review workflow
│   └── storage/
│       └── audit_trail.py       # Audit logging
├── data/
│   ├── models/                  # Trained ML models
│   └── templates/               # SAR templates
├── tests/
│   ├── unit/
│   └── integration/
├── docker/
│   ├── Dockerfile
│   └── docker-compose.yml
├── requirements.txt
└── README.md
```

## 🔐 Security Considerations

- **Data Encryption**: All case data is encrypted in transit and at rest
- **Access Control**: Role-based access for analysts and administrators
- **API Key Management**: Use environment variables or secure vaults (never commit keys)
- **Audit Logging**: Comprehensive logging of all actions and decisions
- **Data Residency**: On-premises LLM option ensures data stays within organizational boundaries





## 🙏 Acknowledgments

- Built for the Barclays Hack-O-Hire hackathon
- Leverages state-of-the-art ML and LLM technologies

## ⚖️ Compliance Note

This system is designed to assist compliance teams but does not replace human judgment. All generated SARs should be reviewed by qualified compliance officers before submission to regulatory authorities.

---
