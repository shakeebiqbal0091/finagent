import pandas as pd  # pyright: ignore[reportMissingImports]
from typing import List, Dict, Any
from datetime import datetime
from models.database import Transaction
from database import get_db
import csv
import io


class CSVImporter:
    """MCP Server for importing CSV bank statements"""

    def __init__(self):
        self.supported_columns = [
            "date", "description", "amount", "type", "category", "currency"
        ]
        self.date_formats = [
            "%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%d-%m-%Y", "%Y/%m/%d"
        ]

    def detect_column_mapping(self, df: pd.DataFrame) -> Dict[str, str]:
        """Detect column mapping from CSV headers"""
        mapping = {}
        headers = [col.lower().strip() for col in df.columns]

        for col in self.supported_columns:
            for header in headers:
                if col in header or header in col:
                    mapping[col] = header
                    break

        # Set defaults for essential columns
        if "date" not in mapping:
            mapping["date"] = headers[0] if headers else "date"
        if "description" not in mapping:
            mapping["description"] = headers[1] if len(headers) > 1 else "description"
        if "amount" not in mapping:
            mapping["amount"] = headers[2] if len(headers) > 2 else "amount"

        return mapping

    def parse_date(self, date_value: Any) -> datetime:
        """Parse date from various formats"""
        if pd.isna(date_value):
            return datetime.utcnow()

        date_str = str(date_value).strip()
        for date_format in self.date_formats:
            try:
                return datetime.strptime(date_str, date_format)
            except ValueError:
                continue

        # If no format matches, return current date
        return datetime.utcnow()

    def parse_amount(self, amount_value: Any, transaction_type: str = None) -> float:
        """Parse amount and handle debit/credit"""
        if pd.isna(amount_value):
            return 0.0

        try:
            amount = float(str(amount_value).replace(",", "").strip())
            if transaction_type and "credit" in str(transaction_type).lower():
                return amount
            elif transaction_type and "debit" in str(transaction_type).lower():
                return -amount
            return amount
        except ValueError:
            return 0.0

    def categorize_transaction(self, description: str) -> str:
        """Categorize transaction based on description"""
        description_lower = description.lower()

        if any(keyword in description_lower for keyword in ["grocery", "supermarket", "food", "restaurant"]):
            return "food"
        elif any(keyword in description_lower for keyword in ["fuel", "gas", "petrol", "transport"]):
            return "transport"
        elif any(keyword in description_lower for keyword in ["rent", "house", "apartment"]):
            return "rent"
        elif any(keyword in description_lower for keyword in ["education", "school", "books", "course"]):
            return "education"
        elif any(keyword in description_lower for keyword in ["medical", "health", "doctor", "medicine"]):
            return "health"
        elif any(keyword in description_lower for keyword in ["entertainment", "movie", "netflix", "game"]):
            return "entertainment"
        elif any(keyword in description_lower for keyword in ["savings", "investment", "bank"]):
            return "savings"
        else:
            return "other"

    def import_csv(self, file_content: str, user_id: str = "default") -> Dict[str, Any]:
        """Import CSV content"""
        try:
            # Read CSV content
            df = pd.read_csv(io.StringIO(file_content))

            # Detect column mapping
            column_mapping = self.detect_column_mapping(df)

            # Process each row
            transactions = []
            for _, row in df.iterrows():
                transaction = {
                    "user_id": user_id,
                    "date": self.parse_date(row.get(column_mapping.get("date"), datetime.utcnow())),
                    "description": str(row.get(column_mapping.get("description"), "")),
                    "amount": self.parse_amount(row.get(column_mapping.get("amount"))),
                    "category": str(row.get(column_mapping.get("category"), "other")),
                    "currency": str(row.get(column_mapping.get("currency"), "PKR"))
                }

                # Auto-categorize if category is missing or "other"
                if not transaction["category"] or transaction["category"].lower() == "other":
                    transaction["category"] = self.categorize_transaction(transaction["description"])

                transactions.append(transaction)

            # Save to database
            db = next(get_db())
            for txn_data in transactions:
                transaction = Transaction(
                    user_id=txn_data["user_id"],
                    date=txn_data["date"],
                    description=txn_data["description"],
                    amount=txn_data["amount"],
                    category=txn_data["category"],
                    currency=txn_data["currency"]
                )
                db.add(transaction)
            db.commit()

            return {
                "success": True,
                "message": f"Successfully imported {len(transactions)} transactions",
                "transactions_imported": len(transactions)
            }

        except Exception as e:
            return {
                "success": False,
                "message": f"Error importing CSV: {str(e)}",
                "error": str(e)
            }

    def get_sample_csv(self) -> str:
        """Get sample CSV content for user guidance"""
        sample_data = [
            ["2024-03-01", "Grocery shopping at Hyperstar", 2500, "debit", "food", "PKR"],
            ["2024-03-02", "Fuel for car", 1500, "debit", "transport", "PKR"],
            ["2024-03-03", "Monthly rent", 15000, "debit", "rent", "PKR"],
            ["2024-03-04", "Books for course", 3000, "debit", "education", "PKR"],
            ["2024-03-05", "Netflix subscription", 800, "debit", "entertainment", "PKR"]
        ]

        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["date", "description", "amount", "type", "category", "currency"])
        writer.writerows(sample_data)
        return output.getvalue()


# Create the CSV importer instance
csv_importer = CSVImporter()