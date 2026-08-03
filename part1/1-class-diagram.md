# Detailed Class Diagram — Business Logic Layer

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

## Explanatory Notes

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

## Relationships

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

## Design Principles Applied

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
