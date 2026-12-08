from Tasks import task
import pytest

@pytest.fixture
def test_params():
    return  {"name": "T123", "period": "3", "wcet": "5", "cs_time": "2", "cs_start": "2"}

def test_can_construct_task(test_params):
    job = task.task(test_params, arrival_time=4, instance=1, base_priority=5)
    assert job is not None

def test_fields_parsed_from_strings(test_params):
    arrival_time = 2
    instance = 1
    base_priority = 5

    job = task.task(test_params, arrival_time=arrival_time, instance=instance, base_priority=base_priority)
    assert job.taskName == "T123"
    assert job.arrivalTime == arrival_time
    assert job.instance == instance
    assert job.executionTime == 5
    assert job.deadline == arrival_time + int(test_params["period"])
    assert job.instance == instance
    assert job.remainingExecutionTime == int(test_params["wcet"])
    assert job.criticalSectionStart == int(test_params["cs_start"])
    assert job.basePriority == base_priority
    assert job.effectivePriority == base_priority

def test_remaining_execution_time_decrements_on_tick(test_params):
    job = task.task(test_params, arrival_time=0, instance=1, base_priority=5)
    assert job.remainingExecutionTime == int(test_params["wcet"])
    job.tick()
    assert job.remainingExecutionTime == int(test_params["wcet"]) - 1
    job.tick()
    assert job.remainingExecutionTime == int(test_params["wcet"]) - 2

def test_on_task_complete_tick_returns_true(test_params):
    test_params["wcet"] = "2"
    test_params["cs_time"] = "0"
    test_params["cs_start"] = "0"
    job = task.task(test_params, arrival_time=0, instance=1, base_priority=5)
    assert not job.tick()
    assert job.remainingExecutionTime != 0

    assert job.tick()
    assert job.remainingExecutionTime == 0

def test_passing_impossible_critical_section_values_raises_ValueError(test_params):
    test_params["wcet"] = "5"
    test_params["cs_time"] = "2"
    test_params["cs_start"] = "4"
    with pytest.raises(ValueError):
        job = task.task(test_params, arrival_time=0, instance=1, base_priority=5)