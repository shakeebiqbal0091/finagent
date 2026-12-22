# CLAUDE.md — FinAgent Build Instructions

## Your Role
You are Claude Code, a General Agent. Your job is to read finagent-spec.md and manufacture the complete FinAgent codebase. You are the factory. The spec is your blueprint.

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
11. Create main.py entry point
12. Create requirements.txt file
13. Create .env template
14. Create knowledge base documents
15. Create Dockerfile for containerization
16. Create docker-compose.yml for local development

## Constraints
- All amounts default to PKR currency
- Categories must always be one of: food, transport, rent, education, health, entertainment, savings, other
- Every agent must have a corresponding test file
- Use async/await throughout
- All endpoints must have proper error handling and return consistent JSON
- Follow PEP 8, use type hints, add docstrings

## Standards
- Every SKILL.md must be under 200 lines and clear enough for an agent to follow without human help
- Use proper error handling and validation
- Include comprehensive test coverage
- Follow FastAPI best practices
- Use proper database transactions
- Include health checks and monitoring

## Key Components to Build

### Database Models
- Transaction (amount, category, description, date, user_id)
- Budget (category, monthly_limit, user_id)
- SavingsGoal (goal_name, target_amount, saved_amount, deadline, user_id)
- Conversation (message, response, agent, user_id)

### Agents
- OrchestratorAgent: Routes messages to appropriate sub-agents
- ExpenseAgent: Handles expense tracking and categorization
- ReportAgent: Generates spending reports and analytics
- AdvisorAgent: Provides financial advice using RAG
- AlertAgent: Monitors budgets and triggers alerts

### Skills
- Expense Categorizer: Natural language expense parsing
- Budget Advisor: 50/30/20 rule and cultural context
- Report Generator: Chart data and narrative summaries
- Goal Tracker: Progress tracking and motivation

### MCP Servers
- CSV Importer: Bank statement import functionality
- Currency Converter: Real-time currency conversion

### Knowledge Base
- Student Budgeting Guide
- Pakistan Finance Basics
- Halal Investing Intro
- Savings Strategies

## Testing Requirements
- Test all agents with pytest
- Test API endpoints
- Test database models
- Test MCP servers
- Test RAG functionality
- Test frontend integration

## Deployment
- Docker containerization
- docker-compose for local development
- Environment configuration
- Health checks and monitoring
- CORS configuration

## Security Considerations
- Input validation and sanitization
- SQL injection prevention
- API rate limiting
- Environment variable security
- Proper error handling without sensitive data exposure

## Performance Considerations
- Async/await throughout
- Database connection pooling
- Caching strategies
- Efficient query patterns
- Proper indexing

## Success Criteria
- All tests pass
- API endpoints functional
- Frontend works correctly
- Database operations successful
- RAG system provides relevant answers
- MCP servers integrate properly
- Docker containers build and run

## Common Issues to Watch For
- Database connection errors
- API endpoint failures
- Agent handoff problems
- Missing dependencies
- Configuration issues
- CORS problems in development

## Verification Steps
1. Run all tests: `pytest`
2. Start API: `uvicorn main:app --reload`
3. Test endpoints manually
4. Test frontend functionality
5. Test database operations
6. Test RAG system
7. Test MCP servers
8. Build and run Docker containers
9. Test docker-compose setup
10. Verify all features work together

## Maintenance Notes
- Update dependencies regularly
- Monitor API performance
- Backup database regularly
- Update knowledge base documents
- Review security practices periodically
- Keep documentation current

---

*This spec was written by a Panaversity student following The AI Agent Factory (SDD-RI) methodology.*
*General Agent (Claude Code) manufactures → Custom Agent (FinAgent) is the product.*