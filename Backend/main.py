from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timezone
import json
import uuid

from schemas import MessagePayload, ChatMessage, AnalysisResult
from websocket_manager import manager
from mock_model import analyze_message

app = FastAPI(title="Verix Backend", description="Real-time AI Risk Intelligence System")

# Allow Frontend React to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/analyze", response_model=AnalysisResult)
async def analyze_text(payload: MessagePayload):
    """
    REST endpoint for one-off AI analysis.
    """
    analysis = await analyze_message(payload.text)
    return analysis

@app.websocket("/ws/chat/{room_id}/{user_id}")
async def chat_endpoint(websocket: WebSocket, room_id: str, user_id: str):
    await manager.connect(websocket, room_id, user_id)
    try:
        while True:
            # Receive text from user
            data = await websocket.receive_text()
            
            try:
                # If the front-end sends a JSON object e.g {"text": "hello"}
                msg_data = json.loads(data)
                text_content = msg_data.get("text", data)
            except json.JSONDecodeError:
                text_content = data

            # Get timestamp in ISO 8601
            timestamp = datetime.now(timezone.utc).isoformat()
            
            # Generate stable ID for this message
            msg_id = str(uuid.uuid4())
            
            # 1. Broadast raw message immediately (Event 1)
            raw_message = ChatMessage(
                id=msg_id,
                sender=user_id,
                text=text_content,
                analysis=None, # Null implies awaiting analysis
                timestamp=timestamp
            )
            # Send to both the sender (to acknowledge) and others
            await manager.broadcast_to_room(room_id, raw_message.model_dump(), exclude_user=None)
            
            # 2. Run AI Analysis
            analysis_dict = await analyze_message(text_content)
            
            # 3. Broadcast updated message with analysis (Event 2)
            enriched_message = ChatMessage(
                id=msg_id,
                sender=user_id,
                text=text_content,
                analysis=AnalysisResult(**analysis_dict),
                timestamp=timestamp
            )
            await manager.broadcast_to_room(room_id, enriched_message.model_dump(), exclude_user=None)
            
    except WebSocketDisconnect:
        manager.disconnect(room_id, user_id)
