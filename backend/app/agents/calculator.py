"""Calculator agent implementation with expression evaluation, unit conversion, and statistics."""
import ast
import math
import operator
import statistics as stats
from typing import Any

from app.agents.base import BaseAgent


class CalculatorAgent(BaseAgent):
    """Agent for performing calculations.
    
    Supports:
    - calculate(expression) - 安全的數學運算
    - convert_unit(value, from_unit, to_unit) - 單位轉換
    - statistics(numbers, operation) - 統計運算
    """

    name = "calculator"
    description = "Perform mathematical calculations, unit conversions, and statistical operations. Supports basic arithmetic, functions (sqrt, sin, cos, log), unit conversion (length, weight, temperature), and statistics (mean, median, std)."

    # Unit conversion factors (to base units)
    UNIT_CONVERSIONS = {
        # Length (base: meters)
        "length": {
            "m": 1.0,
            "km": 1000.0,
            "cm": 0.01,
            "mm": 0.001,
            "mi": 1609.344,
            "mile": 1609.344,
            "miles": 1609.344,
            "ft": 0.3048,
            "feet": 0.3048,
            "foot": 0.3048,
            "in": 0.0254,
            "inch": 0.0254,
            "inches": 0.0254,
            "yd": 0.9144,
            "yard": 0.9144,
            "yards": 0.9144,
        },
        # Weight (base: kilograms)
        "weight": {
            "kg": 1.0,
            "g": 0.001,
            "mg": 0.000001,
            "lb": 0.453592,
            "lbs": 0.453592,
            "pound": 0.453592,
            "pounds": 0.453592,
            "oz": 0.0283495,
            "ounce": 0.0283495,
            "ounces": 0.0283495,
            "ton": 1000.0,
            "tons": 1000.0,
        },
        # Time (base: seconds)
        "time": {
            "s": 1.0,
            "sec": 1.0,
            "second": 1.0,
            "seconds": 1.0,
            "min": 60.0,
            "minute": 60.0,
            "minutes": 60.0,
            "h": 3600.0,
            "hr": 3600.0,
            "hour": 3600.0,
            "hours": 3600.0,
            "d": 86400.0,
            "day": 86400.0,
            "days": 86400.0,
            "week": 604800.0,
            "weeks": 604800.0,
        },
        # Volume (base: liters)
        "volume": {
            "l": 1.0,
            "liter": 1.0,
            "liters": 1.0,
            "ml": 0.001,
            "gal": 3.78541,
            "gallon": 3.78541,
            "gallons": 3.78541,
            "qt": 0.946353,
            "quart": 0.946353,
            "pt": 0.473176,
            "pint": 0.473176,
            "cup": 0.236588,
            "cups": 0.236588,
        },
        # Data (base: bytes)
        "data": {
            "b": 1.0,
            "byte": 1.0,
            "bytes": 1.0,
            "kb": 1024.0,
            "mb": 1024.0 ** 2,
            "gb": 1024.0 ** 3,
            "tb": 1024.0 ** 4,
        },
    }

    # Allowed operators and functions for safe eval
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
        "asin": math.asin,
        "acos": math.acos,
        "atan": math.atan,
        "log": math.log,
        "log10": math.log10,
        "log2": math.log2,
        "exp": math.exp,
        "floor": math.floor,
        "ceil": math.ceil,
        "pow": pow,
        "pi": math.pi,
        "e": math.e,
    }

    def get_input_schema(self) -> dict[str, Any]:
        """Get the JSON Schema for input parameters."""
        return {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["calculate", "convert", "statistics"],
                    "default": "calculate",
                    "description": "Action type: 'calculate' for math expressions, 'convert' for unit conversion, 'statistics' for statistical operations",
                },
                "expression": {
                    "type": "string",
                    "description": "Mathematical expression to evaluate (e.g., '2 + 2', 'sqrt(16)', 'sin(pi/2)'). Required for 'calculate' action.",
                },
                "value": {
                    "type": "number",
                    "description": "Value to convert. Required for 'convert' action.",
                },
                "from_unit": {
                    "type": "string",
                    "description": "Source unit (e.g., 'km', 'lb', 'celsius'). Required for 'convert' action.",
                },
                "to_unit": {
                    "type": "string",
                    "description": "Target unit (e.g., 'm', 'kg', 'fahrenheit'). Required for 'convert' action.",
                },
                "numbers": {
                    "type": "array",
                    "items": {"type": "number"},
                    "description": "Array of numbers for statistical operations. Required for 'statistics' action.",
                },
                "operation": {
                    "type": "string",
                    "enum": ["mean", "median", "mode", "std", "variance", "sum", "min", "max", "count"],
                    "default": "mean",
                    "description": "Statistical operation to perform.",
                },
            },
            "required": ["action"],
        }

    async def execute(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """Execute calculator operation."""
        action = input_data.get("action", "calculate")

        if action == "calculate":
            return await self._calculate(input_data)
        elif action == "convert":
            return await self._convert_unit(input_data)
        elif action == "statistics":
            return await self._statistics(input_data)
        else:
            return {"error": f"Unknown action: {action}"}

    async def _calculate(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """Evaluate a mathematical expression safely."""
        expression = input_data.get("expression", "")
        if not expression:
            return {"error": "Expression is required for 'calculate' action"}

        try:
            tree = ast.parse(expression, mode="eval")
            result = self._safe_eval(tree)

            # Format result
            if isinstance(result, float):
                if result.is_integer():
                    result = int(result)
                else:
                    result = round(result, 10)

            return {
                "action": "calculate",
                "expression": expression,
                "result": result,
            }

        except ZeroDivisionError:
            return {"error": "Division by zero"}
        except (ValueError, SyntaxError) as e:
            return {"error": f"Invalid expression: {str(e)}"}
        except Exception as e:
            return {"error": f"Calculation error: {str(e)}"}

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

    async def _convert_unit(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """Convert between units."""
        value = input_data.get("value")
        from_unit = input_data.get("from_unit", "").lower().strip()
        to_unit = input_data.get("to_unit", "").lower().strip()

        if value is None:
            return {"error": "Value is required for 'convert' action"}
        if not from_unit or not to_unit:
            return {"error": "Both from_unit and to_unit are required"}

        # Handle temperature conversion separately
        if from_unit in ("c", "celsius", "°c") or to_unit in ("c", "celsius", "°c"):
            return self._convert_temperature(value, from_unit, to_unit)

        # Find the unit category
        from_category = None
        to_category = None
        from_factor = None
        to_factor = None

        for category, units in self.UNIT_CONVERSIONS.items():
            if from_unit in units:
                from_category = category
                from_factor = units[from_unit]
            if to_unit in units:
                to_category = category
                to_factor = units[to_unit]

        if from_category is None:
            return {"error": f"Unknown unit: {from_unit}"}
        if to_category is None:
            return {"error": f"Unknown unit: {to_unit}"}
        if from_category != to_category:
            return {"error": f"Cannot convert between {from_category} and {to_category}"}

        # Convert: value -> base unit -> target unit
        base_value = value * from_factor
        result = base_value / to_factor

        # Format result
        if isinstance(result, float) and result.is_integer():
            result = int(result)
        else:
            result = round(result, 10)

        return {
            "action": "convert",
            "value": value,
            "from_unit": from_unit,
            "to_unit": to_unit,
            "result": result,
            "category": from_category,
        }

    def _convert_temperature(
        self, value: float, from_unit: str, to_unit: str
    ) -> dict[str, Any]:
        """Convert temperature between Celsius, Fahrenheit, and Kelvin."""
        # Normalize unit names
        unit_map = {
            "c": "celsius", "celsius": "celsius", "°c": "celsius",
            "f": "fahrenheit", "fahrenheit": "fahrenheit", "°f": "fahrenheit",
            "k": "kelvin", "kelvin": "kelvin",
        }
        
        from_normalized = unit_map.get(from_unit)
        to_normalized = unit_map.get(to_unit)

        if from_normalized is None:
            return {"error": f"Unknown temperature unit: {from_unit}"}
        if to_normalized is None:
            return {"error": f"Unknown temperature unit: {to_unit}"}

        # Convert to Celsius first
        if from_normalized == "celsius":
            celsius = value
        elif from_normalized == "fahrenheit":
            celsius = (value - 32) * 5 / 9
        else:  # kelvin
            celsius = value - 273.15

        # Convert from Celsius to target
        if to_normalized == "celsius":
            result = celsius
        elif to_normalized == "fahrenheit":
            result = celsius * 9 / 5 + 32
        else:  # kelvin
            result = celsius + 273.15

        result = round(result, 4)

        return {
            "action": "convert",
            "value": value,
            "from_unit": from_unit,
            "to_unit": to_unit,
            "result": result,
            "category": "temperature",
        }

    async def _statistics(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """Perform statistical operations on numbers."""
        numbers = input_data.get("numbers", [])
        operation = input_data.get("operation", "mean")

        if not numbers:
            return {"error": "Numbers array is required for 'statistics' action"}
        if not isinstance(numbers, list) or not all(isinstance(n, (int, float)) for n in numbers):
            return {"error": "Numbers must be an array of numbers"}

        try:
            if operation == "mean":
                result = stats.mean(numbers)
            elif operation == "median":
                result = stats.median(numbers)
            elif operation == "mode":
                result = stats.mode(numbers)
            elif operation == "std":
                result = stats.stdev(numbers) if len(numbers) > 1 else 0
            elif operation == "variance":
                result = stats.variance(numbers) if len(numbers) > 1 else 0
            elif operation == "sum":
                result = sum(numbers)
            elif operation == "min":
                result = min(numbers)
            elif operation == "max":
                result = max(numbers)
            elif operation == "count":
                result = len(numbers)
            else:
                return {"error": f"Unknown operation: {operation}"}

            # Format result
            if isinstance(result, float):
                result = round(result, 10)

            return {
                "action": "statistics",
                "numbers": numbers,
                "operation": operation,
                "result": result,
                "count": len(numbers),
            }

        except stats.StatisticsError as e:
            return {"error": f"Statistics error: {str(e)}"}
        except Exception as e:
            return {"error": f"Calculation error: {str(e)}"}
