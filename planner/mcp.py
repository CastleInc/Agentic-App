from llama.llama_interface import ask_llama
import json
import re

SYSTEM_PROMPT = """
You're a multi-step planner for an AI assistant. For the user input, generate a JSON array.
Each item has:
- step: step number
- tool: which agent/tool to call  
- args: required parameters
- description: what this step does

Available tools: [
    "calculator", "search", "document_retrieval", "document_analysis", 
    "multimodal_content", "question_answering", "citation", "content_classification"
]

Tool descriptions:
- calculator: Mathematical calculations (args: {expression})
- search: Web search (args: {query})
- document_retrieval: Find documents (args: {query, file_type, limit})
- document_analysis: Analyze content (args: {query, analysis_type})
- multimodal_content: Handle images/mixed content (args: {query, content_preference})
- question_answering: Answer questions (args: {question, context_limit})
- citation: Generate citations (args: {content_query, citation_style})
- content_classification: Classify content (args: {classification_type})

IMPORTANT: Return ONLY the JSON array, no other text. Example format:
[{"step": 1, "tool": "calculator", "args": {"expression": "2+3"}, "description": "Calculate math"}]
"""


def rule_based_fallback(user_input: str):
    """Rule-based planner when LLaMA fails"""
    query_lower = user_input.lower().strip()

    # Math detection - look for numbers and operators
    has_math = re.search(r'\d+\s*[+\-*/()]\s*\d+', user_input)
    math_keywords = ['calculate', 'math', 'sum', 'multiply', 'divide', 'add', 'subtract', 'compute']

    # Keyword detection
    search_keywords = ['search', 'find', 'look up', 'google', 'web', 'internet']
    doc_keywords = ['document', 'pdf', 'file', 'retrieve', 'analyze', 'summary']

    if has_math or any(keyword in query_lower for keyword in math_keywords):
        return [{
            "step": 1,
            "tool": "calculator",
            "args": {"expression": user_input},
            "description": f"Calculate mathematical expression: {user_input}"
        }]
    elif any(keyword in query_lower for keyword in search_keywords):
        return [{
            "step": 1,
            "tool": "search",
            "args": {"query": user_input},
            "description": f"Search for: {user_input}"
        }]
    elif any(keyword in query_lower for keyword in doc_keywords):
        return [{
            "step": 1,
            "tool": "document_retrieval",
            "args": {"query": user_input, "limit": 5},
            "description": f"Retrieve documents about: {user_input}"
        }]
    else:
        return [{
            "step": 1,
            "tool": "question_answering",
            "args": {"question": user_input, "context_limit": 3},
            "description": f"Answer question: {user_input}"
        }]


def clean_llama_response(response: str) -> str:
    """Extract JSON from LLaMA response"""
    # Remove common prefixes/suffixes
    response = response.strip()

    # Look for JSON array pattern
    json_match = re.search(r'\[.*\]', response, re.DOTALL)
    if json_match:
        return json_match.group(0)

    return response


def generate_plan(user_input: str):
    try:
        prompt = f"{SYSTEM_PROMPT}\nUser Input: {user_input}\nGenerate execution plan as JSON array:"
        response = ask_llama(prompt)

        # Clean the response
        cleaned_response = clean_llama_response(response)

        # Parse JSON
        plan = json.loads(cleaned_response)

        # Validate plan structure
        if not isinstance(plan, list):
            raise ValueError("Plan must be a list")

        # Ensure proper format
        for i, step in enumerate(plan):
            if not isinstance(step, dict):
                raise ValueError(f"Step {i} must be a dictionary")
            if "step" not in step:
                step["step"] = i + 1
            if "tool" not in step:
                raise ValueError(f"Step {i} missing 'tool' field")
            if "args" not in step:
                step["args"] = {}
            if "description" not in step:
                step["description"] = f"Execute {step.get('tool', 'unknown')} tool"

        return plan

    except Exception as e:
        print(f"⚠️ LLaMA planner failed: {e}, using rule-based fallback")
        return rule_based_fallback(user_input)