#! /usr/bin/python
from src.Simulation import *
from src.Simulation.simulator import Simulator, SCHEDULER_POLICIES_E, RESOURCE_POLICIES_E
FAST_ENTRY = True

if __name__ == '__main__':
    sim = Simulator()
    print(f"FAST_ENTRY: {FAST_ENTRY}")
    if(not FAST_ENTRY):
        while(True):
            try:
                entry = SCHEDULER_POLICIES_E(int(input('Choose Scheduler:\n\t0. Best Effort\n\t1. RMS\n\t2. EDF\n')))
                sim.schedulerPolicy = entry
                break
            except ValueError:
                pass

        while(True):
            try:
                entry = RESOURCE_POLICIES_E(int(input("Choose Resource Access Policy:\n\t0. PCP\n\t1. PIP\n\t2. None\n")))
                sim.resourcePolicy = entry
                break
            except ValueError:
                pass

        try:
            sim.simulate()
        except ValueError as e:
            print(f"VALUE_ERROR: {e}")
    else:
        sim.schedulerPolicy = SCHEDULER_POLICIES_E(0)
        sim.resourcePolicy = RESOURCE_POLICIES_E(0)
        sim.simulate()
    print("Done")

