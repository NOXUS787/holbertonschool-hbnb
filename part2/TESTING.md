# HBnB Evolution - Testing Report

## 1. User Endpoints

### POST /api/v1/users/ - Create User
```
curl -X POST http://127.0.0.1:5000/api/v1/users/ \
  -H "Content-Type: application/json" \
  -d '{"first_name": "John", "last_name": "Doe", "email": "john@example.com", "password": "1234"}'
```
**Result:** 201 Created
```json
{
    "id": "a8d7be15-b7e7-480f-ba32-21e2d2537c37",
    "first_name": "John",
    "last_name": "Doe",
    "email": "john@example.com",
    "is_admin": false
}
```

### GET /api/v1/users/ - Get All Users
```
curl http://127.0.0.1:5000/api/v1/users/
```
**Result:** 200 OK - Returns list of users without passwords

---

## 2. Amenity Endpoints

### POST /api/v1/amenities/ - Create Amenity
```
curl -X POST http://127.0.0.1:5000/api/v1/amenities/ \
  -H "Content-Type: application/json" \
  -d '{"name": "WiFi", "description": "Wireless internet"}'
```
**Result:** 201 Created
```json
{
    "id": "7064058a-f523-4443-872a-139e35fd92b6",
    "name": "WiFi",
    "description": "Wireless internet"
}
```

### GET /api/v1/amenities/ - Get All Amenities
```
curl http://127.0.0.1:5000/api/v1/amenities/
```
**Result:** 200 OK - Returns list of amenities

---

## 3. Place Endpoints

### POST /api/v1/places/ - Create Place
```
curl -X POST http://127.0.0.1:5000/api/v1/places/ \
  -H "Content-Type: application/json" \
  -d '{"title": "Nice House", "description": "A nice place", "price": 100.0, "latitude": 40.7128, "longitude": -74.0060, "owner_id": "a8d7be15-b7e7-480f-ba32-21e2d2537c37"}'
```
**Result:** 201 Created
```json
{
    "id": "9e139aee-52e5-4f87-b29f-1a2505ae7d57",
    "title": "Nice House",
    "price": 100.0,
    "latitude": 40.7128,
    "longitude": -74.006,
    "owner_id": "a8d7be15-b7e7-480f-ba32-21e2d2537c37",
    "amenities": []
}
```

---

## 4. Review Endpoints

### POST /api/v1/reviews/ - Create Review
```
curl -X POST http://127.0.0.1:5000/api/v1/reviews/ \
  -H "Content-Type: application/json" \
  -d '{"place_id": "9e139aee-52e5-4f87-b29f-1a2505ae7d57", "user_id": "a8d7be15-b7e7-480f-ba32-21e2d2537c37", "rating": 5, "comment": "Great place!"}'
```
**Result:** 201 Created
```json
{
    "id": "716cf7f2-3420-452b-8981-644833e4446e",
    "place_id": "9e139aee-52e5-4f87-b29f-1a2505ae7d57",
    "user_id": "a8d7be15-b7e7-480f-ba32-21e2d2537c37",
    "rating": 5,
    "comment": "Great place!"
}
```

---

## 5. Validation Tests

### Duplicate Email - 409 Conflict
**Result:** 409 - Email already exists

### Invalid Owner - 404 Not Found
**Result:** 404 - Owner not found

---

## Summary
- All endpoints return correct status codes
- Password never returned in user responses
- Validation works for duplicate emails and invalid references
- All CRUD operations working correctly