# Sequence Diagrams for API Calls

Each diagram traces one request from the client down through the three
layers and back. The `HBnBFacade` participant is the single entry point
described in the package diagram — the API never reaches a model directly.

---

## 1. User Registration

A visitor submits their details to create an account.

```mermaid
sequenceDiagram
participant Client
participant UserAPI as API (Presentation)
participant Facade as HBnBFacade
participant User as User (Business Logic)
participant Repo as UserRepository
participant DB as Database

Client->>UserAPI: POST /api/v1/users
UserAPI->>UserAPI: Parse and validate request body
alt Malformed payload
    UserAPI-->>Client: 400 Bad Request
end
UserAPI->>Facade: register_user(data)
Facade->>Repo: find_by_email(email)
Repo->>DB: SELECT * FROM users WHERE email = ?
DB-->>Repo: Result set
Repo-->>Facade: Existing user or None
alt Email already registered
    Facade-->>UserAPI: EmailInUseError
    UserAPI-->>Client: 409 Conflict
end
Facade->>User: new User(data)
User->>User: Validate email format
User->>User: Hash password
User->>User: Generate UUID4, set timestamps
User-->>Facade: User instance
Facade->>Repo: save(user)
Repo->>DB: INSERT INTO users
DB-->>Repo: Confirm write
Repo-->>Facade: Persisted user
Facade-->>UserAPI: User object
UserAPI-->>Client: 201 Created + user representation
```

**Notes.** The uniqueness check happens before the object is constructed,
so no work is wasted on a registration that cannot succeed. Password
hashing lives in the model rather than the API — that way the plaintext
never travels further than the layer that received it, and the rule holds
regardless of which endpoint creates a user.

The response omits the password hash. Serialization is the Presentation
Layer's job, and deciding which fields are safe to expose is part of it.

---

## 2. Place Creation

An authenticated user lists a property they own.

```mermaid
sequenceDiagram
participant Client
participant PlaceAPI as API (Presentation)
participant Facade as HBnBFacade
participant Place as Place (Business Logic)
participant Amenity as Amenity (Business Logic)
participant PlaceRepo as PlaceRepository
participant AmenityRepo as AmenityRepository
participant DB as Database

Client->>PlaceAPI: POST /api/v1/places (with auth token)
PlaceAPI->>PlaceAPI: Authenticate token, resolve current user
alt Invalid or missing token
    PlaceAPI-->>Client: 401 Unauthorized
end
PlaceAPI->>Facade: create_place(data, owner_id)
Facade->>AmenityRepo: find_by_ids(amenity_ids)
AmenityRepo->>DB: SELECT * FROM amenities WHERE id IN (...)
DB-->>AmenityRepo: Result set
AmenityRepo-->>Facade: Amenity instances
alt An amenity id does not exist
    Facade-->>PlaceAPI: AmenityNotFoundError
    PlaceAPI-->>Client: 404 Not Found
end
Facade->>Place: new Place(data, owner)
Place->>Place: validate_coordinates()
alt Coordinates out of range
    Place-->>Facade: ValidationError
    Facade-->>PlaceAPI: ValidationError
    PlaceAPI-->>Client: 422 Unprocessable Entity
end
Place->>Place: Validate price is positive
Place->>Amenity: add_amenity(each)
Place->>Place: Generate UUID4, set timestamps
Place-->>Facade: Place instance
Facade->>PlaceRepo: save(place)
PlaceRepo->>DB: INSERT INTO places
PlaceRepo->>DB: INSERT INTO place_amenity (join rows)
DB-->>PlaceRepo: Confirm write
PlaceRepo-->>Facade: Persisted place
Facade-->>PlaceAPI: Place object
PlaceAPI-->>Client: 201 Created + place representation
```

**Notes.** This is the clearest illustration of why the facade earns its
place. The operation touches two repositories and two models, and the
endpoint coordinates none of it — it makes one call and receives one
result.

Note the two INSERT statements at the end. The many-to-many relationship
between places and amenities requires a join table, which is a persistence
concern that never surfaces in the business logic.

The owner is taken from the authenticated token, not from the request body.
Trusting a client-supplied owner id would let anyone create listings under
someone else's account.

---

## 3. Review Submission

A user leaves a rating and comment on a place.

