from agents.search_agent import run_search
from agents.calculator_agent import run_calculator
from agents.document_retrieval_agent import run_document_retrieval
from agents.document_analysis_agent import run_document_analysis
from agents.multimodal_content_agent import run_multimodal_content
from agents.question_answering_agent import run_question_answering
from agents.citation_agent import run_citation
from agents.content_classification_agent import run_content_classification

TOOL_REGISTRY = {
    "search": run_search,
    "calculator": run_calculator,
    "document_retrieval": run_document_retrieval,
    "document_analysis": run_document_analysis,
    "multimodal_content": run_multimodal_content,
    "question_answering": run_question_answering,
    "citation": run_citation,
    "content_classification": run_content_classification,
}


def execute_tool(tool_name: str, input_args: dict) -> str:
    """
    Execute a tool by name with provided arguments.

    Args:
        tool_name: Name of the tool to execute
        input_args: Dictionary of arguments for the tool

    Returns:
        Tool execution result as string

    Raises:
        ValueError: If tool doesn't exist
    """
    if tool_name not in TOOL_REGISTRY:
        available_tools = ", ".join(TOOL_REGISTRY.keys())
        raise ValueError(f"No such tool: {tool_name}. Available tools: {available_tools}")

    return TOOL_REGISTRY[tool_name](**input_args)


def get_available_tools() -> list:
    """Get list of all available tool names."""
    return list(TOOL_REGISTRY.keys())


def get_tool_registry() -> dict:
    """Get the complete tool registry."""
    return TOOL_REGISTRY.copy()