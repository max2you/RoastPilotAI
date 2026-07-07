from drivers.simulation_driver import SimulationDriver


class MachineDriver:
    def __init__(self, mode: str = "simulation"):
        self.mode = mode

        if mode == "simulation":
            self.driver = SimulationDriver()
        else:
            raise ValueError(f"Unsupported driver mode: {mode}")

    def next(self, gas: float, fan: float):
        return self.driver.next(gas=gas, fan=fan)

    def reset(self):
        self.driver.reset()