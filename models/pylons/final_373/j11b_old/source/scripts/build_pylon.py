"""v3 build: J-11B / J-11BH inner-wing pylon (W1S5 / W1S6): transition beam + BD3-USK-type holder. Geometry in /home/claude/models/v3/lib/holderpyl.py."""
import sys
sys.path.insert(0, '/home/claude/models/v3/lib')
import holderpyl as H
H.setup({'dir': '/home/claude/models/v3/old', 'obj': 'ALM_PYL_J11B_W', 'prefix': 'alm_pyl_j11b_w', 'wing_contour': '/home/claude/models/v3/old/wing_contour.json',
         'wing_clamp': 0.93, 'paint': [150, 156, 160]})
if __name__ == '__main__':
    H.main()
