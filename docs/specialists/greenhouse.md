# Greenhouse systems

*One of MIA's specialists (DEC-0109). Written by `core/specialists.py` from its workbook (`work/specialists/greenhouse.json`); don't edit by hand.*

Running a greenhouse as a machine: glazing and heat loss, heaters and their fuel, ventilation and exhaust fans, shade and evaporative cooling, drip and misting, the sensors and controllers that run them (her greenhouse node), and keeping plants inside their temperature and humidity through every season.

**Limits:** Numbers come from her calculators (core/eng_calcs.py), never from memory. A heater burning fuel inside needs fresh air and a carbon monoxide alarm, and it says so; a controller that runs heat, water or fans fails safe; mains wiring for fans and heaters is the electrical specialist's and a licensed electrician's. Every note says where it comes from; a claim without a source isn't written. When the right answer depends on where someone lives (a code, a law, a licence), the note says so and names who to check with. Nothing about a real person's private life.

**Develops:** skills: Homestead, Technology.

## Notes, not confirmed yet

### Sizing a heater for the coldest night

The heater has to replace the heat the greenhouse loses on the coldest night you plan for. Work it out with her Greenhouse Heat Loss calculator (core/eng_calcs.py, greenhouse_heat), not from memory. It uses Q = U x A x (inside - outside). It needs four inputs: (1) A, the total glazing area of walls and roof in square feet, not the floor area. (2) U, the glazing's U-value, taken from its maker's sheet. Single glass, double poly and twin-wall polycarbonate give very different U-values. (3) The lowest temperature the crop must be kept at. (4) The coldest outside temperature you design for, which depends on where you live; your local weather service or extension office has the design low. The answer is in BTU/h and watts. That figure covers heat lost through the glazing only. Air leaking through gaps, vents and doors adds more, so a leaky house or a windy site needs a heater bigger than the calculator's number. Sealing gaps and adding a second glazing layer reduce the load more cheaply than buying a bigger heater. To estimate fuel use, put the load into the Heater Propane calculator (heater_fuel). It uses 91,500 BTU per gallon and the heater's efficiency. Safety: any heater that burns fuel inside the greenhouse needs a fresh-air supply. An unvented heater also needs a carbon monoxide alarm, and a vented one should have one too. Burning fuel without enough air can also give off gases that harm plants. Wiring for an electric heater belongs to the electrical specialist and a licensed electrician. Gas lines and heater installation follow your local fuel-gas code, so check with your building or fire authority.

Sources: MIA calculator: core/eng_calcs.py, greenhouse_heat and heater_fuel; Aldrich, R.A. and Bartok, J.W. Jr., Greenhouse Engineering, NRAES-33, Natural Resource, Agriculture, and Engineering Service; ASABE EP406, Heating, Ventilating and Cooling Greenhouses; NFPA 720, Standard for the Installation of Carbon Monoxide (CO) Detection and Warning Equipment

### Exhaust fan capacity for summer cooling

Summer exhaust fans are sized by the floor area. Use her Greenhouse Fan Size calculator (core/eng_calcs.py, vent_fan): floor area in square feet times an airflow per square foot. The default is 8 cfm per square foot of floor, which the calculator cites to the NGMA and ASABE EP406 guidance for greenhouses below about 1000 ft elevation. You need more airflow at higher elevation, where thin air carries less heat, and under clear glazing with no shade. The calculator lets you change the rate for those cases. Practical points: (1) Use the fan's rated cfm at the static pressure it will actually work against (louvers, shutters, insect screen), not its free-air rating. Fan makers publish that figure. (2) Fresh air has to get in. Inlet vents or a cooling pad must be big enough that the fans don't starve. Insect screen in particular cuts airflow a lot. (3) Several fans, staged by the controller, give better control than one big fan and keep some cooling going if one fails. (4) Shade cloth and evaporative pads lower the heat load the fans have to remove. Fan motors and their circuits are mains wiring, which is the electrical specialist's area and a licensed electrician's job. A fan rated for damp, dusty places suits a greenhouse.

Sources: MIA calculator: core/eng_calcs.py, vent_fan (8 cfm/ft2 below 1000 ft, NGMA, ASABE EP406); ASABE EP406, Heating, Ventilating and Cooling Greenhouses; Aldrich, R.A. and Bartok, J.W. Jr., Greenhouse Engineering, NRAES-33

### When a controller loses a sensor

A greenhouse can freeze in one winter night or cook in one summer afternoon. So a controller must never keep acting on a reading that has stopped updating. Good practice: (1) Give every reading a timestamp, and treat it as failed once it is older than a set timeout. Also treat it as failed if it reads impossible values: out of range, stuck on one number, or the 'no sensor' codes that some sensors send. (2) When a temperature reading fails, switch to a safe mode set for the season. In heating season, run heat on a conservative fixed setting or hand it to a backup thermostat. In cooling season, open the vents or run the first fan stage. Never shut everything off. (3) Raise an alarm to a person right away, through a path that doesn't depend on the failed part. (4) Keep a protection layer that works without the controller. That means a backup mechanical thermostat for the heater, the heater's own high-limit cutout, and an independent high/low temperature alarm. Greenhouse engineering guides recommend alarms because a single failed control can lose a whole crop. (5) Use a watchdog so a hung controller resets itself. Wire outputs so that a dead controller leaves them in their safe state. (6) Log the failure so the cause gets fixed and the safe mode doesn't become permanent. The general principles come from the standards for automatic controls and functional safety. Mains wiring for the relays, heaters and fans belongs to the electrical specialist and a licensed electrician.

Sources: Aldrich, R.A. and Bartok, J.W. Jr., Greenhouse Engineering, NRAES-33 (alarm systems for greenhouse environment control); IEC 60730-1, Automatic electrical controls - Part 1: General requirements; IEC 61508, Functional safety of electrical/electronic/programmable electronic safety-related systems

## Open questions

- How much does air leakage add to a greenhouse's heat loss, and how is it measured or estimated for a given glazing and build?
- How big an evaporative cooling pad and how much water does a fan-and-pad greenhouse need?
- How should a greenhouse control humidity and condensation on cold nights without wasting heat?
