# HBnB Evolution - High-Level Package Diagram

## Diagram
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

## Layer Descriptions

### Presentation Layer
Handles all user-facing services and API endpoints.
Exposes the application functionality to users.
Never communicates directly with the database.

### Business Logic Layer
Contains the core models: User, Place, Review, Amenity.
Enforces all business rules and domain logic.
Acts as the Facade between Presentation and Persistence.

### Persistence Layer
Responsible for all data storage and retrieval.
Contains repository objects that interact with the database.
Only accessed through the Business Logic Layer.

## Facade Pattern Explanation
The Facade Pattern is used as the communication interface between layers.
The Presentation Layer calls the Business Logic Layer facade methods.
The Business Logic Layer then handles all database operations through the Persistence Layer.
This ensures each layer is independent and loosely coupled.
