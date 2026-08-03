# HBnB Evolution - Part 1: Technical Documentation

Technical documentation for a simplified AirBnB-like application, covering
the architecture, business logic design, and API interaction flows.

## Contents

- `0-package-diagram.md` — High-level package diagram showing the
  three-layer architecture and the facade pattern.
- `1-class-diagram.md` — Detailed class diagram of the Business Logic
  layer, covering entities, attributes, methods, and relationships.
- `2-sequence-diagrams.md` — Sequence diagrams for user registration,
  place creation, review submission, and fetching a list of places.

## Architecture

The application follows a layered architecture:

- **Presentation Layer** — API endpoints and services
- **Business Logic Layer** — Core models and business rules
- **Persistence Layer** — Repositories and database access

Communication between the Presentation and Business Logic layers passes
through a facade, giving the API a single, stable interface.

## Entities

| Entity  | Key attributes |
|---------|----------------|
| User    | first name, last name, email, password, is_admin |
| Place   | title, description, price, latitude, longitude, owner, amenities |
| Review  | rating, comment, place, user |
| Amenity | name, description |

Every entity carries a unique ID plus creation and update timestamps for
auditing.

## Author

Noxus - Holberton School
