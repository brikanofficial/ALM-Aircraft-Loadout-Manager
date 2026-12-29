using Alm.Core;
using Xunit;

namespace Alm.Tests
{
    public class IniTextTests
    {
        const string Key = "UnrestrictedMissionDate";

        [Fact] public void Only_the_line_of_the_key_changes()
        {
            string t = "; note: UnrestrictedMissionDate=false\r\nEnforceNations=true\r\n  unrestrictedmissiondate = false \r\n; end\r\nWeaponsOfEveryOperator=false\r\n";
            Assert.Equal("; note: UnrestrictedMissionDate=false\r\nEnforceNations=true\r\nUnrestrictedMissionDate=true\r\n; end\r\nWeaponsOfEveryOperator=false\r\n", IniText.Set(t, Key, true));
            Assert.Equal("A=1\nUnrestrictedMissionDate=false\nB=2", IniText.Set("A=1\nUnrestrictedMissionDate=true\nB=2", Key, false));
            Assert.Equal("A=1\nUnrestrictedMissionDate=true", IniText.Set("A=1\nUnrestrictedMissionDate=0", Key, true));       // the last line, no line end
        }

        [Fact] public void A_missing_line_is_added_at_the_end()
        {
            Assert.Equal("UnrestrictedMissionDate=true\n", IniText.Set("", Key, true));
            Assert.Equal("UnrestrictedMissionDate=true\n", IniText.Set(null, Key, true));
            Assert.Equal("A=1\r\nB=2\r\nUnrestrictedMissionDate=true\r\n", IniText.Set("A=1\r\nB=2", Key, true));
            Assert.Equal("; UnrestrictedMissionDate=true\nUnrestrictedMissionDate=false\n", IniText.Set("; UnrestrictedMissionDate=true\n", Key, false));
        }
    }
}
