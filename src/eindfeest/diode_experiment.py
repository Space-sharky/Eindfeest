"""Model for measuring the current-voltage characteristic of a LED lamp in an Arduino.

This module communicates with the Arduino through the
ArduinoVISADevice controller and calculates the average
voltage, current, and measurement uncertainties.
"""

#import warnings

import numpy as np

from eindfeest.arduino_device import ArduinoVISADevice, list_resources

#I want to do the warnings one at some point but I have to figure out how that works.

class DiodeExperiment:
    """Perform diode measurements using an Arduino device."""
    def __init__(self, port):
        """Initialize the experiment and connect to the Arduino.

    Args:
        port (str): Resource name of the Arduino.
    """
        self.device1 = ArduinoVISADevice('ASRL5::INSTR')
        self.device = self.device1.device

    def get_identification(self):
        """Get the identification of the connected Arduino."""
        return self.device1.get_identification()

    def scan(self, start, stop):
        """Measure voltage and current of LED lamp in Arduino.
        We scan the specified range of output levels and take multiple measurements at each level using the turtle method. The averages and uncertainties are then calculated.

        Args:
            start (int): First ADC level to measure.
            stop (int): Last ADC level to measure.
        Returns:
            tuple: Average voltages, average currents, voltage uncertainties, current uncertainties.
        """

        try:
            levels = list(range(start, stop))
            if levels[-1] != stop:
                levels.append(stop)

            for l in levels:
                self.device1.set_output_value(l, verbose=False)

                # for i in range(repetitions):
                #     #V_CH0 = float(l*(1/310)) #Input voltage

                #     V_CH1, V_CH2 = self.device1.get_input_value()

                #     V_LED = float(V_CH1 - V_CH2) #Voltage over LED
                #     voltage_list.append(V_LED)
                    
                #     I = (V_CH2/220)*1000 #Convert to mA
                #     current_list.append(I)
        finally:
            self.device1.shutLEDoff(10000)

        #Next is getting the average of each three measurements and calculating their uncertainties

        # #We group measurements in sets, how many sets depends on how often you repeated the measurements.
        # V = np.array(voltage_list).reshape(-1, repetitions)
        # I = np.array(current_list).reshape(-1, repetitions)

        # V_avg = np.mean(V, axis = 1)
        # I_avg = np.mean(I, axis = 1)

        # if repetitions > 1:
        #     V_err = np.std(V, axis=1, ddof=1) / np.sqrt(repetitions)
        #     I_err = np.std(I, axis=1, ddof=1) / np.sqrt(repetitions)
        # else:
        #     V_err = [""] * len(V_avg)
        #     I_err = [""] * len(I_avg) #No standard error to estimate for one measurement

        # return(V_avg, I_avg, V_err, I_err)



