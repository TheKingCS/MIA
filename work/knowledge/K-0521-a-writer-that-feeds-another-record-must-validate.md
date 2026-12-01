---
id: K-0521
kind: lesson
title: A writer that feeds another record must validate what it writes there, not just what it was told
status: confirmed
by: claude
created: 2026-12-01T23:23:26+00:00
concerns: core/fuel_log.py, core/assistant_turn.py
from: file:core/fuel_log.py, review:2026-12-01-fuel-log
---
Built core/fuel_log.py (2026-12-01): a fill-up said once keeps the gallons on the vehicle Fuel meter, the odometer on its mileage tasks (so the oil change can come due) and the money as a Transportation expense tagged to it; what is my gas mileage? from the fills. A fresh review found the first version would have logged rain, honey or the boat gallons on the truck, read a street number or 300 miles since last fill as the odometer, and a reading lower than the last one makes a mileage task never come due again (_latest_reading_value takes the newest by time). Fixed: a fill-up needs filled up or a fuel word; the odometer needs miles/k/odometer beside it and must be above the last known and within 2000 miles; vehicle names match by whole words, best score wins; a tank counts every gallon since the last odometer, in odometer order, 3 to 100 mpg only; the same fill-up the same day is kept once. _spent_reply hands gas bought by the gallon to the fuel log so the miles are not lost.
