from Scheduler.scheduler import scheduler
from Scheduler.scheduling_policy import RMS, EDF
from Tasks import task


def make_job(name, period, arrival_time=0, wcet="1"):
    """Builds a job by hand: no critical section, deadline = arrival + period."""
    params = {"name": name, "period": str(period), "wcet": wcet, "cs_time": "0", "cs_start": "0"}
    job = task.task(params, arrival_time=arrival_time, instance=1)
    return job


def test_rms_picks_shortest_period():
    sched = scheduler(RMS())
    job_10 = make_job("T10", 10)
    job_4 = make_job("T4", 4)
    job_20 = make_job("T20", 20)
    sched.admit([job_10, job_4, job_20])
    job = sched.pick()
    assert job is job_4


def test_edf_picks_earliest_deadline():
    sched = scheduler(EDF())
    long_job = make_job("T20", 20, arrival_time=0)    # deadline 20
    short_job = make_job("T4", 4, arrival_time=18)    # deadline 22
    sched.admit([long_job, short_job])

    # RMS would choose short_job (shorter period); EDF chooses the earlier deadline
    assert sched.pick() is long_job


def test_rms_and_edf_disagree_on_same_jobs():
    rms_sched = scheduler(RMS())
    rms_long = make_job("T20", 20, arrival_time=0)
    rms_short = make_job("T4", 4, arrival_time=18)
    rms_sched.admit([rms_long, rms_short])

    edf_sched = scheduler(EDF())
    edf_long = make_job("T20", 20, arrival_time=0)
    edf_short = make_job("T4", 4, arrival_time=18)
    edf_sched.admit([edf_long, edf_short])

    assert rms_sched.pick() is rms_short
    assert edf_sched.pick() is edf_long


def test_pick_does_not_remove_job():
    sched = scheduler(RMS())
    job = make_job("T1", 5)
    sched.admit([job])

    picked = sched.pick()

    assert picked is job
    assert job in sched.ready_jobs
    assert len(sched.ready_jobs) == 1


def test_tie_keeps_running_job():
    sched = scheduler(RMS())
    job_a = make_job("A", 5)
    job_b = make_job("B", 5)    # same period, same priority as A
    sched.admit([job_a, job_b])

    first = sched.pick()
    second = sched.pick()

    assert first is second
    assert sched.preemptions == 0
    assert sched.context_switches == 0


def test_preemption_is_counted():
    sched = scheduler(RMS())
    low = make_job("Low", 20)
    sched.admit([low])
    assert sched.pick() is low

    high = make_job("High", 4, arrival_time=1)
    sched.admit([high])
    assert sched.pick() is high

    assert sched.preemptions == 1
    assert sched.context_switches == 1


def test_switch_from_blocked_job_is_not_a_preemption():
    sched = scheduler(RMS())
    low = make_job("Low", 20)
    sched.admit([low])
    assert sched.pick() is low

    sched.block(low)
    high = make_job("High", 4, arrival_time=1)
    sched.admit([high])
    assert sched.pick() is high

    assert sched.context_switches == 1
    assert sched.preemptions == 0


def test_switch_from_completed_job_is_not_a_preemption():
    sched = scheduler(RMS())
    low = make_job("Low", 20)
    sched.admit([low])
    assert sched.pick() is low

    low.tick()
    sched.finish_job(low)
    high = make_job("High", 4, arrival_time=1)
    sched.admit([high])
    assert sched.pick() is high

    assert sched.context_switches == 1
    assert sched.preemptions == 0


def test_transition_through_idle_is_not_a_context_switch():
    sched = scheduler(RMS())
    first = make_job("First", 20)
    sched.admit([first])
    assert sched.pick() is first

    sched.block(first)
    assert sched.pick() is None

    next_job = make_job("Next", 4, arrival_time=1)
    sched.admit([next_job])
    assert sched.pick() is next_job

    assert sched.context_switches == 0
    assert sched.preemptions == 0

def test_blocked_job_is_skipped_until_unblocked():
    sched = scheduler(RMS())
    high = make_job("High", 4)
    low = make_job("Low", 20)
    sched.admit([high, low])

    sched.block(high)
    assert sched.pick() is low
    assert high in sched.blocked_jobs
    assert high not in sched.ready_jobs

    sched.unblock_jobs([high])
    assert sched.pick() is high
    assert high not in sched.blocked_jobs


def test_pick_on_empty_scheduler_returns_none():
    sched = scheduler(RMS())
    assert sched.pick() is None
