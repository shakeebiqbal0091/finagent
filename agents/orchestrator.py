from agents import Agent, Tool, ConversationMessage
from typing import List, Dict, Any
from datetime import datetime, timedelta
from models.database import Transaction, Budget, SavingsGoal, Conversation
from database import get_db
import asyncio
import importlib


class ExpenseCategorizerTool(Tool):
    """Tool for categorizing expense descriptions"""
    name = "expense_categorizer"
    description = "Categorize expense descriptions into standard categories"

    async def run(self, description: str, amount: float = None) -> Dict[str, Any]:
        """Categorize an expense description"""
        # Implementation would use the expense-categorizer skill
        # For now, return a placeholder
        return {
            "category": "other",
            "description": description,
            "amount": amount,
            "currency": "PKR",
            "date": datetime.utcnow()
        }


class DatabaseQueryTool(Tool):
    """Tool for querying the database"""
    name = "database_query"
    description = "Query the database for transactions, budgets, and goals"

    async def run(self, query_type: str, user_id: str, **kwargs) -> List[Any]:
        """Run a database query"""
        from database import get_db

        db = next(get_db())
        if query_type == "transactions":
            transactions = db.query(Transaction).filter(Transaction.user_id == user_id).all()
            return transactions
        elif query_type == "budgets":
            budgets = db.query(Budget).filter(Budget.user_id == user_id).all()
            return budgets
        elif query_type == "goals":
            goals = db.query(SavingsGoal).filter(SavingsGoal.user_id == user_id).all()
            return goals
        return []


