import enum
from multiprocessing.spawn import prepare
from pathlib import Path
from Tasks.task_queue import task_queue

BASE_DIR = Path(__file__).resolve().parent
SCENARIOS_DIR = BASE_DIR.parent / "scenarios"

class SCHEDULER_POLICIES_E(enum.Enum):
    BEST_EFFORT = 0
    RMS = 1
    EDF = 2

class RESOURCE_POLICIES_E(enum.Enum):
    PCP = 0
    PIP = 1
    NONE = 2

class Simulator:
    def __init__(self):
        self._schedulerPolicy = None
        self._resourcePolicy = None

    def run(self, tasks: task_queue):
        print(f"Running with hyperperiod = {tasks.hyperperiod}")
        for time in range(tasks.hyperperiod):
            pass

        # for t in range(hyperperiod):
        #     ready += tq.release(t)
        #     while True:
        #         job = scheduler.pick(ready)  # highest effective_priority
        #         if job is None:
        #             break  # idle tick
        #         if job.at_cs_entry() and not resources.request(job, t):
        #             ready.remove(job);
        #             blocked.append(job)  # policy may raise the owner's priority here
        #             continue  # pick again
        #         break
        #     if job:
        #         job.tick()
        #         if job.at_cs_exit():
        #             woken = resources.release(job, t)  # restores priority, picks next owner
        #             # move `woken` from blocked back to ready
        #         if job.done(): ready.remove(job)
        #     # check deadline misses here

    def simulate(self):
        if self.schedulerPolicy is None:
            raise ValueError('SchedulerPolicy must be set')
        if self.resourcePolicy is None:
            raise ValueError('ResourcePolicy must be set')

        print(f"Simulating with scheduler: {self.schedulerPolicy}, and resource: {self.resourcePolicy}")

        csv_files = list(SCENARIOS_DIR.glob("*.csv"))
        if not csv_files:
            raise FileNotFoundError(f"No CSV files found for this simulator in {SCENARIOS_DIR}")

        for scenario in csv_files:
            with open(file=scenario, mode='r') as csv_file:
                taskQueue = task_queue(csv_file)
                self.run(taskQueue)

    @property
    def schedulerPolicy(self):
        return self._schedulerPolicy

    @property
    def resourcePolicy(self):
        return self._resourcePolicy

    @schedulerPolicy.setter
    def schedulerPolicy(self, value):
        if not isinstance(value, SCHEDULER_POLICIES_E):
            raise TypeError('SchedulerPolicy must be an instance of SCHEDULER_POLICIES_E')
        self._schedulerPolicy = value

    @resourcePolicy.setter
    def resourcePolicy(self, value):
        if not isinstance(value, RESOURCE_POLICIES_E):
            raise TypeError('ResourcePolicy must be an instance of RESOURCE_POLICIES_E')
        self._resourcePolicy = value
