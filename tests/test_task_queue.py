import heapq
import pytest
from Tasks import task_queue as taskQueue

def test_base_priority_scenario(scenarios_dir, open_csv):
    # periods T1=4, T2=5, T3=10, T4=20, T5=25 -> shorter period = higher priority
    expected = {"T1": 5, "T2": 4, "T3": 3, "T4": 2, "T5": 1}
    tq = taskQueue.task_queue(open_csv(scenarios_dir / "RMS_EDF_Schedulable.csv"))

    jobs_by_task = {}
    for _, _, job in tq.task_queue:
        jobs_by_task.setdefault(job.taskName, []).append(job)

    assert set(jobs_by_task) == set(expected)
    for name, jobs in jobs_by_task.items():
        for job in jobs:
            assert job.basePriority == expected[name], (
                f"{name}-{job.instance}: basePriority {job.basePriority}, expected {expected[name]}"
            )

def test_hyperperiod_two_tasks(fixtures_dir, open_csv):
    tq = taskQueue.task_queue(open_csv(fixtures_dir / "two_tasks.csv"))
    assert tq.hyperperiod == 6

def test_job_count_matches_hyperperiod(scenarios_dir, open_csv):
    # periods 4,5,10,20,25 -> H=100 -> 25+20+10+5+4 jobs
    tq = taskQueue.task_queue(open_csv(scenarios_dir / "RMS_EDF_Schedulable.csv"))
    assert tq.hyperperiod == 100
    assert len(tq.task_queue) == 64

def test_every_task_released_at_zero(scenarios_dir, open_csv):
    tq = taskQueue.task_queue(open_csv(scenarios_dir / "RMS_EDF_Schedulable.csv"))
    at_zero = {job.taskName for release, _, job in tq.task_queue if release == 0}
    assert at_zero == {"T1", "T2", "T3", "T4", "T5"}

@pytest.mark.parametrize("csv_name", ["fixtures/two_tasks.csv", "scenarios/RMS_EDF_Schedulable.csv"])
def test_heap_pops_in_arrival_order(csv_name, fixtures_dir, scenarios_dir, open_csv):
    base = {"fixtures": fixtures_dir, "scenarios": scenarios_dir}
    folder, filename = csv_name.split("/")
    tq = taskQueue.task_queue(open_csv(base[folder] / filename))

    heap = list(tq.task_queue)  # pop from a copy so the queue itself is untouched
    expected_count = len(heap)
    popped = []
    print(f"\npopping {expected_count} jobs from {csv_name}:")
    while heap:
        job = heapq.heappop(heap)[2]
        print(f"\t{job.ToString()}")
        popped.append(job)

    arrivals = [job.arrivalTime for job in popped]
    assert len(popped) == expected_count
    assert arrivals == sorted(arrivals), f"pop order not increasing: {arrivals}"


def _label(job):
    return f"{job.taskName}-{job.instance}"


@pytest.mark.parametrize("csv_name", ["fixtures/two_tasks.csv", "scenarios/RMS_EDF_Schedulable.csv"])
def test_release_matches_heap_each_tick(csv_name, fixtures_dir, scenarios_dir, open_csv):
    base = {"fixtures": fixtures_dir, "scenarios": scenarios_dir}
    folder, filename = csv_name.split("/")
    tq = taskQueue.task_queue(open_csv(base[folder] / filename))

    total_jobs = len(tq.task_queue)
    released_total = 0

    for current_time in range(tq.hyperperiod):
        # Re-pull the live heap each tick and work out what SHOULD release now.
        snapshot = sorted(tq.task_queue)  # (release, counter, job); counter keeps ties ordered
        expected = [job for release, _, job in snapshot if release <= current_time]
        expected_remaining = [job for release, _, job in snapshot if release > current_time]

        released = tq.release(current_time)
        assert released is not None, "release() returned None; it should return the list of released jobs"

        print(f"t={current_time:>3}: released {[_label(j) for j in released]}")

        # Exactly the expected jobs, same objects, same (arrival, counter) order.
        assert [id(j) for j in released] == [id(j) for j in expected], (
            f"t={current_time}: expected {[_label(j) for j in expected]}, "
            f"got {[_label(j) for j in released]}"
        )
        # Everything released at this tick arrives exactly now (earlier ones went on earlier ticks).
        assert all(j.arrivalTime == current_time for j in released)

        # Heap afterwards holds exactly the not-yet-due jobs.
        assert {id(job) for _, _, job in tq.task_queue} == {id(j) for j in expected_remaining}
        assert all(release > current_time for release, _, _ in tq.task_queue)

        released_total += len(released)

    assert released_total == total_jobs
    assert len(tq.task_queue) == 0
