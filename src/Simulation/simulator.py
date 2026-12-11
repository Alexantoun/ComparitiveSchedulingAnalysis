import enum
from pathlib import Path

from Resources.resource_policy import *
from Scheduler.scheduler import scheduler
import Scheduler.scheduling_policy
from Tasks.task_queue import task_queue
from Simulation.sim_log import LOG, log_to_file

BASE_DIR = Path(__file__).resolve().parent
SCENARIOS_DIR = BASE_DIR.parent / "scenarios"

class SCHEDULER_POLICIES_E(enum.Enum):
    RMS = 1
    EDF = 2

class RESOURCE_POLICIES_E(enum.Enum):
    PIP = 1
    PCP = 2
    NONE = 3

class Simulator:
    def __init__(self):
        self._schedulerPolicy = None
        self._resourcePolicy = None

    def run(self, tasks: task_queue):
        LOG.info(f"Running with hyperperiod = {tasks.hyperperiod}")
        _resource_policy = self.get_resource_policy(tasks)
        _scheduler = scheduler(self.instantiate_scheduling_policy())

        timeline = []       #one entry per tick. for visualization
        inversions = []     # (time occurred, "direct"/"unbounded", blocked task ID, running task ID)
        missed = {}         #task ID -> deadline
        blocked_ticks = {}  #task ID -> blocked ticks.

        for time in range(tasks.hyperperiod):
            _scheduler.admit(tasks.release(time))
            self._record_misses(_scheduler, time, missed) #check deadlines of the tasks running

            job = _scheduler.pick() #pick a job for current tick

            # incase nothing is in schedule, move onto next tick.
            # if job is at critical section, but cant get resource -> block and repick
            while job is not None and job.at_critical_section_entry and not _resource_policy.request(job):
                _scheduler.block(job)
                job = _scheduler.pick()

            for blocked_job in _scheduler.blocked_jobs:# Record every tick that blocked jobs wait for
                blocked_ticks[blocked_job.task_id] = blocked_ticks.get(blocked_job.task_id, 0) + 1

            for blocked_job in _scheduler.blocked_jobs:
                if job is not None and job.basePriority < blocked_job.basePriority:
                    kind = "direct" if job is _resource_policy.owner else "unbounded"
                    inversions.append((time, kind, blocked_job.task_id, job.task_id))
                    LOG.info(f"SIMULATOR: t={time} PRIORITY INVERSION ({kind}) -- "
                          f"{blocked_job.task_id} (prio {blocked_job.basePriority}) blocked while "
                          f"{job.task_id} (prio {job.basePriority}) runs")

            if job is None: #record idleness
                timeline.append(None)
                continue

            job.tick() # run one tick
            timeline.append(job.task_id)

            if job.at_critical_section_exit: #job releases resource
                jobs_that_were_blocked = _resource_policy.release(job)
                _scheduler.unblock_jobs(jobs_that_were_blocked)
            if job.is_done:
                _scheduler.finish_job(job)

        self._record_misses(_scheduler, tasks.hyperperiod, missed)  # check deadlines of the tasks running
        return {"missed": missed,
                "blocked_ticks": blocked_ticks,
                "timeline": timeline,
                "inversions": inversions,
                "preemptions": _scheduler.preemptions,
                "context_switches": _scheduler.context_switches,
                "utilization": 1 - timeline.count(None) / len(timeline)}  # 1 - idle ticks / total ticks

    def simulate(self):
        if self.schedulerPolicy is None:
            raise ValueError('SchedulerPolicy must be set')
        if self.resourcePolicy is None:
            raise ValueError('ResourcePolicy must be set')


        csv_files = list(SCENARIOS_DIR.glob("*.csv"))
        if not csv_files:
            raise FileNotFoundError(f"No CSV files found for this simulator in {SCENARIOS_DIR}")

        results = {}
        for scenario in csv_files:
            with open(file=scenario, mode='r') as csv_file:
                task_q = task_queue(csv_file)
            with log_to_file(self.schedulerPolicy.name, self.resourcePolicy.name, scenario.stem):
                results[scenario.stem] = self.run(task_q)

        return results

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

    def get_resource_policy(self, tasks) -> resource_policy:
        """Initializes and Returns the resource policy"""
        if self.resourcePolicy == RESOURCE_POLICIES_E.NONE:
            return NoProtocol()
        if self.resourcePolicy == RESOURCE_POLICIES_E.PIP:
            return PIP()
        critical_section_users = [job for _, _, job in tasks.task_queue if job.criticalSectionTime > 0]
        return PCP(max((-job.relativeDeadline for job in critical_section_users), default=None))

    def instantiate_scheduling_policy(self) -> Scheduler.scheduling_policy.schedulingPolicy:
        return Scheduler.scheduling_policy.RMS() if self.schedulerPolicy is SCHEDULER_POLICIES_E.RMS \
            else Scheduler.scheduling_policy.EDF()

    def _record_misses(self, sched, time: int, missed): #check deadlines of the tasks running
        for job in sched.ready_jobs:
            if job.deadline <= time:
                missed[job.task_id] = job.deadline

        for job in sched.blocked_jobs:
            if job.deadline <= time:
                missed[job.task_id] = job.deadline