### ATHENA — Independent Vehicle Test Report

| Test ID | Scenario | Input readings | Actual result |
|---|---|---|---|
| IT01 | Normal | Temperature 30; oil pressure 40; battery 13; coolant 80 | NORMAL |
| IT02 | Engine Overheating | Temperature 70; oil pressure 40; battery 13; coolant 80 | ENGINE OVERHEATING - CRITICAL |
| IT03 | Low Oil Pressure | Temperature 30; oil pressure 10; battery 13; coolant 80 | LOW OIL PRESSURE - CRITICAL |
| IT04 | Low Battery | Temperature 30; oil pressure 40; battery 10; coolant 80 | LOW BATTERY - WARNING |
| IT05 | Low Coolant | Temperature 30; oil pressure 40; battery 13; coolant 20 | LOW COOLANT - WARNING |
| IT06 | Multiple Faults | Temperature 70; oil pressure 40; battery 10; coolant 80 | ENGINE OVERHEATING - CRITICAL \| LOW BATTERY - WARNING |
| IT07 | Missing Sensor | Temperature missing; oil pressure 40; battery 13; coolant 80 | MISSING DATA |
| IT08 | Invalid String | Temperature “Hot”; oil pressure 40; battery 13; coolant 80 | INVALID DATA |
| IT09 | Invalid NaN | Temperature NaN; oil pressure 40; battery 13; coolant 80 | INVALID DATA |
