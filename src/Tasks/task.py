class task():
    def __init__(self, name, period, execution_time, critical_section_time):
        self.taskName = name
        self.criticalSectionTime = critical_section_time
        self.executionTime = execution_time
        self.period = period

        print(f"Created task {self.taskName}: Period = {self.period}, exec-time = {self.executionTime}, critical-section-time = {self.criticalSectionTime}")

    @property
    def taskName(self):
        return self._taskName

    @property
    def executionTime(self):
        return self._executionTime

    @property
    def criticalSectionTime(self):
        return self._criticalSectionTime

    @property
    def period(self):
        return self._period

    @executionTime.setter
    def executionTime(self, execution_time):
        self._executionTime = execution_time

    @criticalSectionTime.setter
    def criticalSectionTime(self, critical_section_time):
        self._criticalSectionTime = critical_section_time

    @period.setter
    def period(self, period):
        self._period = period

    @taskName.setter
    def taskName(self, name):
        self._taskName = name