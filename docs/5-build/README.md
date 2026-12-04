# Lab 5 — Build and check

## What was built

UC2 Book a Board Game, from a JSON API request to persistent SQLite storage, plus all modeled booking state transitions.

| File | What it is | Model it follows |
|---|---|---|
| `src/api.py` | Flask REST API | Lab 3 sequence diagram; Lab 4 API |
| `src/db.py` | SQLite schema and demo data | Lab 2 ERD |
| `src/bookings.py` | Booking rules, notifications and state machine | Labs 1, 3 and ADR-001 |
| `tests/test_bookings.py` | Automated service and database tests | Lab 3 TC1–TC8 |

## How to run it

Python 3.10 or newer and Flask 3.1. Run from the repository root. On Windows PowerShell:

```powershell
python -m pip install -r requirements.txt
```

```powershell
python -m src.api
```

In a second terminal:

```powershell
python -m unittest discover -s tests -v
```

Example requests (PowerShell; use a fresh time slot for each new booking):

```powershell
Invoke-RestMethod http://127.0.0.1:8000/board-games/1
```

```powershell
$start = [DateTime]::UtcNow.AddDays(1)
$body = @{user_id=1; board_game_id=1; start_time=$start.ToString('o'); end_time=$start.AddHours(2).ToString('o')} | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/bookings -ContentType 'application/json' -Body $body
```

Expected response: HTTP 201 Created, a booking object with `id`, `user_id`, `board_game_id`, `start_time`, `end_time`, and `status: Pending`.

Repeat the same request:

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/bookings -ContentType 'application/json' -Body $body
```

Expected response: HTTP 409 Conflict, `{"error":"Board game is unavailable for this time slot"}`. No additional booking or notification is inserted.

The database is created automatically as `boardgameclub.db` and survives a server restart. Demo customer ID is 1, administrator ID is 2, and another customer ID is 3. The demo accepts IDs instead of real authentication; it must not be exposed publicly.

## The state machine in the code

`src/bookings.py`, `TRANSITIONS` and `next_status` are the single place that decides transitions after creation. Creation initializes the booking as Pending.

```python
TRANSITIONS = {
    ('Pending', 'confirm'): ('Confirmed', 'Administrator'),
    ('Pending', 'cancel'): ('Cancelled', 'Owner'),
    ('Confirmed', 'cancel'): ('Cancelled', 'Owner'),
    ('Confirmed', 'issue'): ('Active', 'Administrator'),
    ('Active', 'complete'): ('Completed', 'Administrator'),
}
```

The function rejects missing transitions and checks the role or ownership guard before returning the target state. Tests exercise permitted and rejected transitions.

## Code against the models

| # | In the models | In the code | Verdict | Decision |
|---|---|---|---|---|
| 1 | Lab 1 UC2 steps 4–5: check overlap and create Pending booking | `src/bookings.py`, `create_booking` | Convergence | Keep |
| 2 | Lab 1 extensions 4a and 4b | `create_booking`: invalid slot gives 400; overlapping slot gives 409 | Convergence | Keep |
| 3 | Lab 2 ERD: five tables, keys and status | `src/db.py`, `SCHEMA` | Convergence | Keep; SQLite stores timestamps as normalized UTC text |
| 4 | Lab 3 state machine and state-event table | `TRANSITIONS`, `next_status`, `change_status` | Convergence | Keep |
| 5 | Lab 3 POST /bookings and alternative responses | `src/api.py`, `book` | Convergence | Keep |
| 6 | Lab 4 ADR-001: commit before e-mail delivery | `create_booking`: BEGIN IMMEDIATE, commit, simulated send | Convergence | Keep |
| 7 | Lab 4 Web App container | No HTML/JavaScript interface; PowerShell calls API | Absence | Accept: only the main vertical slice is required |
| 8 | Lab 1 signed-in customer precondition | `src/api.py`: user_id is supplied without authentication | Absence | Accept for local demo; authentication required for production |
| 9 | Lab 4 real external E-mail Service over HTTPS | `simulated_email` prints the message | Absence | Accept: external integration is simulated for Lab 5 |
| 10 | Lab 1 extension 6a and Lab 4 ADR: later delivery | `create_booking` retains unsent Notification but no retry worker exists | Absence | Accept for the slice; add a retry worker before deployment |
| 11 | Lab 3 GET /board-games/{id} returns available time slots | `src/api.py`, `game` returns occupied_slots | Divergence | Accept: terminal caller chooses a future interval outside occupied slots; API validates it |

**What the comparison showed.** The central booking rules, persistent data and state transitions follow the models. The Web App, authentication, real e-mail delivery and retry worker are intentionally outside this local demonstration. The API exposes occupied intervals rather than computing a list of available slots.

## Test results

All automated tests passed successfully.

```text
Ran 10 tests in 0.414s

OK
```

The API was also tested manually:

- GET /board-games: successful.
- POST /bookings: booking created successfully.
- Repeated overlapping booking: 409 Conflict.

The results confirm that the implemented booking
scenario and its business rules work correctly.