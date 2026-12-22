# FinAgent — Personal Finance Digital FTE
## Spec-Driven Development (SDD-RI) Specification
### Version: 1.0 | Author: Student Project | Framework: AI Agent Factory (Panaversity)

---

## 1. OVERVIEW

**Project Name:** FinAgent  
**Type:** Custom AI Agent (Digital FTE)  
**Built With:** OpenAI Agents SDK + FastAPI + SQLModel + RAG  
**Built By:** Claude Code (General Agent reads this spec and manufactures the system)  
**Domain:** Personal Finance & Budgeting  
**Target User:** Individual users who want to track expenses, set budgets, and get AI-powered financial advice

---

## 2. AGENT FACTORY CONTEXT

This spec follows the **Agent Factory Model**:
- YOU (student) wrote this spec
- **Claude Code (General Agent)** reads this spec and manufactures the code
- **FinAgent (Custom Agent)** is the product that gets deployed
- **SKILL.md files** encode reusable financial expertise
- **MCP servers** connect FinAgent to real data sources

---

## 3. PROBLEM STATEMENT

Students and young professionals in Pakistan and South Asia:
- Do not track their daily expenses
- Have no visibility into spending patterns
- Cannot set or follow savings goals
- Lack access to personalized financial advice
- Overspend in categories like food, transport, and entertainment

**FinAgent solves this** by acting as a 24/7 personal finance assistant that tracks, analyzes, advises, and alerts — autonomously.

---

## 4. GOALS

- [ ] Allow users to log expenses via natural language chat
- [ ] Automatically categorize transactions (food, rent, transport, education, etc.)
- [ ] Generate monthly and weekly spending reports with charts
- [ ] Set and track savings goals
- [ ] Send alerts when user is overspending in a category
- [ ] Answer finance questions using a RAG knowledge base
- [ ] Support CSV/bank statement import
- [ ] Deploy as a FastAPI web service with a simple frontend

---

## 5. AGENT ARCHITECTURE

```
User (Chat Interface)
        |
        v
[ Orchestrator Agent ]  <-- routes to correct sub-agent
        |
   _____|_____________________________
   |          |          |           |
   v          v          v           v
[Expense   [Report   [Advisor   [Alert
 Agent]     Agent]    Agent]     Agent]
   |          |          |           |
   v          v          v           v
[SQLite DB] [Charts] [RAG KB]  [Thresholds]
```

### 5.1 Orchestrator Agent
- Receives all user messages
- Decides which sub-agent to route to
- Maintains conversation context and memory
- Uses OpenAI Agents SDK handoff mechanism

### 5.2 Expense Tracker Agent
- Accepts natural language: "I spent 500 PKR on lunch today"
- Extracts: amount, category, date, description
- Saves to SQLite database via SQLModel
- Confirms back to user

### 5.3 Report Agent
- Generates weekly/monthly spending summaries
- Groups by category
- Calculates totals, averages, trends
- Returns structured data for chart rendering

### 5.4 Budget Advisor Agent
- Uses RAG over finance knowledge base
- Answers: "How should I save money as a student?"
- Gives personalized tips based on user's actual spending history
- References Islamic finance principles where relevant (halal investing, no-riba savings)

### 5.5 Alert Agent
- Monitors spending vs. budget thresholds
- Triggers when user exceeds 80% of any category budget
- Returns warning message with breakdown

---

## 6. DATA MODELS (SQLModel)

```python
# Transaction Model
class Transaction(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str
    amount: float
    currency: str = "PKR"
    category: str           # food, transport, rent, education, health, entertainment, other
    description: str
    date: datetime
    created_at: datetime = Field(default_factory=datetime.utcnow)

# Budget Model
class Budget(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str
    category: str
    monthly_limit: float
    currency: str = "PKR"

# SavingsGoal Model
class SavingsGoal(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str
    goal_name: str          # e.g. "Buy a Laptop"
    target_amount: float
    saved_amount: float = 0
    deadline: Optional[date]
    currency: str = "PKR"
```

