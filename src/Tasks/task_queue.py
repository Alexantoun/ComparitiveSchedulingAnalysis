from Tasks import task
import csv
import math
import heapq
import itertools
class task_queue:
    """THIS IS NOT THE SCHEDULE, this class tracks the release time of tasks, and the task parameters"""
    def __init__(self, task_csv):
        # for each element in task_csv, create instance of task that fits into schedule
        rows_from_csv = csv.DictReader(task_csv, skipinitialspace=True)
        task_parameters = []
        task_periods = []

        for row in rows_from_csv:
            task_parameters.append(row)
            task_periods.append(int(task_parameters[-1]["period"]))

        self.hyperperiod = math.lcm(*task_periods)
        by_period = sorted(task_parameters, key=lambda row: int(row["period"]), reverse=True)
        priority_of = {row["name"]: rank for rank, row in enumerate(by_period, start=1)}

        task_queue = []
        self._counter = itertools.count()
        for task_parameter in task_parameters:
            for instance, release in enumerate(range(0, self.hyperperiod, int(task_parameter["period"]) ), start=1): #Create new instance of task using task_parameter -> place into _task_queue
                job = task.task(task_parameter, release, instance, priority_of[task_parameter["name"]])
                print(f"created task: {job.ToString()}")
                heapq.heappush(task_queue, (release, next(self._counter), job))

        self.task_queue = task_queue

    def release(self, current_time: int) -> list:
        """Pop and return every job that shold be released to schedule at time current_time"""
        released_jobs = []
        while self.task_queue and self.task_queue[0][0] <= current_time:
            _, _, job = heapq.heappop(self.task_queue)
            released_jobs.append(job)
            print(f"Releasing job: {job.ToString()}")

        return released_jobs

    @property
    def hyperperiod(self):
        return self._hyperperiod
    @hyperperiod.setter
    def hyperperiod(self, value):
        print(f"Hyperperiod of task set = {value}")
        self._hyperperiod = value

    @property
    def task_queue(self):
        return self._task_queue
    @task_queue.setter
    def task_queue(self, q):
        self._task_queue = q