# professional_athena.py - LangGraph-powered Athena
"""
Professional Athena with LangGraph workflow orchestration
This demonstrates production-ready AI agent architecture using industry standards
"""

import asyncio
import json
from datetime import datetime
from typing import TypedDict, Annotated, List, Dict, Any, Optional
import operator

# LangGraph imports
from langgraph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_core.tools import tool

# Observability (when LangSmith is available)
try:
    from langsmith import traceable
    LANGSMITH_AVAILABLE = True
except ImportError:
    # Fallback decorator when LangSmith isn't available
    def traceable(name=None):
        def decorator(func):
            return func
        return decorator
    LANGSMITH_AVAILABLE = False

# Our existing components
from robust_file_server import RobustFileServer
from ai_brain import AthenaBrain

class AthenaState(TypedDict):
    """Professional state management for Athena workflow"""
    messages: Annotated[List[HumanMessage | AIMessage], operator.add]
    user_id: str
    query: str
    intent_classification: Dict[str, Any]
    memory_context: Dict[str, Any]
    execution_plan: Dict[str, Any]
    tool_results: List[Dict[str, Any]]
    safety_check: Dict[str, bool]
    quality_score: float
    final_response: str
    metadata: Dict[str, Any]

class ProfessionalAthena:
    """Production-ready Athena with LangGraph orchestration"""
    
    def __init__(self):
        print("🏗️ Initializing Professional Athena...")
        
        # Initialize components
        self.file_server = RobustFileServer("./data")
        self.ai_brain = AthenaBrain()
        
        # Professional workflow
        self.workflow = self.build_professional_workflow()
        
        # Available tools for LangGraph
        self.tools = self.setup_tools()
        
        print("✅ Professional Athena initialized with LangGraph workflow")
    
    def setup_tools(self) -> List:
        """Setup tools that LangGraph can use"""
        
        @tool
        async def list_family_files(directory: str = ".", pattern: str = "*") -> Dict[str, Any]:
            """List files in the family directory"""
            result = await self.file_server.call_tool("list_files", directory=directory, pattern=pattern)
            return result
        
        @tool 
        async def read_family_document(path: str) -> Dict[str, Any]:
            """Read a family document or file"""
            result = await self.file_server.call_tool("read_file", path=path)
            return result
        
        @tool
        async def get_file_information(path: str) -> Dict[str, Any]:
            """Get detailed information about a file"""
            result = await self.file_server.call_tool("file_info", path=path)
            return result
        
        return [list_family_files, read_family_document, get_file_information]
    
    def build_professional_workflow(self) -> StateGraph:
        """Build production-grade workflow with proper error handling"""
        
        workflow = StateGraph(AthenaState)
        
        # Add workflow nodes
        workflow.add_node("classify_intent", self.classify_user_intent)
        workflow.add_node("retrieve_memory", self.retrieve_memory_context)
        workflow.add_node("plan_execution", self.create_execution_plan)
        workflow.add_node("safety_check", self.perform_safety_check)
        workflow.add_node("execute_tools", ToolNode(self.tools))
        workflow.add_node("validate_response", self.validate_response_quality)
        workflow.add_node("synthesize_response", self.synthesize_final_response)
        workflow.add_node("handle_error", self.handle_workflow_error)
        
        # Define workflow edges
        workflow.add_edge(START, "classify_intent")
        workflow.add_edge("classify_intent", "retrieve_memory")
        workflow.add_edge("retrieve_memory", "plan_execution")
        
        # Conditional routing based on execution plan
        workflow.add_conditional_edges(
            "plan_execution",
            self.route_execution_strategy,
            {
                "safe_execution": "execute_tools",
                "safety_check": "safety_check",
                "error": "handle_error"
            }
        )
        
        workflow.add_edge("safety_check", "execute_tools")
        workflow.add_edge("execute_tools", "validate_response")
        
        # Quality-based routing
        workflow.add_conditional_edges(
            "validate_response", 
            self.route_quality_decision,
            {
                "synthesize": "synthesize_response",
                "retry": "execute_tools",
                "error": "handle_error"
            }
        )
        
        workflow.add_edge("synthesize_response", END)
        workflow.add_edge("handle_error", END)
        
        return workflow.compile()
    
    @traceable(name="classify_intent")
    async def classify_user_intent(self, state: AthenaState) -> Dict[str, Any]:
        """Classify user intent for better routing"""
        query = state["query"]
        
        # Use AI brain for intent classification
        available_tools = {
            "files": {
                "server_name": "athena-file-server",
                "tools": [
                    {"name": "list_files", "description": "List files", "parameters": ["directory", "pattern"]},
                    {"name": "read_file", "description": "Read file", "parameters": ["path"]},
                    {"name": "file_info", "description": "Get file info", "parameters": ["path"]}
                ]
            }
        }
        
        try:
            understanding = await self.ai_brain.understand_query(query, available_tools)
            
            classification = {
                "intent": understanding.get("understanding", "Unknown intent"),
                "confidence": understanding.get("confidence", 0.5),
                "category": self._categorize_family_query(query),
                "complexity": self._assess_query_complexity(understanding),
                "requires_tools": len(understanding.get("action_plan", [])) > 0
            }
            
            return {
                "intent_classification": classification,
                "metadata": {
                    "classification_timestamp": datetime.now().isoformat(),
                    "ai_understanding": understanding
                }
            }
        
        except Exception as e:
            return {
                "intent_classification": {
                    "intent": "Classification failed",
                    "confidence": 0.1,
                    "category": "error",
                    "complexity": "unknown",
                    "requires_tools": False,
                    "error": str(e)
                }
            }
    
    def _categorize_family_query(self, query: str) -> str:
        """Categorize queries by family domain"""
        query_lower = query.lower()
        
        if any(word in query_lower for word in ["school", "teacher", "homework", "assignment"]):
            return "education"
        elif any(word in query_lower for word in ["payment", "bill", "cost", "money", "pay"]):
            return "finances"
        elif any(word in query_lower for word in ["schedule", "calendar", "appointment", "meeting"]):
            return "scheduling"
        elif any(word in query_lower for word in ["party", "birthday", "event", "celebration"]):
            return "events"
        elif any(word in query_lower for word in ["file", "document", "read", "find", "show"]):
            return "documents"
        else:
            return "general"
    
    def _assess_query_complexity(self, understanding: Dict) -> str:
        """Assess query complexity for routing decisions"""
        action_plan = understanding.get("action_plan", [])
        
        if len(action_plan) == 0:
            return "simple"
        elif len(action_plan) == 1:
            return "moderate"
        else:
            return "complex"
    
    @traceable(name="retrieve_memory")
    async def retrieve_memory_context(self, state: AthenaState) -> Dict[str, Any]:
        """Retrieve relevant memory context (placeholder for Mem0 integration)"""
        query = state["query"]
        user_id = state["user_id"]
        
        # TODO: Replace with Mem0 integration
        # For now, use basic conversation memory from AI brain
        context = self.ai_brain.get_conversation_context()
        
        memory_context = {
            "previous_conversations": context,
            "user_preferences": {},  # TODO: Mem0 user preferences
            "family_patterns": {},   # TODO: Mem0 family patterns
            "relevant_facts": [],    # TODO: Mem0 semantic search
            "context_strength": 0.3  # Low without proper memory system
        }
        
        return {"memory_context": memory_context}
    
    @traceable(name="create_execution_plan")
    async def create_execution_plan(self, state: AthenaState) -> Dict[str, Any]:
        """Create execution plan based on intent and memory"""
        classification = state["intent_classification"]
        memory_context = state["memory_context"]
        
        # Create execution plan
        plan = {
            "strategy": self._determine_execution_strategy(classification),
            "tools_needed": self._identify_required_tools(classification),
            "safety_required": self._assess_safety_requirements(classification),
            "expected_complexity": classification.get("complexity", "moderate"),
            "timeout_seconds": self._calculate_timeout(classification)
        }
        
        return {"execution_plan": plan}
    
    def _determine_execution_strategy(self, classification: Dict) -> str:
        """Determine the best execution strategy"""
        if classification.get("confidence", 0) < 0.3:
            return "clarification_needed"
        elif classification.get("category") in ["finances", "education"]:
            return "safe_execution"  # Extra care for sensitive family data
        else:
            return "standard_execution"
    
    def _identify_required_tools(self, classification: Dict) -> List[str]:
        """Identify which tools are needed"""
        if classification.get("category") == "documents":
            return ["list_family_files", "read_family_document"]
        else:
            return []
    
    def _assess_safety_requirements(self, classification: Dict) -> bool:
        """Assess if safety check is needed"""
        sensitive_categories = ["finances", "education", "personal"]
        return classification.get("category") in sensitive_categories
    
    def _calculate_timeout(self, classification: Dict) -> int:
        """Calculate appropriate timeout based on complexity"""
        complexity = classification.get("complexity", "moderate")
        timeouts = {"simple": 10, "moderate": 30, "complex": 60}
        return timeouts.get(complexity, 30)
    
    def route_execution_strategy(self, state: AthenaState) -> str:
        """Route based on execution plan"""
        plan = state["execution_plan"]
        strategy = plan.get("strategy", "standard_execution")
        
        if strategy == "clarification_needed":
            return "error"
        elif plan.get("safety_required", False):
            return "safety_check"
        else:
            return "safe_execution"
    
    @traceable(name="safety_check")
    async def perform_safety_check(self, state: AthenaState) -> Dict[str, Any]:
        """Perform safety validation for family data"""
        query = state["query"]
        classification = state["intent_classification"]
        
        safety_checks = {
            "child_data_protection": self._check_child_data_access(query),
            "privacy_preservation": self._check_privacy_implications(query),
            "age_appropriate": self._check_age_appropriateness(query),
            "financial_safety": self._check_financial_safety(query, classification)
        }
        
        all_safe = all(safety_checks.values())
        
        return {
            "safety_check": {
                "passed": all_safe,
                "details": safety_checks,
                "timestamp": datetime.now().isoformat()
            }
        }
    
    def _check_child_data_access(self, query: str) -> bool:
        """Check if query might expose child data inappropriately"""
        # Simple heuristic - in production, this would be more sophisticated
        sharing_words = ["share", "post", "send", "email", "publish"]
        child_words = ["kid", "child", "school", "teacher", "grade"]
        
        has_sharing = any(word in query.lower() for word in sharing_words)
        has_child_context = any(word in query.lower() for word in child_words)
        
        return not (has_sharing and has_child_context)
    
    def _check_privacy_implications(self, query: str) -> bool:
        """Check for privacy concerns"""
        # Placeholder for privacy validation logic
        return True
    
    def _check_age_appropriateness(self, query: str) -> bool:
        """Check if response would be age-appropriate"""
        # Placeholder for age appropriateness check
        return True
    
    def _check_financial_safety(self, query: str, classification: Dict) -> bool:
        """Check financial safety for money-related queries"""
        if classification.get("category") != "finances":
            return True
        
        # Check for potential harmful financial actions
        harmful_financial = ["delete payment", "cancel all", "send money", "transfer"]
        return not any(phrase in query.lower() for phrase in harmful_financial)
    
    @traceable(name="validate_response")
    async def validate_response_quality(self, state: AthenaState) -> Dict[str, Any]:
        """Validate response quality and decide next action"""
        tool_results = state.get("tool_results", [])
        
        if not tool_results:
            quality_score = 0.1
            validation_result = "retry"
        else:
            # Check if tools executed successfully
            successful_results = [r for r in tool_results if r.get("success", False)]
            quality_score = len(successful_results) / len(tool_results) if tool_results else 0
            
            if quality_score >= 0.8:
                validation_result = "synthesize"
            elif quality_score >= 0.3:
                validation_result = "synthesize"  # Partial success still useful
            else:
                validation_result = "retry"
        
        return {
            "quality_score": quality_score,
            "validation_result": validation_result
        }
    
    def route_quality_decision(self, state: AthenaState) -> str:
        """Route based on quality validation"""
        return state.get("validation_result", "error")
    
    @traceable(name="synthesize_response")
    async def synthesize_final_response(self, state: AthenaState) -> Dict[str, Any]:
        """Synthesize final response using AI brain"""
        query = state["query"]
        tool_results = state.get("tool_results", [])
        
        try:
            # Use AI brain to synthesize response
            final_response = await self.ai_brain.synthesize_results(query, tool_results)
            
            return {
                "final_response": final_response,
                "metadata": {
                    "synthesis_timestamp": datetime.now().isoformat(),
                    "synthesis_method": "ai_brain_synthesis"
                }
            }
        
        except Exception as e:
            return {
                "final_response": f"I encountered an issue processing your request: {str(e)}",
                "metadata": {
                    "synthesis_error": str(e),
                    "synthesis_timestamp": datetime.now().isoformat()
                }
            }
    
    @traceable(name="handle_error")
    async def handle_workflow_error(self, state: AthenaState) -> Dict[str, Any]:
        """Handle workflow errors gracefully"""
        query = state["query"]
        
        error_response = (
            "I'm having trouble processing your request right now. "
            "This might be because the request is complex or there's a technical issue. "
            "Could you try rephrasing your question or asking for something simpler?"
        )
        
        return {
            "final_response": error_response,
            "metadata": {
                "error_handled": True,
                "error_timestamp": datetime.now().isoformat(),
                "original_query": query
            }
        }
    
    @traceable(name="process_family_query")
    async def process_query(self, query: str, user_id: str = "default_user") -> Dict[str, Any]:
        """Main entry point for processing family queries"""
        
        # Initialize state
        initial_state = AthenaState(
            messages=[HumanMessage(content=query)],
            user_id=user_id,
            query=query,
            intent_classification={},
            memory_context={},
            execution_plan={},
            tool_results=[],
            safety_check={},
            quality_score=0.0,
            final_response="",
            metadata={
                "start_time": datetime.now().isoformat(),
                "version": "professional-v1"
            }
        )
        
        try:
            # Run the workflow
            result = await self.workflow.ainvoke(initial_state)
            
            # Add completion metadata
            result["metadata"]["end_time"] = datetime.now().isoformat()
            result["metadata"]["success"] = True
            
            return result
        
        except Exception as e:
            return {
                "final_response": "I encountered an unexpected error. Please try again.",
                "metadata": {
                    "error": str(e),
                    "success": False,
                    "end_time": datetime.now().isoformat()
                }
            }
    
    async def interactive_mode(self):
        """Interactive mode with professional logging"""
        print("\n🌟 Welcome to Professional Athena (LangGraph-powered)!")
        print("Enhanced with workflow orchestration and observability")
        print("Type 'quit' to exit, 'debug' to see last workflow state")
        
        last_result = None
        
        while True:
            try:
                user_input = input("\n💬 You: ").strip()
                
                if user_input.lower() in ["quit", "exit", "bye"]:
                    print("👋 Goodbye!")
                    break
                
                elif user_input.lower() == "debug" and last_result:
                    print("\n🔍 Last Workflow Debug Info:")
                    debug_info = {
                        "intent": last_result.get("intent_classification", {}),
                        "quality_score": last_result.get("quality_score", 0),
                        "execution_plan": last_result.get("execution_plan", {}),
                        "safety_check": last_result.get("safety_check", {})
                    }
                    print(json.dumps(debug_info, indent=2))
                    continue
                
                # Process query with professional workflow
                print("🤔 Processing with LangGraph workflow...")
                result = await self.process_query(user_input)
                
                # Display response
                response = result.get("final_response", "No response generated")
                print(f"\n🤖 Athena: {response}")
                
                # Show professional metadata if available
                if LANGSMITH_AVAILABLE:
                    quality = result.get("quality_score", 0)
                    print(f"📊 Quality Score: {quality:.2f}")
                
                last_result = result
                
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"\n❌ Unexpected error: {e}")

async def main():
    """Initialize and run Professional Athena"""
    print("🚀 Initializing Professional Athena with LangGraph...")
    
    athena = ProfessionalAthena()
    
    print("\n✅ Professional Athena ready!")
    print("🔧 Features: LangGraph workflows, professional observability, family safety checks")
    
    if LANGSMITH_AVAILABLE:
        print("📊 LangSmith observability: ENABLED")
    else:
        print("📊 LangSmith observability: Not available (install langsmith for full observability)")
    
    await athena.interactive_mode()

if __name__ == "__main__":
    asyncio.run(main())