---

## 7. API ENDPOINTS (FastAPI)

```
POST   /chat                    → Send message to Orchestrator Agent
POST   /transactions            → Manually add a transaction
GET    /transactions/{user_id}  → Get all transactions
GET    /report/{user_id}        → Get monthly spending report
POST   /budget                  → Set a budget for a category
GET    /budget/{user_id}        → Get all budgets
POST   /goals                   → Create a savings goal
GET    /goals/{user_id}         → Get all savings goals
POST   /import/csv              → Import CSV bank statement
GET    /health                  → Health check
```

---

## 8. SKILL.md FILES TO CREATE

Claude Code must create the following SKILL.md files:

### skills/expense-categorizer/SKILL.md
Teaches the agent to:
- Parse natural language expense descriptions
- Map to one of 8 standard categories
- Handle PKR, USD, EUR currencies
- Handle vague descriptions ("I bought stuff" → ask for clarification)

### skills/budget-advisor/SKILL.md
Teaches the agent to:
- Analyze spending patterns from database
- Compare against 50/30/20 budgeting rule
- Generate actionable, culturally relevant advice for Pakistani students
- Reference halal finance principles when relevant

### skills/report-generator/SKILL.md
Teaches the agent to:
- Query transactions for a date range
- Group and aggregate by category
- Generate a plain-language narrative summary
- Return structured JSON for chart rendering

### skills/goal-tracker/SKILL.md
Teaches the agent to:
- Calculate progress toward savings goals
- Suggest how much to save per week to meet deadline
- Celebrate milestones (50%, 75%, 100%)

---

## 9. RAG KNOWLEDGE BASE

Create a `/knowledge` directory with these documents for the Advisor Agent:

- `student-budgeting-guide.md` — 50/30/20 rule, student tips
- `pakistan-finance-basics.md` — PKR inflation, saving accounts, mobile wallets (JazzCash, Easypaisa)
- `halal-investing-intro.md` — Islamic finance basics, halal investment options
- `expense-categories-guide.md` — How to categorize expenses correctly
- `savings-strategies.md` — Emergency fund, short-term vs long-term saving

Use **ChromaDB** as the vector database.  
Use **OpenAI text-embedding-3-small** for embeddings.

---

## 10. MCP SERVERS TO BUILD

### MCP Server 1: CSV Bank Statement Importer
- Accepts uploaded CSV file
- Parses columns: date, description, amount, type (debit/credit)
- Maps to Transaction model
- Bulk inserts to database

### MCP Server 2: Currency Converter
- Converts PKR ↔ USD ↔ EUR in real time
- Uses open exchange rate API

---

## 11. MEMORY & CONTEXT

Use **Augmented Memory** pattern (Chapter 45):
- Store last 10 transactions in agent context window
- Store user's active budgets and goals in context
- Persist conversation history per user_id in database
- Agent remembers: "Last month you overspent on food by 3,000 PKR"

---

## 12. TECH STACK

| Layer | Technology |
|---|---|
| Agent Framework | OpenAI Agents SDK |
| API | FastAPI + Uvicorn |
| Database | SQLite (dev) → PostgreSQL (prod) |
| ORM | SQLModel |
| Vector DB | ChromaDB |
| Embeddings | OpenAI text-embedding-3-small |
| Frontend | Simple HTML + Tailwind CSS chat UI |
| Testing | Pytest + TDD patterns (Chapter 46) |
| Deployment | Docker → Railway or Render (free tier) |
| Language | Python 3.12+ |

---

## 13. PROJECT FOLDER STRUCTURE

