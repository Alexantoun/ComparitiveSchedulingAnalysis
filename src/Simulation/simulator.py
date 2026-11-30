import enum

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

    def simulate(self):
        if self.schedulerPolicy is None:
            raise ValueError('SchedulerPolicy must be set')
        if self.resourcePolicy is None:
            raise ValueError('ResourcePolicy must be set')

        print(f"Simulating with scheduler: {self.schedulerPolicy}, and resource: {self.resourcePolicy}")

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