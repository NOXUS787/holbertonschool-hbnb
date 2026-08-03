# High-Level Package Diagram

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

## Explanatory Notes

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
