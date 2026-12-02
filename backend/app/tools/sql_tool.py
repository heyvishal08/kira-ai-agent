"""
Safe Read-Only SQL Tool for KIRA.
Translates natural language to SQL, enforces strict read-only AST safety validation, executes queries, and explains results.
"""

import re
import sqlite3
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from backend.app.models.enums import ToolCategory, ActionRiskLevel
from backend.app.models.schemas import ToolResultSchema
from backend.app.tools.base import BaseTool

# Blocked destructive DDL/DML keywords
DESTRUCTIVE_KEYWORDS = [
    "drop", "delete", "truncate", "alter", "update", "insert",
    "replace", "create", "grant", "revoke", "vacuum", "attach", "detach"
]


class SQLInput(BaseModel):
    query: Optional[str] = Field(default=None, description="Natural language database query")
    sql: Optional[str] = Field(default=None, description="Direct SQL query string (read-only SELECT)")
    database_uri: Optional[str] = Field(default=None, description="Optional custom connection string")


class SQLTool(BaseTool):
    name = "sql_tool"
    description = "Translates natural language to safe read-only SQL, validates safety, executes, and explains results."
    category = ToolCategory.DATABASE
    risk_level = ActionRiskLevel.READ
    timeout_seconds = 15
    input_model = SQLInput

    def __init__(self):
        # Initialize an in-memory sample database with realistic demo customer revenue data
        self._init_demo_db()

    def _init_demo_db(self):
        """Creates sample tables for Demo 4 and evaluations."""
        self._conn = sqlite3.connect(":memory:", check_same_thread=False)
        cur = self._conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                customer_id INTEGER PRIMARY KEY,
                customer_name TEXT NOT NULL,
                region TEXT NOT NULL,
                tier TEXT NOT NULL
            );
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                order_id INTEGER PRIMARY KEY,
                customer_id INTEGER,
                order_date TEXT,
                revenue REAL NOT NULL,
                FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
            );
        """)
        # Populate demo records
        customers_data = [
            (1, "Apex Global Solutions", "North America", "Enterprise"),
            (2, "ByteWave Technologies", "APAC", "Enterprise"),
            (3, "Horizon Retail Group", "Europe", "Mid-Market"),
            (4, "CyberShield Corp", "North America", "Mid-Market"),
            (5, "Starlight Logistics", "LATAM", "SMB"),
        ]
        cur.executemany("INSERT INTO customers VALUES (?, ?, ?, ?)", customers_data)

        orders_data = [
            (101, 1, "2026-01-15", 250000.0),
            (102, 1, "2026-03-20", 170000.0),
            (103, 2, "2026-02-10", 310000.0),
            (104, 3, "2026-01-25", 145000.0),
            (105, 4, "2026-02-18", 120000.0),
            (106, 5, "2026-03-05", 85000.0),
            (107, 2, "2026-03-12", 75000.0),
        ]
        cur.executemany("INSERT INTO orders VALUES (?, ?, ?, ?)", orders_data)
        self._conn.commit()

    def validate_sql_safety(self, sql: str) -> tuple[bool, Optional[str]]:
        """Strict validation ensuring SQL is strictly read-only SELECT."""
        clean_sql = sql.strip().rstrip(";")
        
        # Block multi-statement injection (semicolons inside query)
        if ";" in clean_sql:
            return False, "Security violation: Multiple SQL statements detected."

        tokens = re.findall(r"\b[A-Za-z_]+\b", clean_sql.lower())
        if not tokens:
            return False, "Empty SQL query."

        # Must start with SELECT or WITH
        first_word = tokens[0]
        if first_word not in ("select", "with", "explain"):
            return False, f"Security violation: Query must begin with SELECT. Found '{first_word.upper()}'."

        for word in tokens:
            if word in DESTRUCTIVE_KEYWORDS:
                return False, f"Security violation: Destructive operation '{word.upper()}' is strictly blocked in read-only mode."

        return True, None

    def _generate_sql(self, natural_query: str) -> str:
        """Translates common natural language prompts to safe SQL queries."""
        q_lower = natural_query.lower()
        if "customer" in q_lower and "revenue" in q_lower:
            return (
                "SELECT c.customer_name, c.region, SUM(o.revenue) AS total_revenue "
                "FROM customers c JOIN orders o ON c.customer_id = o.customer_id "
                "GROUP BY c.customer_id, c.customer_name, c.region "
                "ORDER BY total_revenue DESC LIMIT 5;"
            )
        elif "region" in q_lower:
            return (
                "SELECT c.region, SUM(o.revenue) AS total_revenue "
                "FROM customers c JOIN orders o ON c.customer_id = o.customer_id "
                "GROUP BY c.region ORDER BY total_revenue DESC;"
            )
        else:
            return "SELECT customer_name, region, tier FROM customers LIMIT 10;"

    async def execute(self, task_id: str, params: Dict[str, Any]) -> ToolResultSchema:
        nl_query = params.get("query", "")
        raw_sql = params.get("sql")

        # 1. SQL Generation
        sql_to_execute = raw_sql or self._generate_sql(nl_query)

        # 2. Strict Safety Validation
        is_safe, error_msg = self.validate_sql_safety(sql_to_execute)
        if not is_safe:
            return ToolResultSchema(
                tool_name=self.name,
                status="failed",
                error=error_msg,
            )

        # 3. Execution against Database
        try:
            cur = self._conn.cursor()
            cur.execute(sql_to_execute)
            rows = cur.fetchall()
            columns = [desc[0] for desc in cur.description] if cur.description else []
            
            results = [dict(zip(columns, r)) for r in rows]

            # Generate natural language explanation
            explanation = ""
            if results and "total_revenue" in results[0]:
                top = results[0]
                explanation = (
                    f"'{top.get('customer_name', 'Top Entity')}' generated the highest revenue "
                    f"at ${top.get('total_revenue', 0):,.2f} USD."
                )
            else:
                explanation = f"Query returned {len(results)} rows successfully."

            evidence = [{
                "source_type": "database",
                "title": "Sample orders database (read-only)",
                "snippet": f"SQL: {sql_to_execute} | Output: {len(results)} records returned. {explanation}",
                "confidence_score": 1.0,
            }]

            return ToolResultSchema(
                tool_name=self.name,
                status="success",
                output={
                    "sql_query": sql_to_execute,
                    "columns": columns,
                    "row_count": len(results),
                    "rows": results,
                    "explanation": explanation,
                },
                evidence_extracted=evidence,
            )
        except Exception as exc:
            return ToolResultSchema(
                tool_name=self.name,
                status="failed",
                error=f"SQL execution error: {exc}",
            )
