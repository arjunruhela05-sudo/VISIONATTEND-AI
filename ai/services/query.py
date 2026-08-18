"""Natural language query service."""

from __future__ import annotations

from ai.chains.query_chain import run_query_chain, summarize_query_results
from ai.utils.sanitize import sanitize_user_input


class QueryService:
    @staticmethod
    def ask(question: str) -> str:
        question = sanitize_user_input(question)
        df, _ = run_query_chain(question)
        if df is None:
            return "I couldn't interpret that query. Try rephrasing, e.g. 'Show students with attendance below 75%'."
        if df.empty:
            return "No matching records found."
        return summarize_query_results(question, df)
