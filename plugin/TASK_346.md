# TASK 3.4.6: station row in two rows, full-size side slots, one outline per multi-station pylon

Base: 3.4.5, INSTALLED. 3.4.5 = your 3.4.4 plus a small change I made: Sheet.Conflict gained DistanceM and
`Blocks => Enforce && (Kind != "clearance" || DistanceM <= 0.0005)`; Picking.Clears and MirrorTests use c.Blocks;
Editor.Notes shows non-blocking tight fits; tests/TouchTests.cs (174 tests pass). Keep it.
Build plugin 3.4.6 and test. Do NOT install (I will).
Approved mock (user): /mnt/user-data/outputs/artifacts/f4750ecf/project/F18CloseUp.dc.html (also F18SideSlots.dc.html) -
see renderVals(): the placement code after "two rows of full-size squares" and the outline path.

1. Top row: main stations 42x38 at a 47 px pitch, centred; row width = columns x 47.
2. Second row (4 px below): side slots FULL SIZE 42x38, same content as mains (32 px icon, station id top-left,
   "xN" plate, blocked hatch). Each group's slots go into a contiguous span of free columns of the main grid that
   includes the pylon's own column; slot order left-to-right as in the layout. Place groups per side from the wingtip
   inward: left groups left-to-right preferring the leftmost (outboard) span, right groups right-to-left preferring the
   rightmost span, centre groups centred. Expected: F/A-18E L6{L7,L5} cols 1-2, L3{L4,L2} 3-4, R3{R2,R4} 6-7,
   R6{R5,R7} 8-9; F-14A C1{C2} under C1 (I), L2{L3,L1} under L4+L2 (L, foot left), R2 the mirror.
3. One outline per group: a single path around the pylon square and its span = I / L / upside-down T shapes, 1 px
   #6A6D72; when the pylon or one of its slots is selected the outline is lighter (#C9CBCF) with a faint fill.
   Single stations have no outline. Squares never overlap.
4. Groups with no free span (e.g. Tornado IDS, MH-60R: 3-5 slots): put the remaining slots in a third row under the
   span with the same rules, outline extended. List every aircraft that needs a third row.
5. Row height follows the rows used; the close-up keeps its minimum height; at the minimum window (540x340) a row
   wider than the window scrolls sideways instead of shrinking.
6. Tests: the expected placements above, mirror symmetry of placements on every sheet whose layout is symmetric, no
   overlaps on all 433 sheets, third-row list. Version 3.4.6, changelog line, TESTPLAN. Report sha256 and install steps.
