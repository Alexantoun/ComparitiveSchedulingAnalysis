import resource
from Tasks import task

class resource_policy:
    def __init__(self):
        self._resource = resource.resource(ceiling=0)

    def request(self, job:task.task) -> bool:
        """If resource free, assigns owner. returns true if granted, false if busy"""
        pass

    def release(self, job:task.task) -> list:
        """Release resource, returns objects that were blocked"""

class PIP(resource_policy):
    def request(self, job:task.task) -> bool:
        r = self._resource
        if r.owner is None:
            r.owner = job; return True
        else:
            r.waiters.append(job)
            print(f"RESOURCE: PIP -- {job.taskName}-{job.instance} denied resource.")
            r.owner.effectivePriority= max(r.owner.effectivePriority, job.effectivePriority) # Promote resource holder to waiting tasks priority
            print(f"RESOURCE: PIP -- {r.owner.taskName}-{r.owner.instance} holds resource. Current task Base priority: {r.owner.basePriority}, new effective priority: {r.owner.effectivePriority}")
            return False

    def release(self, job:task.task) -> list:
        r = self._resource
        if r.owner is not job:
            raise RuntimeError(f"{job.taskName}-{job.instance} released a resource it doesn't own "
                               f"(owner: {r.owner.taskName if r.owner else None})")

        job.effectivePriority = job.basePriority  # drop inherited priority
        woken = r.waiters
        r.waiters = []
        return woken
