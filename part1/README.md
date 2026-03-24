# HBnB Evolution - Technical Documentation

## Introduction

HBnB Evolution is a simplified AirBnB-like application that allows users to
manage properties, reviews, and amenities. This document serves as the
technical blueprint for the implementation of the application, covering
the architecture, business logic, and API interactions.

---

## 1. High-Level Architecture

### Package Diagram
```mermaid
classDiagram
  class PresentationLayer {
    <<Interface>>
    +UserAPI
    +PlaceAPI
    +ReviewAPI
    +AmenityAPI
  }
  class BusinessLogicLayer {
    +User
    +Place
    +Review
    +Amenity
  }
  class PersistenceLayer {
    +UserRepository
    +PlaceRepository
    +ReviewRepository
    +AmenityRepository
  }
  PresentationLayer --> BusinessLogicLayer : Facade Pattern
  BusinessLogicLayer --> PersistenceLayer : Database Operations
```

### Explanation

- **Presentation Layer**: Handles all user-facing API endpoints. Never
  communicates directly with the database.
- **Business Logic Layer**: Contains core models and domain rules. Acts
  as the Facade between Presentation and Persistence.
- **Persistence Layer**: Manages all data storage and retrieval. Only
  accessed through the Business Logic Layer.
- **Facade Pattern**: Ensures each layer is independent and loosely
  coupled. The Presentation Layer calls Business Logic methods, which
  then handle all database operations.

---

## 2. Business Logic Layer

### Class Diagram
```mermaid
classDiagram
  class BaseModel {
    +UUID id
    +datetime created_at
    +datetime updated_at
    +save()
    +to_dict()
  }

  class User {
    +String first_name
    +String last_name
    +String email
    +String password
    +Boolean is_admin
    +register()
    +update_profile()
    +delete()
  }

  class Place {
    +String title
    +String description
    +Float price
    +Float latitude
    +Float longitude
    +UUID owner_id
    +create()
    +update()
    +delete()
    +list()
  }

  class Review {
    +UUID place_id
    +UUID user_id
    +Integer rating
    +String comment
    +create()
    +update()
    +delete()
    +list_by_place()
  }

  class Amenity {
    +String name
    +String description
    +create()
    +update()
    +delete()
    +list()
  }

  BaseModel <|-- User
  BaseModel <|-- Place
  BaseModel <|-- Review
  BaseModel <|-- Amenity
  User "1" --> "0..*" Place : owns
  User "1" --> "0..*" Review : writes
  Place "1" --> "0..*" Review : has
  Place "0..*" --> "0..*" Amenity : contains
```

### Explanation

- **BaseModel**: Parent class for all entities. Provides id,
  created_at, updated_at.
- **User**: Represents application users. Can be admin or regular user.
- **Place**: Represents a property listing owned by a User.
- **Review**: Represents a review left by a User for a Place.
- **Amenity**: Represents a feature that can be associated with a Place.

---

## 3. API Interaction Flow

### 3.1 User Registration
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

**Description**: A new user submits registration details. The API
validates the input, checks email uniqueness, hashes the password,
and saves the user to the database.

### 3.2 Place Creation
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

**Description**: An authenticated user creates a new place listing.
The API verifies the JWT token, validates coordinates, and saves
the place linked to the owner.

### 3.3 Review Submission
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

**Description**: An authenticated user submits a review for a place.
The service checks the user is not the owner, no duplicate review
exists, and the rating is valid before saving.

### 3.4 Fetch List of Places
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

**Description**: A user requests a list of places with optional filters.
The service builds a query, fetches matching places and their amenities,
then returns a serialized list.

---

## Conclusion

This document provides a complete technical blueprint for the HBnB
Evolution application. The three-layer architecture ensures separation
of concerns, the Facade pattern keeps layers loosely coupled, and the
class and sequence diagrams provide clear guidance for implementation.