from Tasks import task

class resource:
    def __init__(self, name="Port", ceiling=None):
        self.name = name
        self.ceiling = ceiling # For PCP ONLY. Highest priority of any user computed from task set.
        self.waiters = [] #Maybe redundant? tasks waiting for resource
        self.owner = None #task currently holding it

    @property
    def name(self):
        return self._name
    @name.setter
    def name(self, value:str):
        self._name = value

    @property
    def ceiling(self) -> int:
        return self._ceiling
    @ceiling.setter
    def ceiling(self, value:int):
        self._ceiling = value

    @property
    def waiters(self)-> list:
        return self._waiters
    @waiters.setter
    def waiters(self, value:list):
        self._waiters = value

    @property
    def owner(self) -> task.task:
        return self._owner
    @owner.setter
    def owner(self, value:task.task):
        self._owner = value
