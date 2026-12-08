#TODO: WHEN RECEIVING TASKS FROM THE TASK QUEUE - RE-work out the tasks priorites
from Scheduler.scheduling_policy import schedulingPolicy
from Tasks import task
from Simulation.sim_log import LOG
class scheduler:
    """Picks which ready job runs. Knows nothing about locks or time"""
    def __init__(self, scheduling_policy: schedulingPolicy):
        self.scheduling_policy = scheduling_policy
        self.ready_jobs: list[task.task] = []    # Jobs that can execute in current cycle
        self.blocked_jobs: list[task.task] = []  # Jobs that cannot execute
        self.current_job = None
        self.preemptions = 0
        self.context_switches = 0

    def admit(self, jobs: list):
        if len(jobs) == 0:
            return

        self.scheduling_policy.assign_task_priorities(jobs)
        self.ready_jobs.extend(jobs)

    def pick(self) -> task.task:
        """Returns highest priority job WITHOUT removing it, and counts preemptions and context switches"""
        if not self.ready_jobs:
            self.current_job = None
            return None

        job = max(self.ready_jobs, key=lambda j: \
            (self.scheduling_policy.key(j), j is self.current_job,  #In a deadline tie keep current job
                                                -j.arrivalTime))    # then next earliest arrival

        if (self.current_job is not None) and job != self.current_job: # if there is current job, and selected job is diff == Context switch
            self.context_switches += 1
            LOG.info(f"SCHEDULER: Context switch count increased to: {self.context_switches}")
            if self.current_job in self.ready_jobs: # Only counts as preemption if the selected job removes already running job
                self.preemptions += 1
                LOG.info(f"SCHEDULER: {job.task_id} preempted {self.current_job.task_id}. Preemptions: {self.preemptions}")

        self.current_job = job
        return job

    def block(self, job: task.task):
        """Moves the job from ready_jobs to blocked_jobs"""
        if job in self.ready_jobs:
            self.ready_jobs.remove(job)
            self.blocked_jobs.append(job)
        else:
            raise RuntimeError(f"Scheduler::block. {job.taskName}-{job.instance} not in blocked jobs")

    def unblock_jobs(self, jobs: list):
        """removes jobs from blocked_jobs"""
        for job in jobs:
            if job in self.blocked_jobs:
                self.blocked_jobs.remove(job)
                self.ready_jobs.append(job)
            elif not job in self.blocked_jobs:
                raise RuntimeError(f"Scheduler::unblock_jobs. {job.taskName}-{job.instance} not in blocked jobs")

    def finish_job(self, job:task.task):
        """removes job from ready_jobs"""
        if job in self.ready_jobs and job.is_done:
            self.ready_jobs.remove(job)

        elif not job in self.ready_jobs:
            raise RuntimeError(f"Scheduler::finish_job. {job.taskName}-{job.instance} not in ready jobs")
        elif not job.is_done:
            raise RuntimeError(f"Scheduler::finish_job. {job.taskName}-{job.instance} not done")

    @property
    def scheduling_policy(self)->schedulingPolicy:
        return self._policy
    @scheduling_policy.setter
    def scheduling_policy(self, value: schedulingPolicy):
        self._policy = value

    @property
    def current_job(self)->task.task:
        return self._current_job
    @current_job.setter
    def current_job(self, value: task.task):
        self._current_job = value

    @property
    def preemptions(self)->int:
        return self._preemptions
    @preemptions.setter
    def preemptions(self, value: int):
        self._preemptions = value

    @property
    def context_switches(self)->int:
        return self._context_switches
    @context_switches.setter
    def context_switches(self, value: int):
        self._context_switches = value
