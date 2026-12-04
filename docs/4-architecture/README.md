# Lab 4 — Architecture

The model is one text file: [workspace.dsl](workspace.dsl)
(Structurizr DSL). Both pictures below are views of that
one model, exported from it.

## System context view

![System context view](context.svg)

The BoardGameClub system is used by two human actors:
Customer and Administrator.

The system communicates with the external E-mail Service
to send booking notifications.

## Container view

![Container view](containers.svg)

| Container | Technology | What it is responsible for |
|---|---|---|
| Web App | HTML, JavaScript | Displays board games, available time slots and booking information. |
| API | Python, Flask | Processes booking requests, validates data, enforces business rules and sends notifications. |
| Database | SQLite | Stores users, categories, board games, bookings and notifications. |

The Web App communicates with the API using JSON over HTTP.
The API reads and writes data using SQL and communicates
with the external E-mail Service using HTTPS.

## ADR-001 — Store bookings and notifications before sending e-mail

**Status:** accepted

**Context.**

According to UC2 Book a Board Game, the system must create
a Booking and send a Notification to the customer.

Extension 6a states that the booking must remain stored
even when the E-mail Service is unavailable.

Business rule BR-1 also requires the system to prevent
overlapping bookings with Pending, Confirmed or Active
status.

**Decision.**

The API checks overlapping bookings and stores the Booking
and Notification within a single SQLite write transaction.

The API commits the transaction before contacting the
external E-mail Service.

If notification delivery succeeds, the API updates sent_at.
If delivery fails, sent_at remains NULL and the Notification
is kept for later delivery.

In Lab 5, the external E-mail Service will be simulated.

**Consequences.**

- Booking data remains stored even if the E-mail Service
  is unavailable.
- Booking and Notification data remain consistent.
- A serialized write transaction prevents concurrent
  overlapping bookings.
- Customers may receive notifications with a delay.
- A separate retry mechanism is required to deliver
  pending notifications.

**Alternatives that were rejected.**

Sending the e-mail before committing the transaction
was rejected because an external service failure could
prevent a valid booking from being stored.

Storing the booking and notification in separate
transactions was rejected because a failure could leave
a booking without a corresponding notification.