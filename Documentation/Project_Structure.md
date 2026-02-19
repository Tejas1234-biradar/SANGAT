```
project-root/
├── app/
│   ├── main.py                  # Application entrypoint
│   │
│   ├── api/                     # API layer (HTTP interface)
│   │   ├── routes/
│   │   │   ├── cases.py
│   │   │   ├── sar.py
│   │   │   └── rules.py
│   │   │
│   │   ├── schemas/
│   │   │   ├── case_schema.py
│   │   │   └── sar_schema.py
│   │   │
│   │   └── deps.py              # Dependency injection
│   │
│   ├── services/                # Business logic layer
│   │   ├── fraud_engine.py
│   │   ├── sar_generator.py
│   │   └── case_service.py
│   │
│   ├── repositories/            # Data access layer
│   │   ├── case_repository.py
│   │   └── sar_repository.py
│   │
│   ├── models/                  # Domain / ORM models
│   │   ├── case.py
│   │   ├── sar.py
│   │   └── transaction.py
│   │
│   ├── worker/                  # Background tasks (optional)
│   │   ├── tasks.py
│   │   └── worker.py
│   │
│   ├── core/                    # Configuration & constants
│   │   ├── config.py
│   │   └── constants.py
│   │
│   └── utils/                   # Shared utilities
│       └── helpers.py
│
├── tests/                       # Unit & integration tests
│── frontend/
├── requirements.txt             # Python dependencies
├── Dockerfile                   # Single container build file
├── .env                         # Environment variables
├── README.md
└── .github/
    └── workflows/               # CI/CD pipelines
```