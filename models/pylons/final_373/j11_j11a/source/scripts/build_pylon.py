"""v3 build: J-11 / J-11A inner-wing pylon (W1S5 / W1S6): Su-27SK transition beam + BD3-USK-A-type holder. Geometry in /home/claude/models/v3/lib/holderpyl.py."""
import sys
sys.path.insert(0, '/home/claude/models/v3/lib')
import holderpyl as H
H.setup({'dir': '/home/claude/models/v3/j11', 'obj': 'ALM_PYL_J11_W', 'prefix': 'alm_pyl_j11_w', 'wing_contour': '/home/claude/models/v3/j11/wing_contour.json',
         'wing_clamp': 1.12, 'paint': [150, 160, 168], 'beam_bot': -0.270})
if __name__ == '__main__':
    H.main()
