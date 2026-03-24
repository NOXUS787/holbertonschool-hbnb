# HBnB Evolution - Detailed Class Diagram

## Diagram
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

## Class Descriptions

### BaseModel
Parent class for all entities. Provides id, created_at, updated_at.

### User
Represents application users. Can be admin or regular user.

### Place
Represents a property listing owned by a User.

### Review
Represents a review left by a User for a Place.

### Amenity
Represents a feature that can be associated with a Place.