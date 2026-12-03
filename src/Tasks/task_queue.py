import csv
from Tasks import task

class task_queue:
    def __init__(self, task_csv):
        # for each element in task_csv, create instance of task that fits into schedule
        tasks_from_csv = csv.reader(task_csv)
        tasks_to_queue = []
        for task_definition in tasks_from_csv:
            tasks_to_queue.append(task.task(task_definition[0], task_definition[1], task_definition[2], task_definition[3]))

        print(tasks_to_queue)
