from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()

rooms = [
    {"id": 1, "code": "R101", "name": "Room 101", "capacity": 30, "status": "AVAILABLE"},
    {"id": 2, "code": "R102", "name": "Room 102", "capacity": 20, "status": "AVAILABLE"},
    {"id": 3, "code": "R103", "name": "Room 103", "capacity": 40, "status": "MAINTENANCE"}
]

room_bookings = [
    {
        "id": 1,
        "room_id": 1,
        "class_name": "Python Basic",
        "student_count": 25,
        "date": "2026-07-01",
        "slot": "MORNING"
    }
]

class CreateRoom(BaseModel):
    code: str
    name: str
    capacity: int = Field(gt=0)
    status: str

class CreateBooking(BaseModel):
    room_id: int
    class_name: str
    student_count: int = Field(gt=0)
    date: str
    slot: str


@app.post('/rooms')
def create_room(new_room: CreateRoom):
    rooms.append({'id': max([r.get('id') for r in rooms], default=0) + 1, **new_room.dict()})
    raise HTTPException(
        status_code=201,
        detail='Thêm phòng học thành công'
    )

@app.get('/rooms/{room_id}')
def find_room_by_id(room_id: int):
    return next((r for r in rooms if r.get('id') == room_id), None)

@app.put('/rooms/{room_id}')
def update_room(room_id: int, update_room: CreateRoom):
    for room in rooms:
        if room.get('id') == room_id:
            room.update(update_room.dict())
            return {
                'message': 'Cập nhật thành công'
            }
    return {
        'message': 'Không tìm thấy phòng học'
    }

@app.delete('/rooms/{room_id}')
def delete_room(room_id: int):
    for room in rooms:
        if room.get('id') == room_id:
            rooms.remove(room)
            return {
                'message': 'Xóa thành công'
            }
    return {
        'message': 'Không tìm thấy phòng học'
    }

@app.get("/rooms")
def get_rooms(
    keyword: Optional[str] = None,
    status: Optional[str] = None,
    min_capacity: Optional[int] = None
):
    filtered_rooms = rooms

    if keyword:
        keyword_lower = keyword.lower()
        filtered_rooms = [
            room for room in filtered_rooms 
            if keyword_lower in room["name"].lower() or keyword_lower in room["code"].lower()
        ]

    if status:
        filtered_rooms = [room for room in filtered_rooms if room["status"].lower() == status.lower()]

    if min_capacity:
        filtered_rooms = [room for room in filtered_rooms if room["capacity"] >= min_capacity]

    return filtered_rooms


@app.post('/room-bookings')
def create_booking(new_booking: CreateBooking):
    room = next((r for r in rooms if r.get('id') == new_booking.room_id), None)
    
    if not room:
        raise HTTPException(status_code=400, detail='Không tìm thấy phòng học này')
        
    if room["status"] != "AVAILABLE":
        raise HTTPException(status_code=400, detail='Phòng đang bảo trì, không thể đặt lịch')
        
    if new_booking.student_count > room["capacity"]:
        raise HTTPException(status_code=400, detail='Số lượng học viên vượt quá sức chứa của phòng')
        
    for booking in room_bookings:
        if (booking["room_id"] == new_booking.room_id and 
            booking["date"] == new_booking.date and 
            booking["slot"].upper() == new_booking.slot.upper()):
            raise HTTPException(status_code=400, detail='Phòng học đã bị trùng lịch vào ngày và ca học này')

    room_bookings.append({'id': max([b.get('id') for b in room_bookings], default=0) + 1, **new_booking.dict()})
    raise HTTPException(
        status_code=201,
        detail='Đặt lịch sử dụng phòng thành công'
    )

@app.get('/room-bookings')
def get_room_bookings():
    return room_bookings