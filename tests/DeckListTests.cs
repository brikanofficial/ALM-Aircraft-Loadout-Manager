using Alm.Core;
using Xunit;

namespace Alm.Tests
{
    /// The aircraft list offers only the types on board; it follows the Flight Deck tab only when that
    /// tab's selection changes.
    public class DeckListTests
    {
        sealed class T { public string Name = ""; public int Numbers; public bool Sheet = true; public override string ToString() => Name; }

        [Fact] public void Only_types_on_board_with_a_sheet_are_listed()
        {
            var f14 = new T { Name = "F-14", Numbers = 4 }; var sh60 = new T { Name = "SH-60", Numbers = 0 };      // airborne / launching
            var e2 = new T { Name = "E-2", Numbers = 2, Sheet = false }; var hh = new T { Name = "HH-60", Numbers = 1 };
            var list = DeckList.OnBoard(new[] { f14, sh60, e2, null, hh }, t => t.Numbers, t => t.Sheet);
            Assert.Equal(new[] { f14, hh }, list);
            sh60.Numbers = 2;                                                                                    // one landed
            Assert.Equal(new[] { f14, sh60, hh }, DeckList.OnBoard(new[] { f14, sh60, e2, hh }, t => t.Numbers, t => t.Sheet));
            Assert.Empty(DeckList.OnBoard(new[] { new T { Numbers = 0 } }, t => t.Numbers, t => t.Sheet));       // none on board
        }

        [Fact] public void When_the_selected_type_leaves_the_next_one_on_board_is_selected()
        {
            var a = new T { Name = "F-14" }; var b = new T { Name = "SH-3" }; var c = new T { Name = "SH-60" }; var d = new T { Name = "E-2" };
            var before = new List<T> { a, b, c, d };
            Assert.Same(c, DeckList.NextAfter(before, b, new List<T> { a, c, d }));      // SH-3 launched: the type after it
            Assert.Same(d, DeckList.NextAfter(before, b, new List<T> { a, d }));         // skips types that left too
            Assert.Same(c, DeckList.NextAfter(before, d, new List<T> { a, c }));         // the last one: the nearest before it
            Assert.Same(a, DeckList.NextAfter(new List<T>(), b, new List<T> { a, c }));  // unknown before: the first on board
            Assert.Same(a, DeckList.NextAfter(before, null, new List<T> { a, c }));      // nothing selected yet
            Assert.Null(DeckList.NextAfter(before, b, new List<T>()));                   // none on board: the tab says so
        }

        [Fact] public void The_list_keeps_its_own_choice_and_follows_only_changes_of_the_flight_deck()
        {
            var f14 = new T { Name = "F-14" }; var sh60 = new T { Name = "SH-60" }; var e2 = new T { Name = "E-2" };
            var offered = new List<T> { f14, sh60 };
            var f = new FollowSelection<T>();
            Assert.Same(f14, f.Next(f14, offered, null));            // first refresh: take the Flight Deck's type
            Assert.Null(f.Next(f14, offered, f14));                  // unchanged
            // the user picks the helicopter here; the Flight Deck cannot select it (not in its own list yet) and still shows F-14
            f.Note(f14);
            Assert.Null(f.Next(f14, offered, sh60));                 // no snap back on the next refresh
            Assert.Null(f.Next(f14, offered, sh60));
            // the user changes the Flight Deck tab: followed
            Assert.Same(sh60, f.Next(sh60, offered, f14));
            Assert.Null(f.Next(e2, offered, sh60));                  // a type not on board here is not followed
            Assert.Same(f14, f.Next(f14, offered, sh60));
        }
    }
}
