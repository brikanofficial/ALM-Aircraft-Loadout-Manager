import unittest

from alm2 import ini as I


class IniTests(unittest.TestCase):
    def test_comments_are_cut_and_kept(self):
        d = I.parse_text("[A]\nStation1=-0.05,0,0.01   //Left wing outer\n#Station2=1,2,3\nK=v ; c\nL=w # d\n")
        self.assertEqual(d.get("A", "Station1"), "-0.05,0,0.01")
        self.assertEqual(d.comment("A", "Station1"), "Left wing outer")
        self.assertFalse(d.has("A", "Station2"))
        self.assertEqual((d.get("A", "K"), d.get("A", "L")), ("v", "w"))

    def test_first_key_wins(self):
        d = I.parse_text("[A]\nStation1=first|G\nStation1=second\n")
        self.assertEqual(d.get("A", "Station1"), "first|G")

    def test_repeated_section_is_ignored(self):
        d = I.parse_text("[A]\nx=1\n[B]\ny=2\n[A]\nx=9\nz=3\n")
        self.assertEqual(d.get("A", "x"), "1")
        self.assertFalse(d.has("A", "z"))

    def test_divider_closes_section(self):
        d = I.parse_text("[A]\nx=1\n[---------- Loadouts ----------]\ny=2\n[B]\nz=3\n")
        self.assertFalse(d.has("A", "y"))
        self.assertEqual(d.sections(), ["A", "B"])

    def test_case_insensitive_lookup_and_header_suffix(self):
        d = I.parse_text("[WeaponSystem1] #Hardpoint\nType=Hardpoint\n")
        self.assertEqual(d.get("weaponsystem1", "TYPE"), "Hardpoint")

    def test_value_with_equals(self):
        d = I.parse_text("[A]\nk = a = b\n")
        self.assertEqual(d.get("A", "k"), "a=b")

    def test_merge_across_files_first_wins(self):
        d = I.Ini()
        I.parse_into(d, "[A]\nx=patch\n".splitlines())
        I.parse_into(d, "[A]\nx=base\ny=base\n".splitlines())
        self.assertEqual((d.get("A", "x"), d.get("A", "y")), ("patch", "base"))

    def test_repeat_block(self):
        d = I.parse_text("#!repeat n=1-3 side=L|R\n[Thing{n}]\nKey=V{side}\n#!end\n")
        self.assertEqual(d.sections(), ["Thing1", "Thing2", "Thing3"])
        self.assertEqual([d.get("Thing%d" % i, "Key") for i in (1, 2, 3)], ["VL", "VR", "VR"])

    def test_header_directives(self):
        h = I.read_header("#!extend aircraft\\a.ini, aircraft/b.ini\n#!copy aircraft/c.ini\n[S]\n#!prepend x.ini\n#!alias v/y.ini\n".splitlines())
        self.assertEqual(h["extend"], ["aircraft/a.ini", "aircraft/b.ini"])
        self.assertEqual(h["copy"], ["aircraft/c.ini"])
        self.assertEqual(h["prepend"], [])            # after the first section: ignored
        self.assertEqual(h["alias"], ["v/y.ini"])     # alias is read on any line

    def test_vectors(self):
        self.assertEqual(I.to_vec3("1, 2,3"), (1.0, 2.0, 3.0))
        self.assertIsNone(I.to_vec3("1,2"))
        self.assertEqual(I.to_vec3_list("0,0,0|1,2|4,5,6"), [(0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (4.0, 5.0, 6.0)])
        self.assertEqual(I.to_vec3_list(""), [])

    def test_typed_reads(self):
        d = I.parse_text("[A]\nn=12\nf=1.5\nbad=1.5\nt=True\nu=maybe\n")
        self.assertEqual(d.get_int("A", "n"), 12)
        self.assertEqual(d.get_int("A", "bad", 0), 0)       # int parse failure -> default (container Mass rule)
        self.assertTrue(d.get_bool("A", "t"))
        self.assertTrue(d.get_bool("A", "u", True))


if __name__ == "__main__":
    unittest.main()
