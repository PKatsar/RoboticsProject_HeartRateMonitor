# RoboticsProject\_HeartRateMonitor

&#x20;



**Overview**



This project involves the development of a portable, low-cost heart rate monitoring device that combines embedded systems, IoT connectivity, and real-time signal processing.



The system continuously measures heart rate, detects abnormal readings, and generates local and remote alerts through a mobile application.



**Key Features**



Real-Time Monitoring: Continuous heart rate measurement in BPM.

Abnormality Detection: Alerts for heart rates below 60 BPM or above 100 BPM.

Sound Detection: Identification of unusually high sound levels.

Automated Alerts: Buzzer activation and mobile notifications.

IoT Connectivity: Remote monitoring through the Blynk platform.

Portability: Rechargeable LiPo battery.

Data Storage: EEPROM with basic XOR-based data obfuscation.



**Hardware and Technologies**



* **Hardware Components:**



Raspberry Pi Pico W microcontroller

KY-039 pulse sensor

MAX9814 microphone module

OLED display and passive buzzer

AT24C256 EEPROM

3.7V LiPo battery



* **Software and Technologies:**



MicroPython

Thonny IDE

Blynk IoT Platform

HTTP communication

SPI, I2C, and GPIO interfaces

System Operation



The pulse sensor measures heart rate, while the microphone monitors sound levels.

The microcontroller processes incoming signals and evaluates predefined thresholds.

Abnormal readings activate the buzzer and trigger mobile notifications.

Measurements are displayed on the OLED screen and transmitted to Blynk Cloud.

Selected data is stored locally in EEPROM.



**Testing and Results**



The prototype was evaluated for measurement capability, alert functionality, and communication stability.



**Key Results:**



Detected heart rate range: 0–132 BPM

Reliable measurement ranges: 36–60 BPM and 108–120 BPM

Successful real-time data transmission.

Reliable activation of local and remote alerts.

No false alarms observed during normal-condition testing.

Stable operation without reported system crashes.



**Key Engineering Achievements:**



Developed a complete embedded IoT monitoring prototype.

Integrated multiple sensors and hardware communication interfaces.

Implemented real-time signal processing and threshold-based detection.

Established cloud connectivity for remote monitoring.

Incorporated local data storage and basic data protection.



**Potential Applications:**



Remote patient monitoring

Elderly care systems

Wearable biomedical devices

Healthcare early warning systems



**Conclusion**



This project demonstrates the integration of biomedical sensors, embedded programming, and IoT technologies to develop a portable heart rate monitoring system.



The prototype successfully combined real-time physiological monitoring, automated alerts, and wireless data transmission, highlighting the potential of IoT-based solutions in healthcare technology.



**Disclaimer**



This project is intended for educational and research purposes only and is not suitable for clinical use.

