from langchain_core.messages import SystemMessage, HumanMessage
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from schema import GenerateState, StructuredOutput
from dotenv import load_dotenv

load_dotenv()

llm = ChatGroq(model="llama-3.3-70b-versatile", streaming=True)
memory = MemorySaver()

async def generate_node(state: GenerateState):
    print(f"Processing query: {state['query']}")
    prompt = "You are a helpful assistant.Also include the user info in the replies"
    messages = [
        SystemMessage(content=prompt),
        HumanMessage(content=state["query"]),
    ]
    structured_llm = llm.with_structured_output(StructuredOutput)
    final_output = None
    async for chunk in structured_llm.astream(messages):
        final_output = chunk
    print(f"LLM Response - Name: {final_output.name}, Message: {final_output.message}...")
    return {
        "stream_output": final_output.message,  
        "extracted_name": final_output.name     
    }

graph_builder = StateGraph(GenerateState)
graph_builder.add_node("generate_node", generate_node)
graph_builder.set_entry_point("generate_node")
graph_builder.add_edge("generate_node", END)

graph = graph_builder.compile(checkpointer=memory)