```
finagent/
├── CLAUDE.md                  ← Instructions for Claude Code
├── finagent-spec.md           ← This file
├── pyproject.toml
├── README.md
│
├── agents/
│   ├── orchestrator.py        ← Main routing agent
│   ├── expense_agent.py
│   ├── report_agent.py
│   ├── advisor_agent.py
│   └── alert_agent.py
│
├── skills/
│   ├── expense-categorizer/SKILL.md
│   ├── budget-advisor/SKILL.md
│   ├── report-generator/SKILL.md
│   └── goal-tracker/SKILL.md
│
├── mcp_servers/
│   ├── csv_importer.py
│   └── currency_converter.py
│
├── models/
│   └── database.py            ← SQLModel models
│
├── api/
│   └── routes.py              ← FastAPI endpoints
│
├── rag/
│   ├── ingest.py              ← Load docs into ChromaDB
│   └── retriever.py           ← Query knowledge base
│
├── knowledge/
│   ├── student-budgeting-guide.md
│   ├── pakistan-finance-basics.md
│   ├── halal-investing-intro.md
│   └── savings-strategies.md
│
├── tests/
│   ├── test_expense_agent.py
│   ├── test_report_agent.py
│   └── test_api.py
│
└── frontend/
    └── index.html             ← Simple chat UI
```

---

## 14. CLAUDE.md — Instructions for Claude Code

> Claude Code reads CLAUDE.md first before doing anything.

```markdown
# CLAUDE.md — FinAgent Build Instructions

## Your Role
You are Claude Code, a General Agent. Your job is to read finagent-spec.md
and manufacture the complete FinAgent codebase. You are the factory.
The spec is your blueprint.

## Build Order
1. Set up project with pyproject.toml and dependencies
2. Create SQLModel database models
3. Build FastAPI routes
4. Create SKILL.md files for all 4 skills
5. Build the 5 agents using OpenAI Agents SDK
6. Set up ChromaDB and ingest knowledge base documents
7. Build 2 MCP servers
8. Write tests for each agent
9. Create simple HTML frontend
10. Write README.md with setup instructions

## Constraints
- All amounts default to PKR currency
- Categories must always be one of: food, transport, rent, education, health, entertainment, savings, other
- Every agent must have a corresponding test file
- Use async/await throughout
- All endpoints must have proper error handling and return consistent JSON

## Standards
- Follow PEP 8
- Type hints on all functions
- Docstrings on all classes
- Every SKILL.md must be under 200 lines and clear enough for an agent to follow without human help
```

---

## 15. EVALUATION CRITERIA (Evals — Chapter 47)

Claude Code must also create eval tests:

| Test | Pass Condition |
|---|---|
| Expense parsing | "spent 200 on chai" → amount=200, category=food |
| Category accuracy | 10 sample transactions → 9/10 correctly categorized |
| Report correctness | Monthly total matches sum of all transactions |
| Advisor relevance | Finance question → answer references knowledge base |
| Alert trigger | Spending > 80% of budget → alert fires |
| CSV import | 50-row CSV → all rows imported correctly |

---

## 16. PHASE PLAN

| Phase | Duration | Deliverable |
|---|---|---|
| Phase 1 — MVP | Week 1-2 | Expense agent + database + basic chat |
| Phase 2 — Smart | Week 3-4 | RAG advisor + reports + budget alerts |
| Phase 3 — Full | Week 5-6 | CSV import + voice + web dashboard |
| Phase 4 — Deploy | Week 7-8 | Docker + cloud deployment + monetization |

---

## 17. HOW TO START

```bash
# 1. Install Claude Code
npm install -g @anthropic-ai/claude-code

# 2. Create project folder
mkdir finagent && cd finagent

# 3. Copy this spec file into the folder as finagent-spec.md

# 4. Run Claude Code
claude

# 5. Give Claude Code this prompt:
# "Read finagent-spec.md and build the complete FinAgent project"

# Claude Code will manufacture everything automatically.
```

---

*This spec was written by a Panaversity student following The AI Agent Factory (SDD-RI) methodology.*  
*General Agent (Claude Code) manufactures → Custom Agent (FinAgent) is the product.*
