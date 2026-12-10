---
id: K-0571
kind: implementation
title: Salvage builds S3: a junkyard windmill judged in numbers
status: confirmed
by: claude
created: 2026-12-10T04:29:48+00:00
concerns: core/wind_sums.py, core/improvise.py, core/salvage_parts.py
from: commit:28e17ba8, dec:DEC-0310
---
rig_wind (core/improvise.py) reads his words for the average wind, rotor size, battery volts and the run to the battery, says the wind safety stops first (tilt-up tower never climbed, brake and dump load before it goes up, balanced blades, furling), then works the physics in core/wind_sums.py: P = 1/2 rho A v^3 Cp with Cp 0.25 for a homemade rotor, tip-speed ratio 5, cut-in rpm = (charge volts + 0.7 diode) / volts per rpm, the step-up to start at 10 mph, a month's kWh using a Rayleigh gust factor 1.9 and only half reaching the battery, and the AWG wire for 3% drop. What went wrong: the first month figure was about double a homemade turbine's real output until the system share was added; and 'how much does a wind turbine make?' was caught by the build route because 'make' is a rigging word, so 'how much ... make' is excluded in both the route and NOT_RIGGING.
