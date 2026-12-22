#nullable disable
using System.Reflection;

namespace Alm.Core
{
    /// The parts of Keel's public mod API that ALM uses, reached only through reflection. ALM has no compile-time reference to
    /// SeaPowerKeel.dll: on an older Keel, another loader or in a test without Keel nothing can fail with a MissingMethodException or a
    /// TypeLoadException; whatever is missing is a no-op (an empty scope, null). Members as Keel 0.9.0 publishes them (SeaPowerKeel.dll of
    /// 2026-12-03, decompiled 2026-12-08):
    ///   Keel.ForPlugin(PluginId) -> PluginActivity; PluginActivity.BeginActivity(ActivityKind, params string[]) -> IDisposable
    ///     (the activity journal: a line when the scope begins and one when it is disposed; Keel never throws there and keeps at most
    ///     20 activities a second and 5000 a session for all mods together, details cut at 200 characters);
    ///   Keel.WhenPrepared(string modFolder) -> Task (done when the folder's [Keel] Prepare helper has returned; a completed task when
    ///     Keel ran no helper for that folder);
    ///   Keel.SourceOf(Assembly) -> string (the published DLL a compat pack's adapted copy was made from; null for the published DLL);
    ///   Keel.Version (static string).
    public static class KeelApi
    {
        public const string AssemblyName = "SeaPowerKeel";
        const string Ns = "SeaPowerKeel";
        static readonly object Gate = new object();
        static Binding _b;

        sealed class Binding
        {
            public bool Present;
            public string Version;
            public object Owner;           // Keel's PluginActivity for ALM's plugin ID
            public MethodInfo Begin;       // PluginActivity.BeginActivity(ActivityKind, string[])
            public object[] Kinds;         // Keel's ActivityKind values by AlmActivityKind
            public Func<string, Task> WhenPrepared;
            public Func<Assembly, string> SourceOf;
        }

        static Binding B()
        {
            var b = _b;
            if (b != null) return b;
            lock (Gate) return _b ?? (_b = Bind(Loaded(), Ns));
        }

        static Assembly Loaded()
        {
            try { foreach (var a in AppDomain.CurrentDomain.GetAssemblies()) if (a.GetName().Name == AssemblyName) return a; }
            catch { }
            return null;
        }

        /// Tests: bind to a stand-in API (the types in namespace ns of asm) or to nothing (asm null). Production binds once, at the first
        /// use, to the SeaPowerKeel assembly the game has loaded.
        internal static void BindTo(Assembly asm, string ns) { lock (Gate) _b = Bind(asm, ns); }

        /// Tests: forget the binding (the next use binds to the loaded SeaPowerKeel, if any).
        internal static void Unbind() { lock (Gate) _b = null; }

        static Binding Bind(Assembly asm, string ns)
        {
            var b = new Binding();
            Type keel = null;
            try { keel = asm?.GetType(ns + ".Keel", false); } catch { }
            if (keel == null) return b;
            b.Present = true;
            try { b.Version = keel.GetField("Version", BindingFlags.Public | BindingFlags.Static)?.GetValue(null) as string; } catch { }
            try
            {
                Type id = asm.GetType(ns + ".PluginId", false), kind = asm.GetType(ns + ".ActivityKind", false);
                var forPlugin = id == null ? null : keel.GetMethod("ForPlugin", BindingFlags.Public | BindingFlags.Static, null, new[] { id }, null);
                var begin = kind == null || forPlugin == null ? null
                    : forPlugin.ReturnType.GetMethod("BeginActivity", BindingFlags.Public | BindingFlags.Instance, null, new[] { kind, typeof(string[]) }, null);
                if (begin != null && kind.IsEnum && typeof(IDisposable).IsAssignableFrom(begin.ReturnType))
                {
                    var names = Enum.GetNames(typeof(AlmActivityKind));
                    var kinds = new object[names.Length];
                    for (int i = 0; i < names.Length; i++)
                        kinds[i] = Enum.IsDefined(kind, names[i]) ? Enum.Parse(kind, names[i]) : Enum.ToObject(kind, 0);
                    object owner = forPlugin.Invoke(null, new[] { Activator.CreateInstance(id, Activity.Owner) });
                    if (owner != null) { b.Owner = owner; b.Begin = begin; b.Kinds = kinds; }
                }
            }
            catch { b.Owner = null; b.Begin = null; b.Kinds = null; }
            try
            {
                var m = keel.GetMethod("WhenPrepared", BindingFlags.Public | BindingFlags.Static, null, new[] { typeof(string) }, null);
                if (m != null && m.ReturnType == typeof(Task)) b.WhenPrepared = (Func<string, Task>)Delegate.CreateDelegate(typeof(Func<string, Task>), m);
            }
            catch { b.WhenPrepared = null; }
            try
            {
                var m = keel.GetMethod("SourceOf", BindingFlags.Public | BindingFlags.Static, null, new[] { typeof(Assembly) }, null);
                if (m != null && m.ReturnType == typeof(string)) b.SourceOf = (Func<Assembly, string>)Delegate.CreateDelegate(typeof(Func<Assembly, string>), m);
            }
            catch { b.SourceOf = null; }
            return b;
        }

        /// Keel is loaded (any version).
        public static bool Present => B().Present;
        /// Keel's version ("0.9.0"), null without Keel.
        public static string Version => B().Version;
        public static bool HasActivities => B().Begin != null;
        public static bool HasWhenPrepared => B().WhenPrepared != null;
        public static bool HasSourceOf => B().SourceOf != null;

        /// One journal scope (Keel's BeginActivity); an empty scope when Keel has no journal. Never throws, nor does its Dispose.
        internal static IDisposable Track(AlmActivityKind kind, string detail)
        {
            var b = B();
            if (b.Begin == null) return Scope.None;
            try
            {
                int k = (int)kind;
                object value = k >= 0 && k < b.Kinds.Length ? b.Kinds[k] : b.Kinds[0];
                var inner = b.Begin.Invoke(b.Owner, new object[] { value, new[] { detail ?? "" } }) as IDisposable;
                return inner == null ? Scope.None : new Scope(inner);
            }
            catch { return Scope.None; }
        }

        /// Keel.WhenPrepared(folder), or null when this Keel has no startup preparation (or it fails).
        public static Task WhenPrepared(string folder)
        {
            var f = B().WhenPrepared;
            if (f == null) return null;
            try { return f(folder); } catch { return null; }
        }

        /// Keel.SourceOf(assembly): the published DLL an adapted copy was made from; null for the published DLL or without the API.
        public static string SourceOf(Assembly a)
        {
            var f = B().SourceOf;
            if (f == null || a == null) return null;
            try { return f(a); } catch { return null; }
        }

        /// A disposable that ends Keel's scope once and never throws.
        internal sealed class Scope : IDisposable
        {
            public static readonly IDisposable None = new Scope(null);
            IDisposable _inner;
            public Scope(IDisposable inner) { _inner = inner; }
            public void Dispose()
            {
                var i = System.Threading.Interlocked.Exchange(ref _inner, null);
                if (i == null) return;
                try { i.Dispose(); } catch { }
            }
        }
    }
}
