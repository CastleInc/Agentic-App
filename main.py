import uuid
from fastapi import FastAPI, Request
from datetime import datetime

# Import database components with error handling
try:
    from db.model import Conversation, Message
    from db.crud import save_conversation, save_message
except ImportError:
    print("Database models not available - using placeholders")


    class Conversation:
        def __init__(self, **kwargs): pass


    class Message:
        def __init__(self, **kwargs): pass


    def save_conversation(conv_data):
        return True


    def save_message(msg_data):
        return True

# Import planner with enhanced routing
try:
    from planner.mcp import generate_plan as original_generate_plan

    print("Original planner imported - using override")


    def generate_plan(query):
        """Enhanced planner with better routing logic"""
        query_lower = query.lower().strip()

        # Math expressions - look for numbers and operators
        import re
        has_math = re.search(r'\d+\s*[+\-*/]\s*\d+', query_lower)

        math_keywords = ['calculate', 'math', 'sum', 'multiply', 'divide', 'add', 'subtract', 'compute', '%', 'percent',
                         'commission']
        search_keywords = ['search', 'find', 'look up', 'google', 'web', 'internet']
        doc_keywords = ['document', 'pdf', 'file', 'retrieve', 'analyze']

        # Priority routing
        if has_math or any(keyword in query_lower for keyword in math_keywords):
            return [{"step": 1, "tool": "calculator", "args": {"expression": query}}]
        elif any(keyword in query_lower for keyword in search_keywords):
            return [{"step": 1, "tool": "search", "args": {"query": query}}]
        elif any(keyword in query_lower for keyword in doc_keywords):
            return [{"step": 1, "tool": "document_retrieval", "args": {"query": query}}]
        else:
            return [{"step": 1, "tool": "question_answering", "args": {"question": query, "context_limit": 3}}]

except ImportError:
    print("Planner not available - using enhanced fallback")


    def generate_plan(query):
        # Fallback planner logic (same as above)
        query_lower = query.lower().strip()
        import re
        has_math = re.search(r'\d+\s*[+\-*/]\s*\d+', query_lower)

        math_keywords = ['calculate', 'math', 'sum', 'multiply', 'divide', 'add', 'subtract', 'compute', '%', 'percent',
                         'commission']
        search_keywords = ['search', 'find', 'look up', 'google', 'web', 'internet']
        doc_keywords = ['document', 'pdf', 'file', 'retrieve', 'analyze']

        if has_math or any(keyword in query_lower for keyword in math_keywords):
            return [{"step": 1, "tool": "calculator", "args": {"expression": query}}]
        elif any(keyword in query_lower for keyword in search_keywords):
            return [{"step": 1, "tool": "search", "args": {"query": query}}]
        elif any(keyword in query_lower for keyword in doc_keywords):
            return [{"step": 1, "tool": "document_retrieval", "args": {"query": query}}]
        else:
            return [{"step": 1, "tool": "question_answering", "args": {"question": query, "context_limit": 3}}]

# Import all agents - direct imports (no fallbacks)
from agents.calculator_agent import run_calculator
from agents.search_agent import run_search
from agents.document_retrieval_agent import run_document_retrieval
from agents.question_answering_agent import run_question_answering


# Import optional agents with fallbacks
def create_fallback_agent(name):
    return lambda *args, **kwargs: f"{name} agent not implemented yet"


try:
    from agents.document_analysis_agent import run_document_analysis
except ImportError:
    run_document_analysis = create_fallback_agent("Document Analysis")

try:
    from agents.multimodal_content_agent import run_multimodal_content
except ImportError:
    run_multimodal_content = create_fallback_agent("Multimodal Content")

try:
    from agents.citation_agent import run_citation
except ImportError:
    run_citation = create_fallback_agent("Citation")

try:
    from agents.content_classification_agent import run_content_classification
except ImportError:
    run_content_classification = create_fallback_agent("Content Classification")

app = FastAPI()

# Tool mapping for all available agents
AVAILABLE_TOOLS = {
    "calculator": run_calculator,
    "search": run_search,
    "document_retrieval": run_document_retrieval,
    "question_answering": run_question_answering,
    "document_analysis": run_document_analysis,
    "multimodal_content": run_multimodal_content,
    "citation": run_citation,
    "content_classification": run_content_classification,
}


def execute_tool(tool_name, tool_args):
    """Execute a tool with the provided arguments"""
    if tool_name not in AVAILABLE_TOOLS:
        return f"Unknown tool: {tool_name}"

    try:
        if tool_name == "calculator":
            return AVAILABLE_TOOLS[tool_name](tool_args.get("expression", ""))
        elif tool_name == "search":
            return AVAILABLE_TOOLS[tool_name](tool_args.get("query", ""))
        elif tool_name == "document_retrieval":
            return AVAILABLE_TOOLS[tool_name](
                query=tool_args.get("query", ""),
                file_type=tool_args.get("file_type"),
                limit=tool_args.get("limit", 5)
            )
        elif tool_name == "question_answering":
            return AVAILABLE_TOOLS[tool_name](
                question=tool_args.get("question", ""),
                context_limit=tool_args.get("context_limit", 3)
            )
        elif tool_name == "document_analysis":
            return AVAILABLE_TOOLS[tool_name](
                query=tool_args.get("query", ""),
                analysis_type=tool_args.get("analysis_type", "summary")
            )
        elif tool_name == "multimodal_content":
            return AVAILABLE_TOOLS[tool_name](
                query=tool_args.get("query", ""),
                content_preference=tool_args.get("content_preference", "any")
            )
        elif tool_name == "citation":
            return AVAILABLE_TOOLS[tool_name](
                content_query=tool_args.get("content_query", ""),
                citation_style=tool_args.get("citation_style", "apa")
            )
        elif tool_name == "content_classification":
            return AVAILABLE_TOOLS[tool_name](
                classification_type=tool_args.get("classification_type", "by_topic")
            )
        else:
            return AVAILABLE_TOOLS[tool_name](tool_args)
    except Exception as e:
        return f"Error executing {tool_name}: {str(e)}"


