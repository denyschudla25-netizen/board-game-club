# Lab 2 — Structure and data

## Class diagram (domain model)

```mermaid
classDiagram
    direction LR

    class User {
        name
        email
        role
    }

    class Category {
        name
    }

    class BoardGame {
        title
        description
    }

    class Booking {
        startTime
        endTime
        status : BookingStatus
    }

    class Notification {
        message
        sentAt
    }

    class BookingStatus {
        <<enumeration>>
        Pending
        Confirmed
        Active
        Completed
        Cancelled
    }

    User "1" -- "0..*" Booking : creates
    Category "1" -- "0..*" BoardGame : contains
    BoardGame "1" -- "0..*" Booking : has
    Booking "1" -- "0..*" Notification : generates
    Booking ..> BookingStatus
```

How to read it:

- A User can create any number of Bookings;
  each Booking belongs to exactly one User.

- A Category can contain any number of BoardGames;
  each BoardGame belongs to exactly one Category.

- A BoardGame can have any number of Bookings;
  each Booking refers to exactly one BoardGame.

- A Booking can generate any number of Notifications;
  each Notification belongs to exactly one Booking.

- Each Booking has a status defined by BookingStatus.

A rule that the diagram cannot show:

A BoardGame cannot have overlapping bookings with
Pending, Confirmed or Active status.

## ERD

```mermaid
erDiagram
    users ||--o{ bookings : creates
    categories ||--o{ board_games : contains
    board_games ||--o{ bookings : has
    bookings ||--o{ notifications : generates

    users {
        integer id PK
        text name
        text email UK
        text role
    }

    categories {
        integer id PK
        text name
    }

    board_games {
        integer id PK
        integer category_id FK
        text title
        text description
    }

    bookings {
        integer id PK
        integer user_id FK
        integer board_game_id FK
        datetime start_time
        datetime end_time
        text status
    }

    notifications {
        integer id PK
        integer booking_id FK
        text message
        datetime sent_at
    }
```

## From the class diagram to the ERD

| In the class diagram | In the ERD | Rule used |
|---|---|---|
| Class `User` | Table `users` | A class becomes a table |
| Class `Category` | Table `categories` | A class becomes a table |
| Class `BoardGame` | Table `board_games` | Class names become plural snake_case table names |
| Class `Booking` | Table `bookings` | A class becomes a table |
| Class `Notification` | Table `notifications` | A class becomes a table |
| `User "1" -- "0..*" Booking` | `bookings.user_id` FK | Foreign key is placed on the many side |
| `Category "1" -- "0..*" BoardGame` | `board_games.category_id` FK | Foreign key is placed on the many side |
| `BoardGame "1" -- "0..*" Booking` | `bookings.board_game_id` FK | Foreign key is placed on the many side |
| `Booking "1" -- "0..*" Notification` | `notifications.booking_id` FK | Foreign key is placed on the many side |
| `BookingStatus` enumeration | `bookings.status` | Enumeration becomes a column with a CHECK constraint |
| `Booking.startTime` | `bookings.start_time` | An attribute becomes a snake_case column |
| `Booking.endTime` | `bookings.end_time` | An attribute becomes a snake_case column |

## Database constraints

- All primary keys are unique and non-null.
- All foreign keys are non-null.
- The users.email column is unique.
- Booking status must be Pending, Confirmed, Active,
  Completed or Cancelled.
- Booking end_time must be later than start_time.
- Notification sent_at is nullable until delivery.
- User role must be Customer or Administrator.

**A rule the ERD cannot express — and where it will be enforced:**

BR-1: A BoardGame cannot have overlapping bookings
with Pending, Confirmed or Active status.

Primary and foreign keys cannot prevent overlapping
time intervals.

This rule will be enforced in the application service
when creating a Booking. The overlap check and insertion
will be performed within a single database transaction.

If an overlapping booking exists, the system rejects
the request without creating a new Booking.