# BoardGameClub

BoardGameClub — система бронювання настільних ігор у клубі.
Система призначена для клієнтів та адміністраторів клубу.
Клієнти можуть переглядати доступні ігри та бронювати їх,
а адміністратори — керувати бронюваннями.
Система вирішує проблему подвійного бронювання та втрати
інформації під час ручного ведення записів.

| | |
|---|---|
| **Author** | Чудла Денис Андрійович, ІПЗ-33 |
| **Roles** | Customer, Administrator |
| **Main use case** | Book a Board Game |
| **Entity with a life cycle** | Booking: Pending, Confirmed, Active, Completed, Cancelled |
| **External system** | E-mail Service |

## Labs

| Lab | What is in it | Page |
|---|---|---|
| 1 — Requirements | Use case diagram; use case specification | [Lab 1](docs/1-requirements/README.md) |
| 2 — Structure and data | Class diagram; ERD; mapping table | [Lab 2](docs/2-structure/README.md) |
| 3 — Behavior | Sequence diagram; state machine | [Lab 3](docs/3-behavior/README.md) |
| 4 — Architecture | C4 model; architecture decision record | [Lab 4](docs/4-architecture/README.md) |
| 5 — Build and check | Implementation; tests; model comparison | [Lab 5](docs/5-build/README.md) |

How AI was used: [docs/ai-log.md](docs/ai-log.md).

## Business rules

| # | Rule |
|---|---|
| BR-1 | A board game cannot have overlapping bookings with Pending, Confirmed or Active status. |
| BR-2 | Only an administrator can confirm a Pending booking. |
| BR-3 | A booking can be cancelled only by its owner and only in Pending or Confirmed status. |
| BR-4 | Only an administrator can issue a board game for a Confirmed booking. |
| BR-5 | Only an administrator can complete an Active booking. |
| BR-6 | Completed and Cancelled bookings cannot change their status. |
| BR-7 | A booking must have a valid future time slot, and its end time must be later than its start time. |