@app.get("/")
async def root():
    """Root endpoint for basic health check"""
    return {
        "message": "GenAI Multi-Agent System API",
        "version": "1.0.0",
        "available_endpoints": [
            "/genai/ask",
            "/genai/tools",
            "/genai/conversation/{conversation_id}",
            "/health"
        ]
    }


@app.post("/genai/ask")
async def ask_genai(request: Request):
    """Main endpoint for processing GenAI queries with multi-agent support."""
    try:
        data = await request.json()
        query = data.get("query", "")
        conv_id = data.get("conversation_id", str(uuid.uuid4()))

        if not query.strip():
            return {"error": "Query cannot be empty", "conversation_id": conv_id}

        # Save conversation
        try:
            conversation_data = {
                "id": conv_id,
                "topic": "Auto",
                "created_at": datetime.now().isoformat()
            }
            save_conversation(conversation_data)
        except Exception as db_error:
            print(f"Database save error: {db_error}")

        # Save user message
        try:
            user_message_data = {
                "conversation_id": conv_id,
                "sender": "user",
                "content": query,
                "created_at": datetime.now().isoformat()
            }
            save_message(user_message_data)
        except Exception as db_error:
            print(f"Message save error: {db_error}")

        # Generate execution plan
        plan = generate_plan(query)
        results = []

        # Execute each step in the plan
        for step in plan:
            tool_name = step.get("tool")
            tool_args = step.get("args", {})

            # Execute the tool
            result = execute_tool(tool_name, tool_args)

            # Save agent response
            try:
                agent_message_data = {
                    "conversation_id": conv_id,
                    "sender": "genai",
                    "content": str(result),
                    "tool_used": tool_name,
                    "created_at": datetime.now().isoformat()
                }
                save_message(agent_message_data)
            except Exception as db_error:
                print(f"Agent message save error: {db_error}")

            results.append({
                "step": step.get("step", len(results) + 1),
                "tool": tool_name,
                "result": str(result),
                "success": not result.startswith("Error") and not result.startswith("Unknown")
            })

        # Generate final response summary
        if results:
            final_response = "Query processed successfully with the following results:\n\n"
            for i, result in enumerate(results, 1):
                status = "✅" if result["success"] else "❌"
                final_response += f"{status} Step {i} ({result['tool']}): \n{result['result']}\n\n"
        else:
            final_response = "No valid tools were executed for this query."

        # Save final summary
        try:
            summary_message_data = {
                "conversation_id": conv_id,
                "sender": "genai",
                "content": final_response,
                "tool_used": "summary",
                "created_at": datetime.now().isoformat()
            }
            save_message(summary_message_data)
        except Exception as db_error:
            print(f"Summary save error: {db_error}")

        return {
            "conversation_id": conv_id,
            "query": query,
            "plan": plan,
            "results": results,
            "final_response": final_response,
            "success": True
        }

    except Exception as e:
        error_response = f"Error processing query: {str(e)}"
        return {
            "conversation_id": conv_id if 'conv_id' in locals() else str(uuid.uuid4()),
            "query": query if 'query' in locals() else "",
            "error": error_response,
            "success": False
        }


@app.get("/genai/tools")
async def list_available_tools():
    """Endpoint to list all available tools and their capabilities."""
    tool_descriptions = {
        "calculator": "Perform mathematical calculations and business computations",
        "search": "Search the web for information",
        "document_retrieval": "Retrieve relevant documents from knowledge base",
        "question_answering": "Answer questions based on knowledge base",
        "document_analysis": "Analyze and summarize retrieved documents",
        "multimodal_content": "Handle different content types (PDF, text, images)",
        "citation": "Generate citations for retrieved content",
        "content_classification": "Classify and organize knowledge base content"
    }

    return {
        "available_tools": list(AVAILABLE_TOOLS.keys()),
        "tool_descriptions": tool_descriptions,
        "total_tools": len(AVAILABLE_TOOLS)
    }


@app.get("/genai/conversation/{conversation_id}")
async def get_conversation(conversation_id: str):
    """Retrieve conversation history by ID."""
    try:
        return {
            "conversation_id": conversation_id,
            "messages": "Implement get_messages_by_conversation_id in your CRUD",
            "success": True
        }
    except Exception as e:
        return {
            "conversation_id": conversation_id,
            "error": str(e),
            "success": False
        }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "available_tools": len(AVAILABLE_TOOLS),
        "service": "GenAI Multi-Agent System"
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)