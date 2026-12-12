# Embedded systems

*One of MIA's specialists (DEC-0109). Written by `core/specialists.py` from its workbook (`work/specialists/embedded.json`); don't edit by hand.*

Small computers in real things: microcontrollers (ESP32, Arduino, Raspberry Pi Pico), sensors and actuators, I2C, SPI and serial, power budgets and batteries, regulators and level shifting, reading a datasheet, firmware structure, and getting a device to talk to MIA.

**Limits:** Numbers come from her calculators (core/eng_calcs.py), never from memory. Mains voltage, lithium batteries and anything worn on the body are named as dangerous, with the safe way, and say a qualified person must check the design. Every note says where it comes from; a claim without a source isn't written. When the right answer depends on where someone lives (a code, a law, a licence), the note says so and names who to check with. Nothing about a real person's private life.

**Develops:** skills: Technology, Maker.

## Notes, not confirmed yet

### Working out a battery-powered sensor's life

Most small sensors sleep most of the time and wake briefly to measure and send, so you need the average current, not the peak. 1) From the microcontroller's and sensor's datasheets, find the current awake (measuring plus radio) and the current asleep. Count every part that stays powered while the chip sleeps: regulator quiescent current, an always-on LED, voltage dividers, sensor standby. These often use more than the chip itself. 2) Time one wake cycle (awake time) and the gap between wakes (period). 3) Average current = (awake current x awake time + sleep current x the rest of the period) / period. 4) Life = usable capacity / average current. Use the capacity the battery's datasheet gives at a discharge rate like yours, and keep a margin, because cold, age, self-discharge and the cut-off voltage all reduce it. MIA's 'Battery Life With Sleep' calculator (battery_life) does this arithmetic; use it rather than working it out from memory. Best check: measure the real currents with a meter or a current-profiling tool, because sleep currents often differ from the datasheet when a pin or peripheral is left on. Safety: lithium cells (Li-ion, LiPo) can catch fire if shorted, over-charged, over-discharged or punctured. Use cells with a protection circuit and a proper charger IC, never charge them unattended or below freezing, and have a qualified person check any design that charges lithium or is worn on the body.

Sources: Paul Horowitz and Winfield Hill, The Art of Electronics, 3rd ed. (Cambridge University Press, 2015), ch. 14 'Computers, controllers, and data links' and the material on low-power design; Espressif Systems, ESP32 Series Datasheet, 'Power Consumption by Power Modes' table (deep-sleep vs active current); MIA calculator core/eng_calcs.py: battery_life

### Linear or switching regulator

A linear regulator (including an LDO) drops the extra voltage as heat. The heat in watts is (input volts - output volts) x load current, so its efficiency is about output volts / input volts. Pick linear when the drop is small or the current is low: it's cheap, quiet (no switching noise, good for analog sensors and ADCs) and needs only a couple of capacitors. Check that its dropout voltage leaves room at your lowest input voltage (for example a nearly flat battery), and that its quiescent current is low if the device runs from a battery. A switching regulator (buck to step down, boost to step up, buck-boost for either) stores energy in an inductor and is often 80-95% efficient, so it suits big voltage drops, higher currents and battery life. Its costs are switching noise, more parts and careful layout. Rule of thumb: work out the linear regulator's heat with MIA's 'Linear Regulator Heat' calculator (regulator_heat). If the temperature is too high for its package, or the wasted power cuts battery life noticeably, use a switcher. For a switcher, 'Converter Input Current' (boost_current) gives what it draws from the supply. A common mix is a switcher followed by a small LDO for a quiet analog rail. Safety: power your project from a certified, listed mains adapter. Don't build or open the mains side yourself; anything wired to mains must follow local electrical rules, so check with a licensed electrician or your local inspector.

Sources: Paul Horowitz and Winfield Hill, The Art of Electronics, 3rd ed. (Cambridge University Press, 2015), ch. 9 'Voltage regulation and power conversion'; Texas Instruments, Bang S. Lee, 'Understanding the Terms and Definitions of LDO Voltage Regulators', application report SLVA079; MIA calculators core/eng_calcs.py: regulator_heat, boost_current

### Connecting a 5 V sensor to a 3.3 V microcontroller

First check the microcontroller datasheet's absolute maximum rating for an input pin. Most 3.3 V parts (ESP32, Pico/RP2040) are not 5 V tolerant, so a 5 V signal into a pin can damage it over time or at once. Then check the sensor: many '5 V' modules also run at 3.3 V (read the datasheet's supply range). Powering the sensor from 3.3 V removes the problem. If not: 1) One-way signal, sensor to MCU (a sensor output, UART TX): a resistor voltage divider brings 5 V down to about 3.3 V. Work out the values with MIA's 'Voltage Divider' calculator (voltage_divider) and keep them in the kilohm range so fast edges still pass. For analog outputs, the divider also scales the reading. 2) One-way, MCU to 5 V part: a 3.3 V high is often enough. Check the 5 V part's minimum input-high voltage (VIH) in its datasheet, and use a buffer such as a 74HCT gate if it isn't. 3) Two-way open-drain buses (I2C): use the MOSFET level shifter from NXP's AN10441 (a BSS138-style N-MOSFET with pull-ups to each voltage on each line) or a dedicated I2C translator. Never pull I2C up to 5 V on the MCU side. 4) Fast push-pull lines (SPI): use a direction-fixed translator such as a 74LVC245 or a TXB/TXS-family part, chosen by the speed and drive type. Always connect the grounds together. A long run in a noisy place (like a car) needs filtering or isolation instead. Mains-powered sensors need isolation, and a qualified person must check them.

Sources: NXP Semiconductors, AN10441 'Level shifting techniques in I2C-bus design'; NXP Semiconductors, UM10204 'I2C-bus specification and user manual'; Texas Instruments, SCEA035 'Selecting the Right Level-Translation Solution'; Raspberry Pi Ltd, RP2040 Datasheet, electrical specifications (IO voltage ratings); Reference library: Electronics Q&A, 'Isolated power supply for measurement'

## Open questions

- How do you pick the pull-up resistor values for an I2C bus of a given length and number of devices?
- How should a sensor device send its readings to MIA over the home network (MQTT, HTTP or serial), and how do you secure it?
- How do you read an ADC accurately: reference voltage, resolution, noise and averaging?
