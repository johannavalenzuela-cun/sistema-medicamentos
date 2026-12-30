from datetime import UTC, datetime, time, timedelta

from models.medication import Medication
from models.schedule import Schedule
from services.schedule_engine import ScheduleEngine


# Fake repositories
class FakeMedicationRepo:
    """Provide a mock medication repository."""

    def __init__(self, medications):
        self._medications = medications

    def add(self, medication):
        return medication

    def get_all(self):
        """Return all mock medications."""
        return self._medications

    def get_by_id(self, medication_id):
        for med in self._medications:
            if med.id == medication_id:
                return med

        raise KeyError(medication_id)

    def update(self, medication):
        return medication

    def delete(self, medication_id):
        return None


class FakeScheduleRepo:
    """Provide a mock schedule repository."""

    def __init__(self, schedules_by_med_id):
        self._data = schedules_by_med_id

    def add(self, schedule):
        return schedule

    def get_all(self):
        schedules = []

        for schedule_list in self._data.values():
            schedules.extend(schedule_list)

        return schedules

    def get_by_id(self, schedule_id):
        raise KeyError(schedule_id)

    def get_by_medication(self, medication_id):
        """Return schedules for a medication."""
        return self._data.get(medication_id, [])

    def update(self, schedule):
        return schedule

    def delete(self, schedule_id):
        return None

    def delete_by_medication(self, medication_id):
        return None


# Tests
def test_generate_dose_events_basic():
    """Verify dose events are generated for scheduled times."""

    today_utc = datetime.now(UTC).date()

    schedule = Schedule(
        times=[time(8, 0), time(20, 0)],
        start_date=today_utc,
        end_date=today_utc,
    )

    engine = ScheduleEngine(
        FakeMedicationRepo([]),
        FakeScheduleRepo({}),
    )

    events = engine.generate_dose_events(schedule)

    assert len(events) == 2
    assert events[0].time() == time(8, 0)
    assert events[1].time() == time(20, 0)


def test_generate_dose_events_no_end_date():
    """Verify schedules without an end date generate no events."""

    today_utc = datetime.now(UTC).date()

    schedule = Schedule(
        times=[time(9, 0)],
        start_date=today_utc,
        end_date=None,
    )

    engine = ScheduleEngine(
        FakeMedicationRepo([]),
        FakeScheduleRepo({}),
    )

    events = engine.generate_dose_events(schedule)

    assert events == []


def test_get_next_dose_returns_future_dose():
    """Verify the next upcoming dose is returned."""

    now_utc = datetime.now(UTC)

    later_today = (now_utc + timedelta(minutes=1)).time()
    today_utc = now_utc.date()

    if (now_utc + timedelta(minutes=1)).date() > today_utc:
        later_today = time(23, 59, 59)

    schedule = Schedule(
        times=[later_today],
        start_date=today_utc,
        end_date=today_utc,
    )

    med = Medication(id="1", name="TestMed")

    med_repo = FakeMedicationRepo([med])
    sched_repo = FakeScheduleRepo({"1": [schedule]})

    engine = ScheduleEngine(med_repo, sched_repo)

    next_dose = engine.get_next_dose("1")

    assert next_dose is not None


def test_get_next_dose_returns_none_if_no_future():
    """Verify None is returned when no future doses exist."""

    now_utc = datetime.now(UTC)

    past_time = (now_utc - timedelta(hours=2)).time()
    today_utc = now_utc.date()

    schedule = Schedule(
        times=[past_time],
        start_date=today_utc,
        end_date=today_utc,
    )

    med = Medication(id="1")

    med_repo = FakeMedicationRepo([med])
    sched_repo = FakeScheduleRepo({"1": [schedule]})

    engine = ScheduleEngine(med_repo, sched_repo)

    assert engine.get_next_dose("1") is None


def test_get_today_schedule_returns_sorted_results():
    """Verify today's schedule is returned in chronological order."""

    today_utc = datetime.now(UTC).date()

    s1 = Schedule(
        times=[time(20, 0)],
        start_date=today_utc,
        end_date=today_utc,
    )

    s2 = Schedule(
        times=[time(8, 0)],
        start_date=today_utc,
        end_date=today_utc,
    )

    med = Medication(id="1", name="TestMed")

    med_repo = FakeMedicationRepo([med])
    sched_repo = FakeScheduleRepo({"1": [s1, s2]})

    engine = ScheduleEngine(med_repo, sched_repo)

    results = engine.get_today_schedule()

    assert len(results) == 2
    assert results[0][1].time() == time(8, 0)
    assert results[1][1].time() == time(20, 0)


def test_get_overdue_doses_returns_past_only():
    """Verify only overdue doses are returned."""

    now_utc = datetime.now(UTC)

    past_time = (now_utc - timedelta(minutes=10)).time()
    future_time = (now_utc + timedelta(minutes=10)).time()

    today_utc = now_utc.date()

    if (now_utc - timedelta(minutes=10)).date() < today_utc:
        past_time = (now_utc - timedelta(minutes=1)).time()

    if (now_utc + timedelta(minutes=10)).date() > today_utc:
        future_time = (now_utc + timedelta(minutes=1)).time()

    schedule = Schedule(
        times=[past_time, future_time],
        start_date=today_utc,
        end_date=today_utc,
    )

    med = Medication(id="1")

    med_repo = FakeMedicationRepo([med])
    sched_repo = FakeScheduleRepo({"1": [schedule]})

    engine = ScheduleEngine(med_repo, sched_repo)

    overdue = engine.get_overdue_doses()

    assert len(overdue) == 1

def _engine():
    return ScheduleEngine(FakeMedicationRepo([]), FakeScheduleRepo({}))


def test_weekly_schedule_only_uses_chosen_days():
    """Semanal con lunes y jueves: solo da dosis esos días."""

    monday = datetime(2027, 1, 4).date()
    schedule = Schedule(
        times=[time(8, 0)],
        frequency="weekly",
        days_of_week=[0, 3],
        start_date=monday,
        end_date=monday + timedelta(days=13),
    )

    days = [dt.weekday() for dt in _engine().generate_dose_events(schedule)]

    assert days == [0, 3, 0, 3]


def test_daily_schedule_ignores_chosen_days():
    """Diaria: todos los días, aunque haya días marcados."""

    monday = datetime(2027, 1, 4).date()
    schedule = Schedule(
        times=[time(8, 0)],
        frequency="daily",
        days_of_week=[0],
        start_date=monday,
        end_date=monday + timedelta(days=6),
    )

    assert len(_engine().generate_dose_events(schedule)) == 7
