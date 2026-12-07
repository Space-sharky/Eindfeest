"""Controller for communicating with an Arduino using PyVISA.

This module connects to an Arduino, sends output commands,
reads voltage measurements, and controls the LED.
"""

import time

import pyvisa

rm = pyvisa.ResourceManager("@py")

def list_resources():
    """Lists available resources.

    Returns:
        tuple: Available resource names.
    """
    ports = rm.list_resources()
    print(ports)
    return(ports)

class ArduinoVISADevice:
    """Control the Arduino.

    This class provides methods for identifying the Arduino,
    setting output levels, measuring voltages, and eventually switching
    off the LED.
    """

    def __init__(self, portname):
        """Connect to the Arduino using the specified port. We use this to also get the portname of the Arduino.

        Args:
            portname (str): VISA resource name of the Arduino.
        """
        self.device = rm.open_resource(
        portname, read_termination="\r\n", write_termination="\n")

        #This is to control the device outside of this class
        def device():
            device = rm.open_resource(
                    "ASRL4::INSTR", read_termination="\r\n", write_termination="\n")
            return(device)

    def get_identification(self):
        """Request and display the Arduino identification.

        Returns:
            str: Identification response from the Arduino.
        """
        identification = self.device.query("*IDN?")
        print(identification)
        return(identification)

    def set_output_value(self, level, verbose = True):
        """Set the Arduino output level.

        Args:
            level (int): Output level to send to the Arduino.
            verbose (bool): Whether to print output or not

        Returns:
            str: Response from the Arduino.
        """
        lightLEDup = self.device.query(f"OUT:CH0 {level}")
        if verbose:
            print(f"Input Voltage = {level * (1/310):.2f} V")
            print(f"Input Level = {level}")
            print("---------------------")
        return(lightLEDup)

    def get_output_value(self):
        """Ask the user for an output level and apply it."""
        level = input("What level should we put in? ")
        self.set_output_value(int(level))
        return()

    def get_input_value(self):
        """Measure and display the voltages on channels 1 and 2.

        The Arduino readings are converted to volts using
        the conversion factor of 1/310.

        Returns:
            tuple: Voltages of channels 1 and 2 in volts.
        """
        CH1 = float(self.device.query("MEAS:CH1?"))
        V_CH1 = float(CH1*(1/310)) #Voltage U1

        CH2 = float(self.device.query("MEAS:CH2?"))
        V_CH2 = float(CH2*(1/310)) #Voltage U1

        return(V_CH1, V_CH2)

    #Shuts the LED off after t seconds
    def shutLEDoff(self, t):
        """Switch off the LED after a specified delay.

        Args:
            t (float): Time in seconds before switching off the LED.

        Returns:
            str: Response from the Arduino."""
        time.sleep(t)
        shutLEDoff = self.device.query("OUT:CH0 0")
        print("Code finished.")
        return(shutLEDoff)