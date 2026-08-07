# HBnB Evolution — Technical Documentation

**Part 1: Architecture and Design Blueprint**

Author: Noxus — Holberton School

---

## Table of Contents

1. [Introduction](#1-introduction)
2. [High-Level Architecture](#2-high-level-architecture)
3. [Business Logic Layer](#3-business-logic-layer)
4. [API Interaction Flow](#4-api-interaction-flow)
5. [Conclusion](#5-conclusion)

---

## 1. Introduction

### Purpose of This Document

This document is the design blueprint for HBnB Evolution, a simplified
accommodation-rental application. It records the decisions made before any
code was written: how the system is layered, what the core entities are and
how they relate, and how a request travels through the application from
arrival to response.

It exists to be used, not filed. During implementation it answers questions
that would otherwise be resolved inconsistently — where validation belongs,
what happens when a place is deleted, whether an administrator is a
different kind of user. Every one of those questions has an answer here,
along with the reasoning behind it.

### Scope

The application supports four areas of functionality:

**User management.** Registration, profile updates, and deletion.
Administrators are distinguished from regular users by a boolean flag.

**Place management.** Users list properties with a title, description,
price, and geographic coordinates. Each place belongs to the user who
created it and may offer any number of amenities.

**Review management.** Users leave a rating and comment on places. Reviews
can be created, updated, deleted, and listed by place.

**Amenity management.** Amenities are named features that places can offer.

Every entity carries a UUID4 identifier and creation and update timestamps,
satisfying the auditing requirement across the system.

### How to Read This Document

Three sections follow, each moving one level closer to implementation.

Section 2 gives the architectural view — three layers and the interface
between them. Section 3 zooms into the middle layer and specifies the
entities in detail. Section 4 traces four concrete requests through all
three layers, showing the design in motion.

Read in order, they move from structure to behavior. Read out of order,
each stands on its own.

### A Note on Diagram Notation

All diagrams use UML notation, expressed in Mermaid.js so they live in
version control alongside the code they describe. A diagram that drifts out
of date is worse than no diagram, and keeping them as text means they can
be reviewed and updated in the same pull request as the change that
affected them.

---


## 2. High-Level Architecture

## Diagram

```mermaid
classDiagram
class PresentationLayer {
    <<Interface>>
    +UserAPI
    +PlaceAPI
    +ReviewAPI
    +AmenityAPI
    +UserService
    +PlaceService
    +ReviewService
    +AmenityService
}
class HBnBFacade {
    <<Facade>>
    +register_user()
    +update_user()
    +create_place()
    +list_places()
    +submit_review()
    +manage_amenity()
}
class BusinessLogicLayer {
    +User
    +Place
    +Review
    +Amenity
    +BaseModel
}
class PersistenceLayer {
    +UserRepository
    +PlaceRepository
    +ReviewRepository
    +AmenityRepository
    +DatabaseConnection
}
PresentationLayer --> HBnBFacade : sends requests
HBnBFacade --> BusinessLogicLayer : delegates to models
BusinessLogicLayer --> PersistenceLayer : persists and retrieves
PersistenceLayer --> BusinessLogicLayer : returns entities
```

### Explanatory Notes

### Presentation Layer

The topmost layer is the only part of the system a client ever touches. It
exposes the HTTP API endpoints and the service objects that sit directly
behind them. Its responsibilities are narrow on purpose: parse and validate
incoming requests, translate them into calls on the facade, and serialize
whatever comes back into a response.

This layer holds no business rules. It does not know that a review must
belong to a place, or that latitude must fall within a valid range. Keeping
those decisions out of the API means the same rules apply no matter how a
request arrives.

### Business Logic Layer

This layer contains the core models — `User`, `Place`, `Review`, and
`Amenity` — along with the rules that govern them. Every entity inherits
from a shared `BaseModel` that supplies the unique ID and the creation and
update timestamps required for auditing.

The logic that belongs here is the logic that must always hold: a place
must have an owner, a review must reference both a user and a place, an
email must be unique. These constraints live with the models rather than
with the API or the database, so they hold regardless of who calls them.

### Persistence Layer

The bottom layer handles storage and retrieval. Each entity has a
corresponding repository that knows how to save, fetch, update, and delete
that entity. The repositories are the only components aware of the
underlying database.

Isolating storage here means the database can change without disturbing
anything above it. Part 3 of this project will swap in a real database, and
the layers above should not need to be rewritten when that happens.

### The Facade Pattern

`HBnBFacade` is the single entry point through which the Presentation Layer
reaches the Business Logic Layer. Rather than letting an API endpoint reach
directly into several models, the endpoint makes one call on the facade,
and the facade coordinates whatever internal work is required.

Consider creating a place. That operation needs to confirm the owner
exists, validate the coordinates, attach any listed amenities, and persist
the result. Without a facade, the API endpoint would orchestrate all four
steps and would need to know about three different models to do it. With a
facade, the endpoint calls `create_place()` and the coordination happens
one layer down.

Three benefits follow from this arrangement:

**A smaller surface area.** The Presentation Layer depends on one interface
rather than on every model in the system. Fewer connections mean fewer
things to break when a model changes.

**Freedom to refactor.** Internal changes to the business logic stay
internal as long as the facade's signatures hold. Splitting a model,
renaming a method, or reorganizing validation does not ripple upward.

**A clear place for coordination.** Operations spanning several entities
have an obvious home. The logic does not get duplicated across endpoints or
smeared across models that should not know about each other.

### Flow of Control

A request travels down through the layers and a response travels back up.
The Presentation Layer receives it, the facade routes it, the models apply
the rules, and the repositories touch the database. Nothing skips a layer,
and no layer reaches upward — the Business Logic Layer never calls the API,
and the Persistence Layer never calls a model. That one-directional
dependency is what keeps each layer independently testable and
replaceable.

---

## 3. Business Logic Layer

## Diagram

```mermaid
classDiagram
class BaseModel {
    <<abstract>>
    #UUID4 id
    #datetime created_at
    #datetime updated_at
    +save() void
    +update(data: dict) void
    +delete() void
    +to_dict() dict
}

class User {
    -str first_name
    -str last_name
    -str email
    -str password
    -bool is_admin
    +register() User
    +update_profile(data: dict) User
    +authenticate(password: str) bool
    +list_owned_places() List~Place~
    +list_reviews() List~Review~
}

class Place {
    -str title
    -str description
    -float price
    -float latitude
    -float longitude
    -User owner
    -List~Amenity~ amenities
    +create() Place
    +update_details(data: dict) Place
    +add_amenity(amenity: Amenity) void
    +remove_amenity(amenity: Amenity) void
    +list_reviews() List~Review~
    +average_rating() float
    +validate_coordinates() bool
}

class Review {
    -int rating
    -str comment
    -Place place
    -User author
    +create() Review
    +update_content(data: dict) Review
    +validate_rating() bool
}

class Amenity {
    -str name
    -str description
    +create() Amenity
    +update_details(data: dict) Amenity
    +list_places() List~Place~
}

BaseModel <|-- User : inherits
BaseModel <|-- Place : inherits
BaseModel <|-- Review : inherits
BaseModel <|-- Amenity : inherits

User "1" *-- "0..*" Place : owns
User "1" o-- "0..*" Review : writes
Place "1" *-- "0..*" Review : receives
Place "0..*" -- "0..*" Amenity : offers
```

### Explanatory Notes

### BaseModel

Every entity in the system inherits from `BaseModel`. It supplies the three
attributes the business rules require of all objects: a UUID4 identifier
that uniquely distinguishes each instance, and `created_at` and
`updated_at` timestamps that satisfy the auditing requirement.

Placing these in a parent class rather than repeating them four times is a
direct application of the Single Responsibility Principle. Identity and
audit tracking are one concern, handled in one place. When the audit
requirements change — say a `deleted_at` field is added for soft deletes —
one class changes rather than four.

`save()`, `update()`, and `delete()` are declared here because their
behavior is identical across entities: persist the object and refresh
`updated_at`. Subclasses inherit them without reimplementation.

### User

Represents anyone with an account. Beyond the four required attributes,
`is_admin` distinguishes administrators from regular users through a
boolean rather than a subclass.

That choice deserves explaining. Modelling `Admin` as a subclass of `User`
would violate the Liskov Substitution Principle if administrators could not
be used everywhere a user is expected — and here they can be. An admin
still owns places and writes reviews. The only difference is permission
scope, which is behavior the authorization layer applies, not a difference
in the entity itself. A boolean keeps the model honest.

`authenticate()` handles password verification. The stored `password`
attribute holds a hash, never plaintext.

### Place

A property listing. `title`, `description`, and `price` describe it;
`latitude` and `longitude` locate it. `validate_coordinates()` enforces the
valid ranges — latitude between -90 and 90, longitude between -180 and 180
— before a place can be saved.

`owner` links back to the `User` who created it. `amenities` holds the
features the place offers.

`average_rating()` is a derived value rather than a stored attribute. It is
computed from the associated reviews on request, so it can never fall out
of sync with the reviews it summarizes.

### Review

A rating and comment left by a user about a place. It holds references to
both, since a review is meaningless without knowing who wrote it and what
it describes.

`validate_rating()` enforces the permitted range before saving. Keeping
this in the model rather than the API means the constraint holds no matter
where a review originates.

### Amenity

A feature a place can offer — wifi, parking, a pool. It carries only a name
and description, since an amenity has no independent behavior beyond
existing and being associated with places.

### Relationships

### User owns Place — composition, 1 to 0..*

A place cannot exist without an owner. If a user is deleted, their listings
go with them; an ownerless listing is not a meaningful object in this
system. That existential dependency is what makes this composition (filled
diamond) rather than a plain association.

One user may own any number of places, including none.

### Place receives Review — composition, 1 to 0..*

The same reasoning applies. A review describes a specific place. Delete the
place and its reviews have nothing to describe, so they are deleted with
it.

### User writes Review — aggregation, 1 to 0..*

This one is deliberately weaker. A review is authored by a user, but
whether it should vanish when that user's account is deleted is a policy
decision, not a structural necessity — many systems retain the review and
show it as written by a removed account. Aggregation (hollow diamond)
records that the review references the user without depending on the user
for its existence.

The contrast between this relationship and the two above is the most
consequential modelling decision in the diagram, and it is worth being able
to defend either way.

### Place offers Amenity — many-to-many

A place offers several amenities, and an amenity is offered by many places.
Neither owns the other, and neither depends on the other to exist. Deleting
a place does not delete "wifi" from the system, and deleting the "wifi"
amenity does not delete any place.

This is a plain association in both directions. In the Persistence Layer it
will require a join table, but at the business-logic level the relationship
is symmetric and unowned.

### Design Principles Applied

**Single Responsibility** — Each class models one concept. `User` does not
know how to render itself as JSON for an API response; that belongs to the
Presentation Layer. `Place` does not know how it is stored; that belongs to
the Persistence Layer.

**Open–Closed** — New entity types can inherit from `BaseModel` and gain
identity and audit behavior without any change to existing classes.

**Liskov Substitution** — Every subclass of `BaseModel` can be used
anywhere a `BaseModel` is expected. This is also why administrators are a
flag rather than a subclass.

**Dependency Inversion** — The models depend on abstractions rather than on
concrete storage. No class in this diagram references a database, a table,
or a query. That decoupling is what lets Part 3 introduce a real database
without rewriting the business logic.

---

## 4. API Interaction Flow

Each diagram traces one request from the client down through the three
layers and back. The `HBnBFacade` participant is the single entry point
described in the package diagram — the API never reaches a model directly.

---

### 1. User Registration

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

### 2. Place Creation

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

### 3. Review Submission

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

### 4. Fetching a List of Places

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

### Common Patterns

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

---



---

## 5. Conclusion

### Summary of the Design

HBnB Evolution is organized into three layers with a strictly downward
dependency flow. The Presentation Layer handles requests and responses. The
Business Logic Layer holds the entities and the rules that govern them. The
Persistence Layer handles storage. A facade sits between the first two,
giving the API one stable interface instead of many fragile ones.

Four entities carry the domain: `User`, `Place`, `Review`, and `Amenity`,
all inheriting identity and audit fields from a shared `BaseModel`. Places
belong to users and reviews belong to places, both as compositions. Places
and amenities are related many-to-many without ownership in either
direction.

### Decisions Worth Revisiting

Three choices in this document were close calls, and the implementation
phase may prove them wrong.

**Reviews as aggregation rather than composition.** A review survives its
author in this design. Whether that is correct depends on a policy decision
about deleted accounts that has not yet been made.

**Average rating computed rather than stored.** This guarantees the rating
never falls out of sync with its reviews, at the cost of recomputing it on
every listing request. Section 4 makes that cost visible. If listings grow
large, caching becomes necessary.

**Administrators as a flag rather than a subclass.** This follows the
stated requirements and avoids a Liskov violation. If administrator
behavior diverges substantially from user behavior later, the decision is
worth reopening.

Recording these now means that when one of them causes friction, the
reasoning is available rather than lost.

### What Comes Next

Part 2 implements the Business Logic Layer and the API against this design.
Part 3 introduces a real database behind the Persistence Layer. The layered
structure documented here is what makes that third step possible without
disturbing the first two — no model in Section 3 references a table, a
query, or a connection.
