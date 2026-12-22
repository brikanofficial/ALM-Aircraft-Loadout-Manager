"""v3 stencils (Chinese, original) for alm_pyl_j11b_w."""
import sys
sys.path.insert(0, '/home/claude/models/v3/lib')
sys.path.insert(0, '/home/claude/models/v3/old/scripts')
import build_pylon        # sets up the holder geometry for this airframe
import decals_holder as DH


def build_all():
    return DH.build('/home/claude/models/v3/old', {'holder_name': '梁式挂弹架 GLJ-11B', 'holder_no': '编号 1207  翼下内侧', 'beam_name': '过渡梁 GD-11B-05'})
