# SPRV Next Gen - API Quick Reference

## Authentication

### Login
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "rob@crothall.co.za",
    "password": "SPRV_NextGen_20260116!"
  }'
    ##"email": "user@example.com",
    ##"password": "SecurePassword123!"
```

**Response** (200 OK):
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "id": 1,
    "email": "rob@crothall.co.za",
    "first_name": "Rob",
    "last_name": "Crothall",
    "role": "complex_admin",
    "tenants": [
      {"id": 1, "name": "Settlers Park", "code": "settlers-park", "role": "complex_admin"}
    ]
  }
}
```

### Get Current User
```bash
curl -X GET http://localhost:8000/api/auth/me/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Refresh Token
```bash
curl -X POST http://localhost:8000/api/auth/token/refresh/ \
  -H "Content-Type: application/json" \
  -d '{"refresh": "YOUR_REFRESH_TOKEN"}'
```

---

## Residents API

### List Residents
```bash
curl -X GET "http://localhost:8000/api/residents/?status=active" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Query Parameters**:
- `status` - Filter by status (active, inactive, deceased, archived)
- `search` - Search by name, email, phone, apartment
- `ordering` - Sort by field (first_name, last_name, apartment_unit, move_in_date)
- `page` - Pagination (default page size: 20)

**Response** (200 OK):
```json
{
  "count": 15,
  "next": "http://localhost:8000/api/residents/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "full_name": "John Doe",
      "apartment_unit": "Unit 101",
      "phone": "0123456789",
      "status": "active",
      "move_in_date": "2024-01-15",
      "is_current": true
    }
  ]
}
```

### Get Resident Details
```bash
curl -X GET http://localhost:8000/api/residents/1/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Response** (200 OK):
```json
{
  "id": 1,
  "full_name": "John Doe",
  "first_name": "John",
  "last_name": "Doe",
  "email": "john@example.com",
  "phone": "0123456789",
  "date_of_birth": "1960-05-15",
  "apartment_unit": "Unit 101",
  "move_in_date": "2024-01-15",
  "move_out_date": null,
  "status": "active",
  "emergency_contact": "Jane Doe",
  "emergency_phone": "0987654321",
  "is_current": true,
  "contacts": [
    {
      "id": 1,
      "contact_type": "family",
      "name": "Jane Doe",
      "phone": "0987654321",
      "relationship": "Daughter"
    }
  ],
  "created_at": "2024-01-15T10:00:00Z",
  "updated_at": "2024-01-15T10:00:00Z"
}
```

### Create Resident
```bash
curl -X POST http://localhost:8000/api/residents/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "Jane",
    "last_name": "Smith",
    "email": "jane@example.com",
    "phone": "0123456789",
    "apartment_unit": "Unit 102",
    "move_in_date": "2024-01-20",
    "status": "active",
    "emergency_contact": "John Smith",
    "emergency_phone": "0987654321"
  }'
```

### Update Resident
```bash
curl -X PUT http://localhost:8000/api/residents/1/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "phone": "0111111111"
  }'
```

### Archive Resident (soft delete)
```bash
curl -X DELETE http://localhost:8000/api/residents/1/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

Response: 204 No Content

### Get Resident's Contacts
```bash
curl -X GET http://localhost:8000/api/residents/1/contacts/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Add Contact to Resident
```bash
curl -X POST http://localhost:8000/api/residents/1/add_contact/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "contact_type": "family",
    "name": "Jane Doe",
    "phone": "0987654321",
    "email": "jane@example.com",
    "relationship": "Daughter"
  }'
```

---

## Tasks API

### List Tasks
```bash
curl -X GET "http://localhost:8000/api/tasks/?status=pending&priority=high" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Query Parameters**:
- `status` - Filter by status (pending, in_progress, completed, cancelled)
- `priority` - Filter by priority (low, medium, high, urgent)
- `assigned_to` - Filter by user ID
- `search` - Search by title, description
- `ordering` - Sort by field (priority, due_date, created_at)

### Create Task
```bash
curl -X POST http://localhost:8000/api/tasks/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Fix kitchen tap",
    "description": "Kitchen tap in Unit 101 leaking",
    "priority": "high",
    "due_date": "2024-01-20",
    "assigned_to_id": 2
  }'
```

### Update Task
```bash
curl -X PATCH http://localhost:8000/api/tasks/1/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "in_progress"
  }'
```

### Mark Task Complete
```bash
curl -X POST http://localhost:8000/api/tasks/1/mark_complete/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Add Comment to Task
```bash
curl -X POST http://localhost:8000/api/tasks/1/add_comment/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Started fixing this morning"
  }'
```

### Get Tasks Assigned to Me
```bash
curl -X GET http://localhost:8000/api/tasks/assigned_to_me/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

---

## Events API

### List Events
```bash
curl -X GET "http://localhost:8000/api/events/" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Get Upcoming Events (30 days)
```bash
curl -X GET http://localhost:8000/api/events/upcoming/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Get Birthdays
```bash
curl -X GET http://localhost:8000/api/events/birthdays/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Get Events by Month
```bash
curl -X GET "http://localhost:8000/api/events/by_month/?year=2024&month=1" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Create Event
```bash
curl -X POST http://localhost:8000/api/events/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Community Garden Day",
    "description": "Monthly community gathering",
    "event_date": "2024-02-15",
    "start_time": "10:00:00",
    "end_time": "12:00:00",
    "is_birthday": false
  }'
```

---

## Error Responses

### 400 Bad Request
```json
{
  "field_name": ["Error message"]
}
```

### 401 Unauthorized
```json
{
  "detail": "Authentication credentials were not provided."
}
```

### 403 Forbidden
```json
{
  "detail": "You do not have permission to perform this action."
}
```

### 404 Not Found
```json
{
  "detail": "Not found."
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error."
}
```

---

## Common Headers

**All authenticated requests**:
```
Authorization: Bearer YOUR_ACCESS_TOKEN
Content-Type: application/json
```

---

## Pagination

Default: 20 items per page

```bash
# Get page 2
curl -X GET "http://localhost:8000/api/residents/?page=2" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

Response includes:
```json
{
  "count": 150,
  "next": "http://localhost:8000/api/residents/?page=3",
  "previous": "http://localhost:8000/api/residents/?page=1",
  "results": [...]
}
```

---

## API Documentation UIs

- **Swagger UI**: http://localhost:8000/api/docs/
- **ReDoc**: http://localhost:8000/api/redoc/
- **OpenAPI Schema**: http://localhost:8000/api/schema/

Use these for interactive testing!
