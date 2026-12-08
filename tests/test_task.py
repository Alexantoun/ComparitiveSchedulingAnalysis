from Tasks import task
import pytest

@pytest.fixture
def test_params():
    return  {"name": "T123", "period": "3", "wcet": "5", "cs_time": "2", "cs_start": "2"}

def test_can_construct_task(test_params):
    job = task.task(test_params, arrival_time=4, instance=1)
    assert job is not None

def test_fields_parsed_from_strings(test_params):
    arrival_time = 2
    instance = 1

    job = task.task(test_params, arrival_time=arrival_time, instance=instance)
    assert job.taskName == "T123"
    assert job.arrivalTime == arrival_time
    assert job.instance == instance
    assert job.executionTime == 5
    assert job.deadline == arrival_time + int(test_params["period"])
    assert job.instance == instance
    assert job.remainingExecutionTime == int(test_params["wcet"])
    assert job.criticalSectionStart == int(test_params["cs_start"])

def test_remaining_execution_time_decrements_on_tick(test_params):
    job = task.task(test_params, arrival_time=0, instance=1)
    assert job.remainingExecutionTime == int(test_params["wcet"])
    job.tick()
    assert job.remainingExecutionTime == int(test_params["wcet"]) - 1
    job.tick()
    assert job.remainingExecutionTime == int(test_params["wcet"]) - 2

def test_on_task_complete_tick_returns_true(test_params):
    test_params["wcet"] = "2"
    test_params["cs_time"] = "0"
    test_params["cs_start"] = "0"
    job = task.task(test_params, arrival_time=0, instance=1)
    assert not job.tick()
    assert job.remainingExecutionTime != 0

    assert job.tick()
    assert job.remainingExecutionTime == 0

def test_passing_impossible_critical_section_values_raises_ValueError(test_params):
    test_params["wcet"] = "5"
    test_params["cs_time"] = "2"
    test_params["cs_start"] = "4"
    with pytest.raises(ValueError):
        job = task.task(test_params, arrival_time=0, instance=1)

@pytest.mark.parametrize("wcet, cs_time, cs_start, expected_entry", [
    ("1", "0", "0", [False]),               # T1: N    (no CS)
    ("1", "1", "0", [True]),                # T2: C
    ("3", "1", "1", [False, True, False]),  # T4: N C N
    ("2", "1", "1", [False, True]),         # T5: N C
    ])
def test_critical_section_entry_flag_each_tick(wcet, cs_time, cs_start, expected_entry):
    params = {"name": "X", "period": "10", "wcet": wcet, "cs_time": cs_time, "cs_start": cs_start}
    job = task.task(params, arrival_time=0, instance=1)
    seen = []
    while not job.is_done:
        seen.append(job.at_critical_section_entry)
        job.tick()

    assert seen == expected_entry

@pytest.mark.parametrize("wcet, cs_time, cs_start, expected_exit", [
    ("1", "0", "0", [False]),               # T1: N    (no CS)
    ("1", "1", "0", [True]),                # T2: C
    ("3", "1", "1", [False, True, False]),  # T4: N C N
    ("2", "1", "1", [False, True]),         # T5: N C
    ])
def test_critical_section_exit_flag_after_each_tick(wcet, cs_time, cs_start, expected_exit):
    params = {"name": "X", "period": "10", "wcet": wcet, "cs_time": cs_time, "cs_start": cs_start}
    job = task.task(params, arrival_time=0, instance=1)
    seen = []
    while not job.is_done:
        job.tick()
        seen.append(job.at_critical_section_exit)

    assert seen == expected_exit

def test_tick_past_execution_time_raises_runtime_error(test_params):
    job = task.task(test_params, arrival_time=0, instance=1)
    for _ in range(int(test_params["wcet"])):
        job.tick()
    assert job.is_done
    with pytest.raises(RuntimeError):
        job.tick()