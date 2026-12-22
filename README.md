# FinAgent - Personal Finance Digital FTE

A custom AI agent that acts as a 24/7 personal finance assistant for students and young professionals in Pakistan and South Asia.

## 🚀 Features

- **Natural Language Expense Tracking**: Log expenses via chat like "I spent 500 PKR on lunch today"
- **Automatic Categorization**: Expenses are automatically categorized (food, transport, rent, etc.)
- **Smart Reports**: Generate weekly/monthly spending reports with charts
- **Budget Advisor**: Get personalized financial advice based on spending patterns
- **Savings Goals**: Set and track savings goals with progress tracking
- **RAG Knowledge Base**: AI-powered answers to finance questions using vector database
- **CSV Import**: Import bank statements and bulk transactions
- **Currency Conversion**: Convert between PKR, USD, EUR, and other currencies

## 📋 Quick Start

### Prerequisites

- Python 3.12+
- Node.js (for Claude Code)
- SQLite (included with Python)

### Installation

1. **Clone or create the project directory**
   ```bash
   mkdir finagent && cd finagent
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up knowledge base**
   ```bash
   python -m rag.ingest
   ```

4. **Start the API server**
   ```bash
   uvicorn main:app --reload
   ```

5. **Open the frontend**
   - Navigate to `frontend/index.html` in your browser
   - Or use the API directly at `http://localhost:8000`

## 🏗️ Project Structure

```
finagent/
├── main.py                 # FastAPI application entry point
├── agents/                 # AI agents using OpenAI Agents SDK
│   ├── orchestrator.py    # Main routing agent
│   ├── expense_agent.py   # Expense tracking agent
│   ├── report_agent.py    # Report generation agent
│   ├── advisor_agent.py   # Financial advice agent
│   └── alert_agent.py     # Budget alert agent
├── skills/                # Reusable skill definitions
│   ├── expense-categorizer/SKILL.md
│   ├── budget-advisor/SKILL.md
│   ├── report-generator/SKILL.md
│   └── goal-tracker/SKILL.md
├── mcp_servers/           # Model Context Protocol servers
│   ├── csv_importer.py    # CSV bank statement importer
│   └── currency_converter.py # Currency conversion
├── models/                # SQLModel database models
│   └── database.py
├── rag/                   # RAG (Retrieval-Augmented Generation)
│   ├── ingest.py          # Knowledge base ingestion
│   └── retriever.py       # Knowledge base retrieval
├── knowledge/             # Knowledge base documents
├── tests/                 # Test files
├── frontend/              # Simple HTML chat interface
└── pyproject.toml         # Project dependencies
```

## 🔧 Usage Guide

### 1. Expense Tracking

Use natural language to log expenses:
```
I spent 500 PKR on lunch today
I paid 2000 for rent yesterday
Spent $50 on books last week
```

### 2. Getting Reports

Ask for spending reports:
```
Show me my weekly report
What's my monthly spending summary?
How much did I spend on food this month?
```

### 3. Budget Advice

Get personalized financial advice:
```
How can I save more money?
Am I overspending on food?
What's my budget for this month?
```

### 4. Savings Goals

Set and track savings goals:
```
I want to save 50,000 PKR for a laptop
How much should I save weekly to reach my goal?
What's my progress on the emergency fund?
```

### 5. CSV Import

Import bank statements:
```
# Use the API endpoint
POST /import/csv
# Or use the MCP server
csv_importer.import_csv(file_content, user_id)
```

## 📊 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/chat` | POST | Send message to orchestrator agent |
| `/transactions` | POST | Add a transaction manually |
| `/transactions/{user_id}` | GET | Get all transactions for user |
| `/report/{user_id}` | GET | Get spending report |
| `/budget` | POST | Set a budget for category |
| `/budget/{user_id}` | GET | Get all budgets |
| `/goals` | POST | Create a savings goal |
| `/goals/{user_id}` | GET | Get all savings goals |
| `/import/csv` | POST | Import CSV bank statement |
| `/health` | GET | Health check |

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the project root:
```
# OpenAI API Key
OPENAI_API_KEY=your_openai_api_key_here

# Database URL (default: sqlite:///./finagent.db)
DATABASE_URL=sqlite:///./finagent.db

# ChromaDB path
CHROMADB_PATH=knowledge_base
```

### Database Setup

The database is automatically created on first run. To reset:
```bash
# Delete the database file
rm finagent.db

# Or recreate tables
python -c "from database import Base; Base.metadata.create_all(bind=engine)"
```

## 🚀 Deployment

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Set up knowledge base
python -m rag.ingest

# Start the server
uvicorn main:app --reload

# Open frontend
# file://path/to/finagent/frontend/index.html
```

### Docker Deployment

Create a `Dockerfile`:
```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:
```bash
docker build -t finagent .
docker run -p 8000:8000 finagent
```

### Cloud Deployment

#### Railway

1. Push to GitHub
2. Connect to Railway
3. Add environment variables
4. Deploy

#### Render

1. Push to GitHub
2. Create new Web Service
3. Configure environment variables
4. Deploy

## 🧪 Testing

Run all tests:
```bash
pytest
```

Run specific test files:
```bash
pytest tests/test_expense_agent.py
pytest tests/test_report_agent.py
pytest tests/test_advisor_agent.py
pytest tests/test_api.py
```

Run with coverage:
```bash
pytest --cov=agents --cov=models --cov=api
```

## 🔍 Evaluation Criteria

| Test | Pass Condition |
|------|----------------|
| Expense parsing | "spent 200 on chai" → amount=200, category=food |
| Category accuracy | 10 sample transactions → 9/10 correctly categorized |
| Report correctness | Monthly total matches sum of all transactions |
| Advisor relevance | Finance question → answer references knowledge base |
| Alert trigger | Spending > 80% of budget → alert fires |
| CSV import | 50-row CSV → all rows imported correctly |

## 🎨 Customization

### Adding New Categories

1. Update the `Transaction` model in `models/database.py`
2. Add category to expense-categorizer skill
3. Update budget advisor logic
4. Modify report generation

### Adding New Skills

1. Create new skill directory in `skills/`
2. Add `SKILL.md` file with agent instructions
3. Update orchestrator agent routing
4. Create corresponding agent file

### Modifying Knowledge Base

1. Add new documents to `knowledge/` directory
2. Re-ingest using `python -m rag.ingest`
3. Restart the server

## 📄 License

This project is for educational purposes. Please refer to the original specification for licensing information.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📞 Support

For issues and questions:
- Check the test coverage
- Review the API documentation
- Examine the knowledge base documents
- Check the logs for error messages

## 🚨 Important Notes

- All amounts default to PKR (Pakistani Rupees)
- Categories must be one of: food, transport, rent, education, health, entertainment, savings, other
- Every agent must have corresponding test coverage
- Use async/await throughout for better performance
- All endpoints must have proper error handling

---

*FinAgent was built using the Agent Factory methodology where Claude Code (General Agent) reads the spec and manufactures the complete codebase.*

*Specification Version: 1.0 | Built with: OpenAI Agents SDK + FastAPI + SQLModel + ChromaDB*