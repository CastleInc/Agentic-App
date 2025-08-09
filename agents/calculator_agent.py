from schemas.tool_schemas import CalculatorArgs
import ast
import operator
import re

# Safe operators for evaluation
SAFE_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
}


def safe_eval(expression: str) -> float:
    """Safely evaluate mathematical expressions"""
    try:
        tree = ast.parse(expression, mode='eval')
        return _eval_node(tree.body)
    except Exception as e:
        raise ValueError(f"Invalid expression: {e}")


def _eval_node(node):
    """Recursively evaluate AST nodes"""
    if isinstance(node, ast.Constant):
        return node.value
    elif isinstance(node, ast.BinOp):
        left = _eval_node(node.left)
        right = _eval_node(node.right)
        return SAFE_OPERATORS[type(node.op)](left, right)
    elif isinstance(node, ast.UnaryOp):
        operand = _eval_node(node.operand)
        return SAFE_OPERATORS[type(node.op)](operand)
    else:
        raise ValueError(f"Unsupported operation: {type(node)}")


def run_calculator(expression):
    """Enhanced calculator that handles word problems and business calculations"""
    try:
        expr = str(expression).lower()

        # Handle percentage/commission calculations
        if any(word in expr for word in ['%', 'percent', 'commission', 'discount', 'tax', 'tip']):
            numbers = re.findall(r'\d+(?:\.\d+)?', expr)

            if len(numbers) >= 2:
                percentage = float(numbers[0])
                amount = float(numbers[1])
                result = (percentage / 100) * amount

                if 'commission' in expr:
                    return f"✅ Commission: {percentage}% of ${amount:,} = ${result:,.2f}"
                elif 'tax' in expr:
                    return f"✅ Tax: {percentage}% of ${amount:,} = ${result:,.2f}"
                elif 'discount' in expr:
                    return f"✅ Discount: {percentage}% of ${amount:,} = ${result:,.2f}"
                else:
                    return f"✅ Percentage: {percentage}% of {amount} = {result}"

        # Clean expression for standard math
        cleaned = expr
        # Remove common words but preserve numbers and operators
        words_to_remove = ['calculate', 'compute', 'solve', 'what', 'is', 'the', 'of', 'on', 'sales', 'find', 'get']
        for word in words_to_remove:
            cleaned = cleaned.replace(word, ' ')

        # Remove currency symbols and commas
        cleaned = cleaned.replace('$', '').replace(',', '').replace('%', '')

        # Keep only math symbols, numbers, and basic operators
        cleaned = re.sub(r'[^0-9+\-*/.() ]', '', cleaned)
        cleaned = ' '.join(cleaned.split()).strip()  # Clean multiple spaces

        if not cleaned:
            return f"❌ No mathematical expression found in: '{expression}'"

        # Use safe_eval for security
        result = safe_eval(cleaned)
        return f"✅ Result: {cleaned} = {result}"

    except Exception as e:
        return f"❌ Calculation error: {str(e)}"


def calculator_agent(args: CalculatorArgs) -> str:
    """Calculator agent that takes CalculatorArgs"""
    return run_calculator(args.expression)