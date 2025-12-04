"""Calculator agent implementation."""
import ast
import math
import operator
from typing import Any

from app.agents.base import BaseAgent


class CalculatorAgent(BaseAgent):
    """Agent for performing calculations."""

    name = "calculator"
    description = "Perform mathematical calculations. Supports basic arithmetic (+, -, *, /, **, %), and functions like sqrt, sin, cos, tan, log, exp, floor, ceil. Constants: pi, e."

    def get_input_schema(self) -> dict[str, Any]:
        """Get the JSON Schema for input parameters."""
        return {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "Mathematical expression to evaluate (e.g., '2 + 2', 'sqrt(16)', 'sin(pi/2)')",
                }
            },
            "required": ["expression"],
        }

    # Allowed operators and functions
    OPERATORS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos,
        ast.Mod: operator.mod,
        ast.FloorDiv: operator.floordiv,
    }

    FUNCTIONS = {
        "abs": abs,
        "round": round,
        "min": min,
        "max": max,
        "sum": sum,
        "sqrt": math.sqrt,
        "sin": math.sin,
        "cos": math.cos,
        "tan": math.tan,
        "log": math.log,
        "log10": math.log10,
        "exp": math.exp,
        "floor": math.floor,
        "ceil": math.ceil,
        "pi": math.pi,
        "e": math.e,
    }

    def _safe_eval(self, node: ast.AST) -> float | int:
        """Safely evaluate an AST node."""
        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)):
                return node.value
            raise ValueError(f"Invalid constant: {node.value}")

        elif isinstance(node, ast.BinOp):
            op_type = type(node.op)
            if op_type not in self.OPERATORS:
                raise ValueError(f"Unsupported operator: {op_type.__name__}")
            left = self._safe_eval(node.left)
            right = self._safe_eval(node.right)
            return self.OPERATORS[op_type](left, right)

        elif isinstance(node, ast.UnaryOp):
            op_type = type(node.op)
            if op_type not in self.OPERATORS:
                raise ValueError(f"Unsupported operator: {op_type.__name__}")
            operand = self._safe_eval(node.operand)
            return self.OPERATORS[op_type](operand)

        elif isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name):
                raise ValueError("Invalid function call")
            func_name = node.func.id
            if func_name not in self.FUNCTIONS:
                raise ValueError(f"Unknown function: {func_name}")
            args = [self._safe_eval(arg) for arg in node.args]
            return self.FUNCTIONS[func_name](*args)

        elif isinstance(node, ast.Name):
            if node.id in self.FUNCTIONS:
                value = self.FUNCTIONS[node.id]
                if isinstance(value, (int, float)):
                    return value
            raise ValueError(f"Unknown variable: {node.id}")

        elif isinstance(node, ast.Expression):
            return self._safe_eval(node.body)

        else:
            raise ValueError(f"Unsupported expression type: {type(node).__name__}")

    async def execute(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """Evaluate a mathematical expression."""
        expression = input_data.get("expression", "")
        if not expression:
            return {"error": "Expression is required"}

        try:
            # Parse the expression
            tree = ast.parse(expression, mode="eval")
            result = self._safe_eval(tree)

            # Format result
            if isinstance(result, float):
                if result.is_integer():
                    result = int(result)
                else:
                    result = round(result, 10)

            return {
                "expression": expression,
                "result": result,
            }

        except ZeroDivisionError:
            return {"error": "Division by zero"}
        except (ValueError, SyntaxError) as e:
            return {"error": f"Invalid expression: {str(e)}"}
        except Exception as e:
            return {"error": f"Calculation error: {str(e)}"}