class ConversationHistoryTool(Tool):
    """Tool for accessing conversation history"""
    name = "conversation_history"
    description = "Get conversation history for a user"

    async def run(self, user_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get conversation history"""
        from database import get_db

        db = next(get_db())
        history = db.query(Conversation).filter(Conversation.user_id == user_id)
        history = history.order_by(Conversation.created_at.desc()).limit(limit).all()

        return [{
            "message": conv.message,
            "response": conv.response,
            "agent": conv.agent,
            "created_at": conv.created_at
        } for conv in history]


class OrchestratorAgent(Agent):
    """Main orchestrator agent that routes to sub-agents"""

    def __init__(self):
        super().__init__(
            name="orchestrator",
            description="Main orchestrator that routes user messages to appropriate sub-agents",
            tools=[
                ExpenseCategorizerTool(),
                DatabaseQueryTool(),
                ConversationHistoryTool()
            ]
        )

        # Import all sub-agents
        self.sub_agents = {}
        self.load_sub_agents()

    def load_sub_agents(self):
        """Load all sub-agents dynamically"""
        try:
            # Import expense agent
            from .expense_agent import expense_agent
            self.sub_agents["expense_agent"] = expense_agent

            # Import report agent
            from .report_agent import report_agent
            self.sub_agents["report_agent"] = report_agent

            # Import advisor agent
            from .advisor_agent import advisor_agent
            self.sub_agents["advisor_agent"] = advisor_agent

            # Import alert agent
            from .alert_agent import alert_agent
            self.sub_agents["alert_agent"] = alert_agent

            # Note: The orchestrator agent itself is already loaded
        except ImportError as e:
            print(f"Error loading sub-agents: {e}")

    async def route_message(self, user_id: str, message: str) -> Dict[str, Any]:
        """Route message to appropriate sub-agent"""
        try:
            # Check for empty message
            if not message or not message.strip():
                return {
                    "user_id": user_id,
                    "message": message,
                    "response": "Please enter a message to process.",
                    "agent": "orchestrator",
                    "timestamp": datetime.utcnow().isoformat()
                }

            # Analyze message intent
            intent = self.analyze_intent(message)

            # Route to appropriate agent
            if intent == "expense":
                return await self.handoff_to("expense_agent", user_id, message)
            elif intent == "report":
                return await self.handoff_to("report_agent", user_id, message)
            elif intent == "budget" or intent == "advice":
                return await self.handoff_to("advisor_agent", user_id, message)
            elif intent == "alert":
                return await self.handoff_to("alert_agent", user_id, message)
            else:
                # Default to advisor agent for general questions
                return await self.handoff_to("advisor_agent", user_id, message)

        except Exception as e:
            return {
                "user_id": user_id,
                "message": message,
                "response": f"Sorry, I encountered an error: {str(e)}",
                "agent": "orchestrator",
                "timestamp": datetime.utcnow().isoformat()
            }

    def analyze_intent(self, message: str) -> str:
        """Analyze message intent using simple keyword matching"""
        message_lower = message.lower()

        # Expense-related keywords
        expense_keywords = ["spent", "spent on", "expense", "cost", "paid", "bought", "purchased"]
        if any(keyword in message_lower for keyword in expense_keywords):
            return "expense"

        # Report-related keywords
        report_keywords = ["report", "spending", "summary", "how much", "breakdown", "analytics", "trends"]
        if any(keyword in message_lower for keyword in report_keywords):
            return "report"

        # Budget and advice keywords
        budget_keywords = ["budget", "save", "savings", "goal", "advice", "should i", "how to", "tips"]
        if any(keyword in message_lower for keyword in budget_keywords):
            # Check for alert-specific keywords
            alert_keywords = ["over budget", "exceeded", "alert", "warning", "overspending"]
            if any(keyword in message_lower for keyword in alert_keywords):
                return "alert"
            return "advice"

        # General finance keywords
        finance_keywords = ["money", "finance", "investment", "saving", "spending"]
        if any(keyword in message_lower for keyword in finance_keywords):
            return "advice"

        return "general"

    async def handoff_to(self, agent_name: str, user_id: str, message: str) -> Dict[str, Any]:
        """Handoff to a specific sub-agent"""
        if agent_name not in self.sub_agents:
            return {
                "user_id": user_id,
                "message": message,
                "response": f"Agent {agent_name} is not available.",
                "agent": "orchestrator",
                "timestamp": datetime.utcnow().isoformat()
            }

        try:
            agent = self.sub_agents[agent_name]

            # Call the appropriate method on the agent based on the agent name
            if agent_name == "expense_agent":
                result = await agent.process_expense(user_id, message)
            elif agent_name == "report_agent":
                # Determine report type
                if "weekly" in message.lower():
                    result = await agent.generate_weekly_report(user_id)
                else:
                    result = await agent.generate_monthly_report(user_id)
            elif agent_name == "advisor_agent":
                # For advisor agent, we need to determine the specific action
                if any(word in message.lower() for word in ["how to", "advice", "should i", "tips"]):
                    result = await agent.answer_finance_question(user_id, message)
                else:
                    result = await agent.provide_budget_advice(user_id)
            elif agent_name == "alert_agent":
                # For alert agent, check for alerts or summary
                if "alert" in message.lower() or "warning" in message.lower():
                    result = await agent.check_budget_alerts(user_id)
                else:
                    result = await agent.get_budget_summary(user_id)
            else:
                result = {
                    "success": False,
                    "message": f"Agent {agent_name} doesn't have a specific handler.",
                    "response": f"{agent_name} is processing your request..."
                }

            # Add agent information to the result
            if isinstance(result, dict):
                result["agent"] = agent_name
                result["timestamp"] = datetime.utcnow().isoformat()
                result["user_id"] = user_id

            return result

        except Exception as e:
            return {
                "user_id": user_id,
                "message": message,
                "response": f"Error processing with {agent_name}: {str(e)}",
                "agent": "orchestrator",
                "timestamp": datetime.utcnow().isoformat()
            }

    async def save_conversation(self, user_id: str, message: str, response: str, agent: str):
        """Save conversation to database"""
        from database import get_db

        db = next(get_db())
        conversation = Conversation(
            user_id=user_id,
            message=message,
            response=response,
            agent=agent
        )
        db.add(conversation)
        db.commit()
        db.refresh(conversation)


# Create the orchestrator agent instance
orchestrator_agent = OrchestratorAgent()