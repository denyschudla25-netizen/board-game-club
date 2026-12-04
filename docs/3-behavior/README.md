# Lab 3 — Behavior

## Sequence diagram: UC2 Book a Board Game

```mermaid
sequenceDiagram
    actor Customer
    participant Web as Web App
    participant API
    participant DB as Database
    participant Email as E-mail Service

    Customer->>Web: Select a board game
    Web->>API: GET /board-games/{id}
    API->>DB: Read game and available time slots
    DB-->>API: Game details and time slots
    API-->>Web: Game details and time slots
    Web-->>Customer: Show game and available time slots

    Customer->>Web: Submit booking request
    Web->>API: POST /bookings

    alt Invalid time slot
        API-->>Web: 400 Bad Request
        Web-->>Customer: Select a valid time slot
    else Valid time slot
        API->>DB: Begin transaction
        API->>DB: Check overlapping bookings
        DB-->>API: Matching bookings

        alt Board game is unavailable
            API->>DB: Rollback transaction
            API-->>Web: 409 Conflict
            Web-->>Customer: Select another time slot
        else Board game is available
            API->>DB: Insert Booking with Pending status
            API->>DB: Insert Notification
            API->>DB: Commit transaction
            DB-->>API: Booking saved

            API->>Email: Send booking notification

            alt E-mail sent successfully
                Email-->>API: Success
                API->>DB: Update Notification sent_at
            else E-mail Service unavailable
                Email-->>API: Delivery failed
                Note over API,DB: Keep Notification for later delivery
            end

            API-->>Web: 201 Created
            Web-->>Customer: Show Booking and Pending status
        end
    end
```

How it follows the use case:

| Use case | In the diagram |
|---|---|
| Step 1 | Customer selects a board game |
| Step 2 | API reads and returns game details and available time slots |
| Step 3 | Customer submits POST /bookings |
| Step 4 | API validates the time slot and checks overlapping bookings |
| Step 5 | API creates a Booking with Pending status |
| Step 6 | API records and sends a Notification |
| Step 7 | Web App shows the Booking and its status |
| Extension 4a | Invalid time slot branch, 400 Bad Request |
| Extension 4b | Board game unavailable branch, 409 Conflict |
| Extension 6a | E-mail Service unavailable branch |

## State machine: Booking

```mermaid
stateDiagram-v2
    [*] --> Pending: create
    Pending --> Confirmed: confirm (Administrator)
    Pending --> Cancelled: cancel (Owner)
    Confirmed --> Cancelled: cancel (Owner)
    Confirmed --> Active: issue (Administrator)
    Active --> Completed: complete (Administrator)
    Completed --> [*]
    Cancelled --> [*]
```

The states are the values of the BookingStatus enumeration
in the [class diagram](../2-structure/README.md).

The conditions in parentheses are guards that must be
satisfied before a transition is allowed.

### State descriptions

| State | Description |
|---|---|
| Pending | Booking is waiting for administrator confirmation |
| Confirmed | Booking has been approved |
| Active | The board game has been issued to the customer |
| Completed | The board game has been returned and the booking is finished |
| Cancelled | The booking has been cancelled |

## State-event table

| State / Event | confirm | cancel | issue | complete |
|---|---|---|---|---|
| **Pending** | → Confirmed, if Administrator; else reject | → Cancelled, if Owner; else reject | reject | reject |
| **Confirmed** | reject | → Cancelled, if Owner; else reject | → Active, if Administrator; else reject | reject |
| **Active** | reject | reject | reject | → Completed, if Administrator; else reject |
| **Completed** | reject | reject | reject | reject |
| **Cancelled** | reject | reject | reject | reject |

Completed and Cancelled are terminal states.
No further state changes are allowed.

## Findings

| # | Cell | What the table showed | Decision |
|---|---|---|---|
| F1 | Active × cancel | Cancelling an active booking would leave an issued board game without an active booking | Reject cancellation in the Active state |
| F2 | Pending × issue | A board game could be issued without administrator confirmation | Allow issue only from Confirmed |
| F3 | Completed × confirm | A completed booking could be incorrectly reopened | Reject all events in terminal states |

## Tests that follow from the model

| Test | Events | Expected | Covers |
|---|---|---|---|
| TC1 | create, confirm, issue, complete | Completed | Main lifecycle path |
| TC2 | create, issue | Rejected; status remains Pending | Invalid state transition |
| TC3 | create, cancel | Cancelled | Booking cancellation |
| TC4 | create, confirm, issue, cancel | Rejected; status remains Active | Finding F1 |
| TC5 | Create an overlapping booking | 409 Conflict; no new booking | BR-1 |
| TC6 | Create a booking with an invalid time slot | 400 Bad Request | Extension 4a |
| TC7 | Create a booking when E-mail Service is unavailable | Booking remains Pending; Notification is stored | Extension 6a |
| TC8 | Customer attempts to confirm a booking | Rejected; status remains Pending | BR-2 |