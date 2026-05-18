from fastapi import FastAPI, WebSocket, WebSocketDisconnect

app = FastAPI()


class RoomManager:
    def __init__(self):
        # {
        #   "python": [
        #       {
        #           "username": "alice",
        #           "websocket": websocket
        #       }
        #   ]
        # }
        self.rooms = {}

    async def connect(self, room_id, username, websocket):
        await websocket.accept()

        if room_id not in self.rooms:
            self.rooms[room_id] = []

        self.rooms[room_id].append({
            "username": username,
            "websocket": websocket
        })

    async def disconnect(self, room_id, username, websocket):
        if room_id not in self.rooms:
            return

        self.rooms[room_id] = [
            client
            for client in self.rooms[room_id]
            if client["websocket"] != websocket
        ]

        if not self.rooms[room_id]:
            del self.rooms[room_id]

    async def broadcast(self, room_id, payload):
        if room_id not in self.rooms:
            return

        for client in self.rooms[room_id]:
            await client["websocket"].send_json(payload)

    def get_users(self, room_id):
        if room_id not in self.rooms:
            return []

        return [
            client["username"]
            for client in self.rooms[room_id]
        ]


room_manager = RoomManager()


@app.websocket("/ws/rooms/{room_id}")
async def websocket_chat(websocket: WebSocket, room_id: str):
    username = websocket.query_params.get("username")

    if username is None or not username.strip():
        await websocket.close(code=1008)
        return

    await room_manager.connect(room_id, username, websocket)

    await room_manager.broadcast(
        room_id,
        {
            "type": "join",
            "room_id": room_id,
            "username": username
        }
    )

    try:
        while True:
            data = await websocket.receive_json()

            if data["type"] == "message":
                text = data["text"]

                if len(text) > 300:
                    await websocket.send_json({
                        "type": "error",
                        "detail": "Message is too long"
                    })

                    continue

                await room_manager.broadcast(
                    room_id,
                    {
                        "type": "message",
                        "room_id": room_id,
                        "username": username,
                        "text": text
                    }
                )

    except WebSocketDisconnect:
        await room_manager.disconnect(
            room_id,
            username,
            websocket
        )


@app.get("/rooms/{room_id}/users")
def get_room_users(room_id: str):
    return {
        "room_id": room_id,
        "users": room_manager.get_users(room_id)
    }