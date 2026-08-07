# HBnB Entity-Relationship Diagram

```mermaid
erDiagram
    USER ||--o{ PLACE : owns
    USER ||--o{ REVIEW : writes
    PLACE ||--o{ REVIEW : receives
    PLACE ||--o{ PLACE_AMENITY : has
    AMENITY ||--o{ PLACE_AMENITY : belongs_to

    USER {
        CHAR_36 id PK
        VARCHAR_50 first_name
        VARCHAR_50 last_name
        VARCHAR_120 email UK
        VARCHAR_128 password
        BOOLEAN is_admin
        DATETIME created_at
        DATETIME updated_at
    }

    PLACE {
        CHAR_36 id PK
        VARCHAR_100 title
        TEXT description
        DECIMAL price
        DECIMAL latitude
        DECIMAL longitude
        CHAR_36 owner_id FK
        DATETIME created_at
        DATETIME updated_at
    }

    REVIEW {
        CHAR_36 id PK
        TEXT text
        INTEGER rating
        CHAR_36 user_id FK
        CHAR_36 place_id FK
        DATETIME created_at
        DATETIME updated_at
    }

    AMENITY {
        CHAR_36 id PK
        VARCHAR_50 name UK
        DATETIME created_at
        DATETIME updated_at
    }

    PLACE_AMENITY {
        CHAR_36 place_id PK,FK
        CHAR_36 amenity_id PK,FK
    }
```
