from Tasks import task
from Simulation.sim_log import LOG

class schedulingPolicy:
    def assign_task_priorities(self, list):
        pass
    def key(self, job: task.task):
        return job.effectivePriority

class RMS(schedulingPolicy):
    def __init__(self):
        LOG.info("RMS Scheduling selected")
    def assign_task_priorities(self, jobs: list):
        for job in jobs:
            job.basePriority = job.effectivePriority = -job.relativeDeadline

class EDF(schedulingPolicy):
    def __init__(self):
        LOG.info("EDF Scheduling selected")
    def assign_task_priorities(self, jobs: list):
        for job in jobs:
            #earlier deadline means larger priority
            job.basePriority = job.effectivePriority = - job.deadline