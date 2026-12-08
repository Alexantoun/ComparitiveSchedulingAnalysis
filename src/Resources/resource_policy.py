from Resources import resource
from Tasks import task
from Simulation.sim_log import LOG

class resource_policy:
    def __init__(self, ceiling=0):
        self._resource = resource.resource(ceiling=ceiling)

    def request(self, job:task.task) -> bool:
        """If resource free, assigns owner. returns true if granted, false if busy"""
        pass

    def release(self, job: task.task) -> list:
        r = self._resource
        if r.owner is not job:
            raise RuntimeError(f"{job.taskName}-{job.instance} released a resource it doesn't own "
                               f"(owner: {r.owner.taskName if r.owner else None})")

        job.effectivePriority = job.basePriority  # drop inherited priority
        woken = r.waiters
        r.waiters = []
        LOG.info(f"RESOURCE: {self.ToString()} -- {job.taskName}-{job.instance} released resouce.")
        r.owner = None
        return woken

    def ToString(self):
        raise NotImplementedError

    @property
    def owner(self):
        return self._resource.owner

class NoProtocol(resource_policy):
    """Plain mutex: grant if free, otherwise block. No priority inheritance, so priority inversion is unbounded."""
    def request(self, job:task.task) -> bool:
        r = self._resource
        if r.owner is None:
            r.owner = job
            return True
        r.waiters.append(job)   # owner keeps its own priority: medium-priority jobs can preempt it
        LOG.info(f"RESOURCE: NONE -- {job.task_id} blocked by {r.owner.task_id} (no inheritance)")
        return False

    def ToString(self):
        return "NONE"

class PIP(resource_policy):
    def request(self, job:task.task) -> bool:
        r = self._resource
        if r.owner is None:
            LOG.info(f"RESOURCE: PIP -- {job.taskName}-{job.instance} granted resource.")
            r.owner = job; return True
        else:
            r.waiters.append(job)
            LOG.info(f"RESOURCE: PIP -- {job.taskName}-{job.instance} denied resource - Priority = {job.effectivePriority}.")
            r.owner.effectivePriority= max(r.owner.effectivePriority, job.effectivePriority) # Promote resource holder to waiting tasks priority
            LOG.info(f"RESOURCE: PIP -- {r.owner.taskName}-{r.owner.instance} holds resource. Current task Base priority: {r.owner.basePriority}, new effective priority: {r.owner.effectivePriority}")
            return False

    def ToString(self):
        return "PIP"

class PCP(resource_policy):
    def request(self, job:task.task) -> bool:
        r= self._resource
        system_ceiling = r.ceiling if (r.owner is not None and r.owner is not job) else None
        level = -job.relativeDeadline #preemption level: same scale as the ceiling under EDF and RMS

        if (system_ceiling is None) or (level > system_ceiling): #if nothing claimed, or soething claimed, and exceeds ceilings
            r.owner = job   #... grant resource
            return True

        r.waiters.append(job)
        r.owner.effectivePriority = max(r.owner.effectivePriority, job.effectivePriority) #raise owners priority to whatever is waiting

        LOG.info(f"RESOURCE: PCP -- {job.task_id} blocked (level {level} <= system ceiling {system_ceiling})")
        return False

    def ToString(self):
        return "PCP"