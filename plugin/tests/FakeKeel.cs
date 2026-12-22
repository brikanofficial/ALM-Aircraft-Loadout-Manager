using System;
using System.Collections.Generic;
using System.Reflection;
using System.Threading.Tasks;

// Stand-ins with the public shape of Keel's mod API (the members KeelApi binds to, as Keel 0.9.0 publishes them), written for
// the tests: they record what ALM asks. KeelApi.BindTo(typeof(FakeKeel.Keel).Assembly, "FakeKeel") binds to them.
namespace FakeKeel
{
    public enum ActivityKind { Other, UiInput, SettingsEdit, SettingsRebuild, GameAction }

    public readonly struct PluginId
    {
        public string Value { get; }
        public PluginId(string value) { Value = value; }
    }

    public sealed class Journal
    {
        public static readonly List<string> Lines = new List<string>();
        public static bool ThrowOnBegin, ThrowOnEnd;
        public static void Clear() { lock (Lines) Lines.Clear(); ThrowOnBegin = ThrowOnEnd = false; }
        public static void Add(string s) { lock (Lines) Lines.Add(s); }
    }

    public class PluginActivity
    {
        public PluginId Owner { get; }
        public PluginActivity(PluginId owner) { Owner = owner; }

        public IDisposable BeginActivity(ActivityKind operation, params string[] details)
        {
            if (Journal.ThrowOnBegin) throw new InvalidOperationException("fake: begin fails");
            string line = Owner.Value + "|" + operation + "|" + string.Join(" ", details ?? new string[0]);
            Journal.Add("begin " + line);
            return new End(line);
        }

        // as Keel's: a generic overload next to the one ALM uses
        public IDisposable BeginActivity<TOperation>(TOperation operation, params string[] details) where TOperation : struct, Enum
        {
            Journal.Add("generic " + operation);
            return new End("generic");
        }

        sealed class End : IDisposable
        {
            readonly string _line;
            public End(string line) { _line = line; }
            public void Dispose()
            {
                if (Journal.ThrowOnEnd) throw new InvalidOperationException("fake: end fails");
                Journal.Add("end " + _line);
            }
        }
    }

    public static class Keel
    {
        public static readonly string Version = "0.9.0";
        public static Func<string, Task> Prepared = _ => Task.CompletedTask;
        public static string Source;
        public static PluginActivity ForPlugin(PluginId owner) => new PluginActivity(owner);
        public static Task WhenPrepared(string modFolder) => Prepared(modFolder);
        public static string SourceOf(Assembly a) => Source;
    }
}

// an older Keel: the class is there, none of the 0.9.0 members
namespace FakeOldKeel
{
    public static class Keel
    {
        public static readonly string Version = "0.8.0";
        public static bool IsRunning(string guid) => false;
    }
}