```mermaid
sequenceDiagram
participant Client
participant ReviewAPI as API (Presentation)
participant Facade as HBnBFacade
participant Review as Review (Business Logic)
participant PlaceRepo as PlaceRepository
participant ReviewRepo as ReviewRepository
participant DB as Database

Client->>ReviewAPI: POST /api/v1/places/{id}/reviews
ReviewAPI->>ReviewAPI: Authenticate token, resolve current user
alt Invalid or missing token
    ReviewAPI-->>Client: 401 Unauthorized
end
ReviewAPI->>Facade: submit_review(place_id, user_id, data)
Facade->>PlaceRepo: find_by_id(place_id)
PlaceRepo->>DB: SELECT * FROM places WHERE id = ?
DB-->>PlaceRepo: Result set
PlaceRepo-->>Facade: Place or None
alt Place does not exist
    Facade-->>ReviewAPI: PlaceNotFoundError
    ReviewAPI-->>Client: 404 Not Found
end
alt Reviewer owns the place
    Facade-->>ReviewAPI: SelfReviewError
    ReviewAPI-->>Client: 403 Forbidden
end
Facade->>ReviewRepo: find_by_user_and_place(user_id, place_id)
ReviewRepo->>DB: SELECT * FROM reviews WHERE ...
DB-->>ReviewRepo: Result set
ReviewRepo-->>Facade: Existing review or None
alt User already reviewed this place
    Facade-->>ReviewAPI: DuplicateReviewError
    ReviewAPI-->>Client: 409 Conflict
end
Facade->>Review: new Review(data, place, author)
Review->>Review: validate_rating()
alt Rating outside permitted range
    Review-->>Facade: ValidationError
    Facade-->>ReviewAPI: ValidationError
    ReviewAPI-->>Client: 422 Unprocessable Entity
end
Review->>Review: Generate UUID4, set timestamps
Review-->>Facade: Review instance
Facade->>ReviewRepo: save(review)
ReviewRepo->>DB: INSERT INTO reviews
DB-->>ReviewRepo: Confirm write
ReviewRepo-->>Facade: Persisted review
Facade-->>ReviewAPI: Review object
ReviewAPI-->>Client: 201 Created + review representation
```

**Notes.** Three guards run before anything is constructed: the place must
exist, the reviewer must not be its owner, and the user must not have
reviewed it already. These are business rules, so they live at the facade
and model level rather than in the endpoint.

The self-review and duplicate-review checks go beyond the stated
requirements. They are included because a review system without them is
trivially gameable, and it is worth deciding such rules during design
rather than discovering them in production.

---

## 4. Fetching a List of Places

A visitor browses listings, optionally filtered.

```mermaid
sequenceDiagram
participant Client
participant PlaceAPI as API (Presentation)
participant Facade as HBnBFacade
participant Place as Place (Business Logic)
participant PlaceRepo as PlaceRepository
participant DB as Database

Client->>PlaceAPI: GET /api/v1/places?max_price=100&amenity=wifi
PlaceAPI->>PlaceAPI: Parse and validate query parameters
alt Invalid filter values
    PlaceAPI-->>Client: 400 Bad Request
end
PlaceAPI->>Facade: list_places(filters, pagination)
Facade->>PlaceRepo: find_all(criteria)
PlaceRepo->>DB: SELECT with WHERE, JOIN, LIMIT, OFFSET
DB-->>PlaceRepo: Result set
PlaceRepo-->>Facade: List of Place instances
loop For each place
    Facade->>Place: average_rating()
    Place-->>Facade: Computed rating
end
Facade-->>PlaceAPI: List of places with ratings
PlaceAPI->>PlaceAPI: Serialize collection, attach pagination metadata
PlaceAPI-->>Client: 200 OK + list of places
```

**Notes.** No authentication step here — browsing listings is public, and
this diagram is the contrast that makes the auth steps in the other three
meaningful rather than decorative.

Filtering happens in the database rather than in Python. Fetching every
place and discarding most of them would work at ten listings and fall over
at ten thousand.

`average_rating()` is computed per place rather than stored, which is the
design decision recorded in the class diagram. The loop makes the cost of
that choice visible — in a production system it would be worth batching
these into a single aggregate query or caching the result, and the diagram
is where that tradeoff becomes apparent.

---

## Common Patterns

Four things hold across all four diagrams and are worth stating explicitly.

**No layer is skipped.** Every request travels Presentation → Facade →
Business Logic → Persistence and back. The API never issues a query and the
models never touch the database directly.

**Validation is layered by kind.** The Presentation Layer checks that a
request is well-formed — required fields present, types correct. The
Business Logic Layer checks that it is *valid* — coordinates in range,
rating within bounds, email unique. Confusing the two is how business rules
end up duplicated across endpoints.

**Failure paths are explicit.** Each `alt` block shows a request ending
early with a specific status code. A diagram that only shows the happy path
hides most of the work a real endpoint does.

**Dependencies point downward only.** No arrow originates in a lower layer.
The Persistence Layer returns data to the Business Logic Layer but never
calls into it, and the Business Logic Layer never calls the API. That
one-directional flow is what makes each layer independently testable.
