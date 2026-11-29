import enum

class SCHEDULER_POLICIES_E(enum.Enum):
    BEST_EFFORT = 0
    RMS = 1
    EDF = 2

class RESOURCE_POLICIES_E(enum.Enum):
    PCP = 0
    PIP = 1
    NIL = 2

class simulator:
    def __init__(self, schedulerPolicy:SCHEDULER_POLICIES_E, resourcePolicy: RESOURCE_POLICIES_E):
