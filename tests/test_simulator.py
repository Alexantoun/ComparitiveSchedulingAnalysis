from collections import Counter

import pytest

from Simulation.simulator import (
    RESOURCE_POLICIES_E,
    SCHEDULER_POLICIES_E,
    Simulator,
)
from Tasks.task_queue import task_queue


NO_BLOCKING_CSV = "RMS_EDF_Schedulable_noBlocking.csv"
BLOCKING_CSV = "RMS_EDF_Schedulable_blocking.csv"
SCHEDULER_POLICIES = [
    SCHEDULER_POLICIES_E.RMS,
    SCHEDULER_POLICIES_E.EDF,
]
SCENARIO_CSVS = [NO_BLOCKING_CSV, BLOCKING_CSV]


class InspectableSimulator(Simulator):
    def get_resource_policy(self, tasks):
        self.created_resource_policy = super().get_resource_policy(tasks)
        return self.created_resource_policy


def run_scenario(
    csv_name,
    scheduler_policy,
    scenarios_dir,
    open_csv,
    resource_policy=RESOURCE_POLICIES_E.PIP,
):
    simulator = InspectableSimulator()
    simulator.schedulerPolicy = scheduler_policy
    simulator.resourcePolicy = resource_policy

    tasks = task_queue(open_csv(scenarios_dir / csv_name))
    expected_ticks = {
        job.task_id: job.executionTime
        for _, _, job in tasks.task_queue
    }

    result = simulator.run(tasks)
    return simulator, result, expected_ticks


@pytest.mark.parametrize("csv_name", SCENARIO_CSVS)
@pytest.mark.parametrize("scheduler_policy", SCHEDULER_POLICIES)
def test_scenarios_execute_all_work_without_misses(
    csv_name, scheduler_policy, scenarios_dir, open_csv
):
    _, result, expected_ticks = run_scenario(csv_name, scheduler_policy, scenarios_dir, open_csv)

    actual_ticks = Counter(tick for tick in result["timeline"] if tick is not None)

    assert sum(actual_ticks.values()) == 88
    assert sum(expected_ticks.values()) == 88
    assert actual_ticks == Counter(expected_ticks)
    assert result["missed"] == {}


def test_rms_and_edf_timelines_match_without_blocking(scenarios_dir, open_csv):
    _, rms, _ = run_scenario(NO_BLOCKING_CSV, SCHEDULER_POLICIES_E.RMS, scenarios_dir, open_csv)
    _, edf, _ = run_scenario(NO_BLOCKING_CSV, SCHEDULER_POLICIES_E.EDF, scenarios_dir, open_csv)

    assert rms["timeline"] == edf["timeline"]


@pytest.mark.parametrize("csv_name", SCENARIO_CSVS)
@pytest.mark.parametrize("scheduler_policy", SCHEDULER_POLICIES)
def test_pcp_matches_pip(csv_name, scheduler_policy, scenarios_dir, open_csv):
    _, pip, _ = run_scenario(
        csv_name, scheduler_policy, scenarios_dir, open_csv, RESOURCE_POLICIES_E.PIP
    )
    _, pcp, _ = run_scenario(
        csv_name, scheduler_policy, scenarios_dir, open_csv, RESOURCE_POLICIES_E.PCP
    )

    # Whole result: timeline, misses, blocking, inversions and scheduler counters must all agree.
    assert pcp == pip


def run_fixture(csv_name, scheduler_policy, resource_policy, fixtures_dir, open_csv):
    simulator = Simulator()
    simulator.schedulerPolicy = scheduler_policy
    simulator.resourcePolicy = resource_policy
    return simulator.run(task_queue(open_csv(fixtures_dir / csv_name)))


@pytest.mark.parametrize("scheduler_policy", SCHEDULER_POLICIES)
def test_no_protocol_priority_inversion_misses_deadline_pip_does_not(
    scheduler_policy, fixtures_dir, open_csv
):
    # L takes the lock at t=4, H-2 arrives at t=5 and blocks.
    # NONE: M-2 (no lock needed) preempts L at t=6-8, so H-2 only runs at t=10 -> misses deadline 10.
    # PIP:  L inherits H's priority, finishes its CS at t=6, H-2 runs at t=7.
    none = run_fixture(
        "priority_inversion.csv", scheduler_policy, RESOURCE_POLICIES_E.NONE, fixtures_dir, open_csv
    )
    pip = run_fixture(
        "priority_inversion.csv", scheduler_policy, RESOURCE_POLICIES_E.PIP, fixtures_dir, open_csv
    )

    assert "H-2" in none["missed"]
    assert pip["missed"] == {}
    assert none["timeline"][6] == "M-2"   # medium job runs while H waits on the lock
    assert pip["timeline"][6] == "L-1"    # lock holder runs at inherited priority instead


@pytest.mark.parametrize("scheduler_policy", SCHEDULER_POLICIES)
def test_no_protocol_records_unbounded_inversion(scheduler_policy, fixtures_dir, open_csv):
    inversions = run_fixture(
        "priority_inversion.csv", scheduler_policy, RESOURCE_POLICIES_E.NONE, fixtures_dir, open_csv
    )["inversions"]

    # t=5: L holds the lock and runs while H-2 waits -> bounded, direct blocking
    assert (5, "direct", "H-2", "L-1") in inversions
    # t=6: M-2 (doesn't use the lock) runs while H-2 still waits -> unbounded
    assert (6, "unbounded", "H-2", "M-2") in inversions


@pytest.mark.parametrize("resource_policy", [RESOURCE_POLICIES_E.PIP, RESOURCE_POLICIES_E.PCP])
@pytest.mark.parametrize("scheduler_policy", SCHEDULER_POLICIES)
def test_pip_and_pcp_only_record_direct_blocking(
    scheduler_policy, resource_policy, fixtures_dir, open_csv
):
    inversions = run_fixture(
        "priority_inversion.csv", scheduler_policy, resource_policy, fixtures_dir, open_csv
    )["inversions"]

    assert inversions, "expected the lock owner to block H at least once"
    assert all(kind == "direct" for _, kind, _, _ in inversions), inversions


@pytest.mark.parametrize("resource_policy", list(RESOURCE_POLICIES_E))
@pytest.mark.parametrize("scheduler_policy", SCHEDULER_POLICIES)
def test_no_inversion_recorded_without_blocking(
    scheduler_policy, resource_policy, scenarios_dir, open_csv
):
    _, result, _ = run_scenario(
        NO_BLOCKING_CSV, scheduler_policy, scenarios_dir, open_csv, resource_policy
    )
    assert result["inversions"] == []


@pytest.mark.parametrize("scheduler_policy", SCHEDULER_POLICIES)
def test_blocking_inherits_priority_and_releases_resource(
    scheduler_policy, scenarios_dir, open_csv
):
    simulator, result, _ = run_scenario(
        BLOCKING_CSV, scheduler_policy, scenarios_dir, open_csv
    )

    assert "T2-4" in result["blocked_ticks"]
    assert result["timeline"][15] == "T5-1"

    resource = simulator.created_resource_policy._resource
    assert resource.owner is None
    assert resource.waiters == []
