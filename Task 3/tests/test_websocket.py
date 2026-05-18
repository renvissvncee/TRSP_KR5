from fastapi.testclient import TestClient

from app.main import app, room_manager

client = TestClient(app)


def clear_rooms():
    room_manager.rooms.clear()


def test_connect_to_room():
    clear_rooms()

    with client.websocket_connect(
        "/ws/rooms/python?username=alice"
    ) as websocket:

        data = websocket.receive_json()

        assert data["type"] == "join"
        assert data["username"] == "alice"


def test_send_message():
    clear_rooms()

    with client.websocket_connect(
        "/ws/rooms/python?username=alice"
    ) as websocket:

        websocket.receive_json()

        websocket.send_json({
            "type": "message",
            "text": "hello"
        })

        data = websocket.receive_json()

        assert data["type"] == "message"
        assert data["text"] == "hello"
        assert data["username"] == "alice"


def test_two_clients_receive_same_message():
    clear_rooms()

    with client.websocket_connect(
        "/ws/rooms/python?username=alice"
    ) as ws1:

        ws1.receive_json()

        with client.websocket_connect(
            "/ws/rooms/python?username=bob"
        ) as ws2:

            ws1.receive_json()
            ws2.receive_json()

            ws1.send_json({
                "type": "message",
                "text": "hello room"
            })

            data1 = ws1.receive_json()
            data2 = ws2.receive_json()

            assert data1["text"] == "hello room"
            assert data2["text"] == "hello room"


def test_different_rooms_do_not_receive_messages():
    clear_rooms()

    with client.websocket_connect(
        "/ws/rooms/python?username=alice"
    ) as ws1:

        ws1.receive_json()

        with client.websocket_connect(
            "/ws/rooms/java?username=bob"
        ) as ws2:

            ws2.receive_json()

            ws1.send_json({
                "type": "message",
                "text": "python only"
            })

            data = ws1.receive_json()

            assert data["text"] == "python only"


def test_message_too_long():
    clear_rooms()

    with client.websocket_connect(
        "/ws/rooms/python?username=alice"
    ) as websocket:

        websocket.receive_json()

        websocket.send_json({
            "type": "message",
            "text": "a" * 301
        })

        data = websocket.receive_json()

        assert data["type"] == "error"
        assert data["detail"] == "Message is too long"


def test_user_removed_after_disconnect():
    clear_rooms()

    with client.websocket_connect(
        "/ws/rooms/python?username=alice"
    ) as websocket:

        websocket.receive_json()

        response = client.get("/rooms/python/users")

        assert response.json()["users"] == ["alice"]

    response = client.get("/rooms/python/users")

    assert response.json()["users"] == []