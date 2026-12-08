import pytest

from Resources.resource_policy import PCP, NoProtocol
from Simulation.simulator import RESOURCE_POLICIES_E, Simulator
from Tasks import task
from Tasks.task_queue import task_queue


def make_job(name, period, priority, instance=1):
    job = task.task(
        {
            "name": name,
            "period": str(period),
            "wcet": "2",
            "cs_time": "1",
            "cs_start": "0",
        },
        arrival_time=0,
        instance=instance,
    )
    job.basePriority = priority
    job.effectivePriority = priority
    return job


def test_pcp_grants_free_lock_and_sets_owner():
    policy = PCP(ceiling=-5)
    job = make_job("T2", 5, priority=-5)

    assert policy.request(job) is True
    assert policy._resource.owner is job


def test_pcp_denies_held_lock_and_inherits_priority():
    policy = PCP(ceiling=-5)
    owner = make_job("T4", 20, priority=-20)
    requester = make_job("T2", 5, priority=-5, instance=2)
    assert policy.request(owner) is True

    assert policy.request(requester) is False
    assert policy._resource.owner is owner
    assert policy._resource.waiters == [requester]
    assert owner.effectivePriority == requester.effectivePriority


def test_pcp_release_resets_lock_priority_and_returns_waiters():
    policy = PCP(ceiling=-5)
    owner = make_job("T4", 20, priority=-20)
    waiter = make_job("T2", 5, priority=-5, instance=2)
    assert policy.request(owner) is True
    assert policy.request(waiter) is False

    released_waiters = policy.release(owner)

    assert released_waiters == [waiter]
    assert policy._resource.owner is None
    assert policy._resource.waiters == []
    assert owner.effectivePriority == owner.basePriority


def test_pcp_rejects_release_by_non_owner():
    policy = PCP(ceiling=-5)
    owner = make_job("T4", 20, priority=-20)
    other = make_job("T2", 5, priority=-5, instance=2)
    assert policy.request(owner) is True

    with pytest.raises(RuntimeError, match="released a resource it doesn't own"):
        policy.release(other)


def test_no_protocol_grants_free_lock():
    policy = NoProtocol()
    job = make_job("T4", 20, priority=-20)

    assert policy.request(job) is True
    assert policy._resource.owner is job


def test_no_protocol_blocks_without_inheritance():
    policy = NoProtocol()
    owner = make_job("T4", 20, priority=-20)
    requester = make_job("T2", 5, priority=-5, instance=2)
    assert policy.request(owner) is True

    assert policy.request(requester) is False
    assert policy._resource.waiters == [requester]
    assert owner.effectivePriority == -20   # unchanged: this is the difference from PIP


def test_no_protocol_release_returns_waiters():
    policy = NoProtocol()
    owner = make_job("T4", 20, priority=-20)
    waiter = make_job("T2", 5, priority=-5, instance=2)
    policy.request(owner)
    policy.request(waiter)

    assert policy.release(owner) == [waiter]
    assert policy._resource.owner is None


def test_simulator_sets_pcp_ceiling_from_lock_users(scenarios_dir, open_csv):
    simulator = Simulator()
    simulator.resourcePolicy = RESOURCE_POLICIES_E.PCP
    tasks = task_queue(open_csv(scenarios_dir / "RMS_EDF_Schedulable_blocking.csv"))

    policy = simulator.get_resource_policy(tasks)
    lock_users = [
        job for _, _, job in tasks.task_queue
        if job.criticalSectionTime > 0
    ]

    highest_priority_user = max(lock_users, key=lambda job: -job.relativeDeadline)

    assert highest_priority_user.taskName == "T2"
    assert all(job.taskName != "T1" for job in lock_users)
    assert policy._resource.ceiling == -5
