#! /usr/bin/python
from src.Simulation.simulator import Simulator, SCHEDULER_POLICIES_E, RESOURCE_POLICIES_E
FAST_ENTRY = False

def output_results(results: dict):
    print()
    for name, r in results.items():
        unbounded = sum(1 for inv in r["inversions"] if inv[1] == "unbounded")
        print(f"{name}:\n\tmissed={r['missed']}\n\tblocked-ticks={r['blocked_ticks']}  "
              f"\n\tinversions={len(r['inversions'])} (unbounded={unbounded})  "
              f"\n\tpreemptions={r['preemptions']}\n\tcontext_switches={r['context_switches']}\n\tUtilization: {r['utilization']}"
              f"\n\tTotal blocked time: {sum(r['blocked_ticks'].values())}")

if __name__ == '__main__':
    sim = Simulator()
    print(f"FAST_ENTRY: {FAST_ENTRY}")
    if(not FAST_ENTRY):
        while(True):
            try:
                entry = SCHEDULER_POLICIES_E(int(input('Choose Scheduler:\n\t1. RMS\n\t2. EDF\n')))
                sim.schedulerPolicy = entry
                break
            except ValueError:
                pass

        while(True):
            try:
                entry = RESOURCE_POLICIES_E(int(input("Choose Resource Access Policy:\n\t1. PIP\n\t2. PCP\n\t3. None\n")))
                sim.resourcePolicy = entry
                break
            except ValueError:
                pass

        try:
            output_results(sim.simulate())

        except ValueError as e:
            print(f"VALUE_ERROR: {e}")
    else:
        sim.schedulerPolicy = SCHEDULER_POLICIES_E(1)
        sim.resourcePolicy = RESOURCE_POLICIES_E(3)
        output_results(sim.simulate())


    print("Done")

