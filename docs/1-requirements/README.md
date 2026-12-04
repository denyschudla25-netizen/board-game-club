# Lab 1 — Requirements

## Use case diagram

![Use case diagram](use-case-diagram.svg)

[PlantUML source](use-case-diagram.puml)

## Actors

| Actor | Description |
|---|---|
| Customer | Browses board games, creates bookings and cancels bookings. |
| Administrator | Confirms bookings, issues board games and completes bookings. |
| E-mail Service | External system that sends booking notifications. |

## UC2 — Book a Board Game

| Field | Description |
|---|---|
| Primary actor | Customer |
| Level | User goal |
| Precondition | The customer is signed in. |
| Success guarantee | A Booking with Pending status is stored, and an e-mail notification is recorded for delivery. |

### Main success scenario

1. Customer selects a board game.
2. System shows the game details and available time slots.
3. Customer selects a time slot and submits a booking request.
4. System checks that the time slot is valid and does not overlap with existing Pending, Confirmed or Active bookings.
5. System creates a Booking with Pending status.
6. System records a Notification and sends it to the customer using the E-mail Service.
7. System shows the customer the booking details and its status.

### Extensions

- **4a. Invalid time slot:** System rejects the request and asks the customer to select a valid time slot. The use case continues at step 3.

- **4b. Board game is unavailable:** System rejects the request because another booking overlaps with the selected time slot. The use case continues at step 3.

- **6a. E-mail Service is unavailable:** System keeps the Booking and the pending Notification for later delivery. The use case continues at step 7.

## Terms

| Term | Definition |
|---|---|
| BoardGame | A board game available for booking in the club. |
| Booking | A reservation of a board game for a specific time interval. |
| Pending | A booking waiting for administrator confirmation. |
| Confirmed | A booking approved by an administrator. |
| Active | A booking for which the board game has been issued. |
| Completed | A successfully completed booking. |
| Cancelled | A cancelled booking. |
| Available time slot | A future time interval with an end time later than its start time and without overlapping Pending, Confirmed or Active bookings. |
| Notification | A message informing the customer about a booking. |

## Related business rules

- BR-1: A board game cannot have overlapping bookings with Pending, Confirmed or Active status.
- BR-2: Only an administrator can confirm a Pending booking.