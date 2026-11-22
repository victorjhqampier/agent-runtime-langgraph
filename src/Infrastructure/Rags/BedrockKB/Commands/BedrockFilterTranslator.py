from typing import Any

from Infrastructure.Rags.Internals.RagErrors import RagQueryError


class BedrockFilterTranslator:
    """Traduce filtros funcionales al formato de Bedrock Knowledge Bases."""

    def translate(self, filters: dict[str, Any] | None) -> dict[str, Any] | None:
        if not filters:
            return None
        try:
            return self._translate_expression(filters)
        except (TypeError, ValueError) as error:
            raise RagQueryError("Invalid Bedrock RAG filters") from error

    def _translate_expression(self, expression: dict[str, Any]) -> dict[str, Any]:
        if not isinstance(expression, dict):
            raise TypeError("Filter expression must be an object")
        if "$and" in expression:
            values = expression["$and"]
            if not isinstance(values, list) or not values:
                raise ValueError("$and must contain a non-empty list")
            return {"andAll": [self._translate_expression(value) for value in values]}
        if "$or" in expression:
            values = expression["$or"]
            if not isinstance(values, list) or not values:
                raise ValueError("$or must contain a non-empty list")
            return {"orAll": [self._translate_expression(value) for value in values]}
        if len(expression) != 1:
            raise ValueError("A filter expression must contain one field")
        key, value = next(iter(expression.items()))
        if not isinstance(key, str) or not key.strip():
            raise ValueError("Filter field must be a non-empty string")
        return {"equals": {"key": key, "value": value}}
