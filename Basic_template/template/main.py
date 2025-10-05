from fastapi import FastAPI
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from schema import ChatRequest
from graph import graph
from dotenv import load_dotenv
from database import save_name_to_db
import uuid
import json

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Type"],
)

@app.get("/")
async def root():
    return FileResponse("chatbot.html")

@app.post("/chat_stream")
async def chat_stream(request: ChatRequest):
    user_id = "default-user"
    thread_id = str(uuid.uuid4())
    async def generate_stream():      
        initial_state = {"user_id": user_id,"query": request.query,"stream_output": ""}
        config = {"configurable": {"thread_id": thread_id}}
        async for event in graph.astream_events(initial_state, config=config):
            kind = event["event"]
            if kind == "on_parser_stream":
                partial = event["data"]["chunk"]
                if partial:
                   structured_data = {
                        "type": "structured_partial",
                        "name": getattr(partial, 'name', ''),
                        "message": getattr(partial, 'message', '')
                    }
                yield f"data: {json.dumps(structured_data)}\n\n"
            if kind == "on_chain_end" and event.get("name") == "generate_node":
                output = event["data"].get("output", {})
                if output and "stream_output" in output:
                    if "extracted_name" in output:
                        extracted_name = output["extracted_name"]
                        save_name_to_db(user_id, thread_id, extracted_name, request.query)
                    final_data = {"type": "final","content": output["stream_output"],"thread_id": thread_id,"name":output.get("extracted_name","")}
                    yield f"data: {json.dumps(final_data)}\n\n"
        yield f"data: {json.dumps({'type': 'end', 'thread_id': thread_id})}\n\n"
    return StreamingResponse(generate_stream(),media_type="text/event-stream")