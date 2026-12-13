# `khulnasoft-schedules` — Schedules client

`khulnasoft-schedules` is the Khulnasoft Schedules client for Python —
declare recurring and one-off schedules in code or manage them over the API.
A schedule fires on a cron cadence or once at a fixed time, and publishes to a
Khulnasoft Queue topic.

## Declare schedules in code

`@schedule` declares a function as the handler of a recurring schedule:

```python
# jobs.py
from khulnasoft.schedules import Cron, ScheduleMetadata, schedule


@schedule(cron=Cron(hour=3))
def reindex() -> None:
    ...


@schedule(cron="*/15 * * * *", name="sync-billing", timezone="America/New_York")
async def sync_billing(metadata: ScheduleMetadata) -> None:
    print(f"Running {metadata.name}, scheduled at {metadata.scheduled_at}")
```

Deploy them by naming the module in `khulnasoft.json`:

```json
{
  "schedules": {
    "jobs": { "runtime": "python", "root": ".", "entrypoint": "jobs" }
  }
}
```

Each schedule is named after the entry and the schedule (`jobs.reindex`). The
schedule name defaults to the function's name and must be unique per module.
A parameter annotated `ScheduleMetadata` receives the firing's metadata. To
run one function on several schedules, stack `@schedule` with explicit `name=`
values.

`max_duration` and `regions` configure the function a schedule runs in;
schedules sharing settings share a function deployment.

`get_registered_schedules()` returns the module's schedules and
`RegisteredSchedule.run(metadata)` invokes a handler for one firing.

## Manage schedules

```python
from datetime import timedelta
from khulnasoft.schedules import Cron, create_schedule, query_schedules

schedule = await create_schedule(
    "cleanup",
    topic="scheduled-cleanup",
    cron=Cron(hour=3),  # every day at 03:00
    jitter=timedelta(minutes=2),
    payload={"max_age_days": 30},
)

async for schedule in query_schedules():
    print(schedule.name, schedule.expression, schedule.is_active)
```

`cron=` takes a `Cron` or a crontab string. Fields left out of a `Cron`
default to `*`, except fields less significant than every field you set, which
default to their minimum (`Cron(hour=3)` is `0 3 * * *`). `jitter` spreads each
firing over a random delay of 1 to 15 whole minutes.

Cron expressions evaluate in UTC unless you pass an IANA `timezone`. Pass
`at=` instead of `cron=` for a schedule that fires once; an aware `datetime`
supplies the timezone itself, a naive one needs explicit `timezone=`.

`get_schedule`, `update_schedule`, `enable_schedule`, `disable_schedule`,
`invoke_schedule`, and `delete_schedule` take the schedule name and an
optional `namespace=`. A missing schedule raises `ScheduleNotFoundError`.

The same surface is available synchronously via `khulnasoft.schedules.sync`.

## Read the firing

A `run` schedule executes a container command once per firing; its metadata
arrives in `KHULNASOFT_SCHEDULE_*` environment variables. Read them with
`ScheduleMetadata.from_env()`, or from HTTP request headers with
`ScheduleMetadata.from_headers()` when handling a firing in your own route.

## Configuration

Requests authenticate with the deployment's Khulnasoft OIDC token and target
the public Schedules service, overridable with `KHULNASOFT_SCHEDULE_BASE_URL`.
Override per session with `SchedulesServiceOptions` — `base_url`,
`credentials_factory` (e.g. `static_credentials_factory(token)`), and
`timeout`. Under `khulnasoft dev`, the SDK uses the local Schedules API
automatically.
