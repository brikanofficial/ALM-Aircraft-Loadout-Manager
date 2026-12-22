# Layout V2 migration

Built with: `python3 -m famref.migrate_layout build`

Each file holds one workbook's updates, in the order they are sent. The first update of each file uses the base revision in its name; update k uses base + k - 1. The master list gets no edit.

## 01 Air-to-air missiles

- File: `01.base28.json`: 15 updates, 206 edits, base revision 28, expected final revision 43
- Pages changed: 42
- Gap pairs inserted: 76
- Glossary rows: 43 before, 54 after
- Groups in order (4): IR homing; Semi-active radar; Active radar; Laser
- Families under several guidance types (7): AIM-9 (IR homing, Semi-active radar); R-23 (IR homing, Semi-active radar); R-24 (IR homing, Semi-active radar); R-27 (IR homing, Semi-active radar); R-3 (IR homing, Semi-active radar); R-40 (IR homing, Semi-active radar); R-98 (IR homing, Semi-active radar)

## 02 Air-to-surface missiles

- File: `02.base30.json`: 19 updates, 306 edits, base revision 30, expected final revision 49
- Pages changed: 72
- Gap pairs inserted: 86
- Glossary rows: 73 before, 99 after
- Groups in order (9): Unguided / none; Radio command; Wire guided; IR homing; Semi-active radar; Active radar; Anti-radiation; Laser; TV
- Families under several guidance types (14): AGM-114 (Active radar, Laser); AGM-65 (IR homing, Laser, TV); AGM-88 (Active radar, Anti-radiation); AKF-98 (Unguided / none, Anti-radiation); GBU-31 (Unguided / none, IR homing); K-10 (Unguided / none, Active radar); KD-63 (IR homing, Active radar, TV); KD-88 (IR homing, TV); KEPD-350 (Unguided / none, IR homing); Kh-22 (Unguided / none, Active radar, Anti-radiation); Kh-25 (Anti-radiation, Laser); Kh-29 (Laser, TV); Kh-31 (Active radar, Anti-radiation); Kh-58 (Active radar, Anti-radiation)

## 03 Bombs

- File: `03.base25.json`: 9 updates, 211 edits, base revision 25, expected final revision 34
- Pages changed: 64
- Gap pairs inserted: 15
- Glossary rows: 65 before, 70 after
- Groups in order (5): Unguided / none; Satellite/inertial (GNSS + INS); IR homing; Laser; TV
- Families under several guidance types (0): none

## 04 Rockets

- File: `04.base8.json`: 3 updates, 63 edits, base revision 8, expected final revision 11
- Pages changed: 19
- Gap pairs inserted: 2
- Glossary rows: 20 before, 21 after
- Groups in order (1): Unguided / none
- Families under several guidance types (0): none

## 05 Torpedoes

- File: `05.base13.json`: 5 updates, 92 edits, base revision 13, expected final revision 18
- Pages changed: 23
- Gap pairs inserted: 19
- Glossary rows: 24 before, 28 after
- Groups in order (4): Unguided / none; Active sonar homing; Passive sonar homing; Active/passive sonar homing
- Families under several guidance types (0): none

## 06 ASW missiles, rockets, charges

- File: `06.base4.json`: 1 updates, 22 edits, base revision 4, expected final revision 5
- Pages changed: 6
- Gap pairs inserted: 0
- Glossary rows: 7 before, 9 after
- Groups in order (2): Unguided / none; Active sonar homing
- Families under several guidance types (0): none

## 07 Sonobuoys

- File: `07.base13.json`: 11 updates, 205 edits, base revision 13, expected final revision 24
- Pages changed: 52
- Gap pairs inserted: 45
- Glossary rows: 53 before, 65 after
- Groups in order (12): Active; Active (command-activated); Active directional; Active range-only; Active/passive; Multistatic; Passive; Passive directional; Passive directional (DIFAR); Passive omni; Passive omni (LOFAR); Passive vertical line array
- Families under several guidance types (0): none

## 08 Pods and racks

- File: `08.base25.json`: 10 updates, 265 edits, base revision 25, expected final revision 35
- Pages changed: 82
- Gap pairs inserted: 15
- Glossary rows: 83 before, 86 after
- Groups in order (2): Unguided / none; Satellite/inertial (GNSS + INS)
- Families under several guidance types (1): MER (China) (Satellite/inertial (GNSS + INS), Unguided / none)

## 09 Countermeasures

- File: `09.base6.json`: 1 updates, 13 edits, base revision 6, expected final revision 7
- Pages changed: 3
- Gap pairs inserted: 0
- Glossary rows: 4 before, 5 after
- Groups in order (1): Unguided / none
- Families under several guidance types (0): none

## 10 Other

- File: `10.base5.json`: 1 updates, 19 edits, base revision 5, expected final revision 6
- Pages changed: 5
- Gap pairs inserted: 0
- Glossary rows: 6 before, 7 after
- Groups in order (1): Unguided / none
- Families under several guidance types (0): none

Total: 10 files, 75 updates, 1402 edits.
