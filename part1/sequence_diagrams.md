# HBnB Evolution - Sequence Diagrams

## 1. User Registration
```mermaid
sequenceDiagram
    participant C as Client
    participant A as API
    participant U as UserService
    participant D as Database

    C->>A: POST /api/v1/users
    A->>U: validate_input(data)
    U->>D: find_by_email(email)
    D-->>U: None
    U->>U: hash_password()
    U->>D: save(user)
    D-->>U: user.id
    U-->>A: user_dto
    A-->>C: 201 Created
```

## 2. Place Creation
```mermaid
sequenceDiagram
    participant C as Client
    participant A as API
    participant P as PlaceService
    participant D as Database

    C->>A: POST /api/v1/places [JWT]
    A->>A: verify_token()
    A->>P: create_place(data, user_id)
    P->>P: validate_coordinates()
    P->>D: get_user(user_id)
    D-->>P: user_obj
    P->>D: save(place)
    D-->>P: place.id
    P-->>A: place_dto
    A-->>C: 201 Created
```

## 3. Review Submission
```mermaid
sequenceDiagram
    participant C as Client
    participant A as API
    participant R as ReviewService
    participant D as Database

    C->>A: POST /places/{id}/reviews [JWT]
    A->>A: verify_token()
    A->>R: submit_review(data)
    R->>D: get_place(place_id)
    D-->>R: place_obj
    R->>R: check_not_owner()
    R->>D: find_review(user+place)
    D-->>R: None
    R->>R: validate_rating(1-5)
    R->>D: save(review)
    D-->>R: review.id
    R-->>A: review_dto
    A-->>C: 201 Created
```

## 4. Fetch List of Places
```mermaid
sequenceDiagram
    participant C as Client
    participant A as API
    participant P as PlaceService
    participant D as Database

    C->>A: GET /api/v1/places?filters
    A->>A: parse_params()
    A->>P: get_places(filters, page)
    P->>P: build_query()
    P->>D: query(filters)
    D-->>P: rows[]
    P->>D: get_amenities(place_ids)
    D-->>P: amenities[]
    P->>P: serialize()
    P-->>A: places_list_dto
    A-->>C: 200 OK
```