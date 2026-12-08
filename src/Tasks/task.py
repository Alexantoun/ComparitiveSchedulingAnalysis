class task():
    def __init__(self, task_parameters: dict, arrival_time: int, instance: int):
        self.taskName = task_parameters["name"]
        self.criticalSectionTime = int(task_parameters["cs_time"])
        self.executionTime = int(task_parameters["wcet"])
        self.arrivalTime = arrival_time
        self.deadline = int(task_parameters["period"]) + arrival_time
        self.instance = instance
        self.remainingExecutionTime = self.executionTime
        self.criticalSectionStart = int(task_parameters["cs_start"])
        self.basePriority = None
        self.effectivePriority = None

    def tick(self) -> bool:
        if self.is_done:
            raise RuntimeError(f"Task{self.taskName}-{self.instance} ticked past completion")

        self.remainingExecutionTime -= 1
        return self.is_done

    def ToString(self) -> str:
        return f"TASK: {self.taskName}-{self.instance}, arrTime: {self.arrivalTime}, deadline: {self.deadline}, execTime: {self.executionTime}, csTime: {self.criticalSectionTime}, cs-start: {self.criticalSectionStart}, base_priority: {self.basePriority}, eff-priority: {self.effectivePriority}"

    @property
    def time_executed(self):
        """Units run so far"""
        return self.executionTime - self.remainingExecutionTime

    @property
    def has_critical_section(self):
        return self.criticalSectionTime > 0

    @property
    def at_critical_section_entry(self) -> bool:
        """Before tick, If the next unit is the first unit of the critical section - job must get the resource to continue"""
        return self.has_critical_section and (self.time_executed == self.criticalSectionStart)

    @property
    def at_critical_section_exit(self) -> bool:
        """after tick, if the task no longer needs resource - Resource should get released"""
        return self.has_critical_section and (self.time_executed == (self.criticalSectionStart + self.criticalSectionTime))

    @property
    def in_critical_section(self) -> bool:
        """returns task currently has resource AND has not yet completed critical section"""
        start = self.criticalSectionStart
        return self.has_critical_section and (start <= self.time_executed < start + self.criticalSectionTime)

    @property
    def is_done(self) -> bool:
        """Returns rermaining execution time == executed time"""
        return 0 == self.remainingExecutionTime

    @property
    def instance(self):
        return self._instance
    @instance.setter
    def instance(self, instance):
        self._instance = instance

    @property
    def taskName(self):
        return self._taskName
    @taskName.setter
    def taskName(self, name):
        self._taskName = name

    @property
    def executionTime(self):
        return self._executionTime
    @executionTime.setter
    def executionTime(self, execution_time):
        self._executionTime = execution_time

    @property
    def criticalSectionTime(self):
        return self._criticalSectionTime
    @criticalSectionTime.setter
    def criticalSectionTime(self, critical_section_time):
        self._criticalSectionTime = critical_section_time

    @property
    def deadline(self) -> int:
        return self._deadline
    @deadline.setter
    def deadline(self, deadline):
        self._deadline = deadline

    @property
    def arrivalTime(self):
        return self._arrivalTime
    @arrivalTime.setter
    def arrivalTime(self, arrival_time):
        self._arrivalTime = arrival_time

    @property
    def remainingExecutionTime(self):
        return self._remainingExecutionTime
    @remainingExecutionTime.setter
    def remainingExecutionTime(self, remaining_execution_time):
        self._remainingExecutionTime = remaining_execution_time

    @property
    def criticalSectionStart(self):
        return self._criticalSectionStart
    @criticalSectionStart.setter
    def criticalSectionStart(self, critical_section_start):
        if critical_section_start + self.criticalSectionTime > self.executionTime:
            raise ValueError(
                f"{self.taskName} invalid. critical section time: {self.criticalSectionTime}, critical section starts after {critical_section_start}, execution time: {self.executionTime}.")
        self._criticalSectionStart = critical_section_start

    @property
    def basePriority(self) -> int:
        return self._basePriority
    @basePriority.setter
    def basePriority(self, base_priority: int):
        self._basePriority = base_priority

    @property
    def effectivePriority(self) -> int:
        return self._effectivePriority
    @effectivePriority.setter
    def effectivePriority(self, effective_priority: int):
        self._effectivePriority = effective_priority

    @property
    def relativeDeadline(self) -> int:
        return self.deadline - self.arrivalTime    # == period (implicit deadlines)

    @property
    def task_id(self) -> str:
        return f"{self.taskName}-{self.instance}"