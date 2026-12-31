using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.Linq;
using UnityEditor;
using UnityEngine;

namespace YmirLand.Editor
{
    /// <summary>A long import as a list of stages: a bar with the stage, the share done and the time left, and a Cancel
    /// button. How long a stage takes for each unit of work is learned on this computer, so the time shown before the
    /// next import is closer.</summary>
    public sealed class ImportJob : IDisposable
    {
        public sealed class Stage
        {
            internal readonly string name, key;
            internal readonly double amount, usual;
            internal double took;
            internal bool ended;

            /// <param name="key">What the speed is remembered by. Stages of the same kind share it.</param>
            /// <param name="amount">Units of work, such as tiles or kilometres.</param>
            /// <param name="usual">Seconds for each unit before any import was measured here.</param>
            public Stage(string name,string key,double amount,double usual) { this.name=name; this.key=key; this.amount=Math.Max(0,amount); this.usual=usual; }

            internal double Expected => amount*Speed(key,usual);
        }

        const string Prefix="YmirLand.Import.Pace.";
        /// <summary>Shorter stages are mostly starting up, and would make a large terrain look many times slower.</summary>
        internal const double Telling=3;

        static double Speed(string key,double usual) { var (seconds,amount)=Known(key,usual); return amount>0?seconds/amount:usual; }

        /// <summary>
        /// The seconds and the work of the imports so far, the older ones counting less. It starts with a few seconds at the
        /// usual speed. A small map is mostly starting up: alone, it would make a large one look many times slower.
        /// </summary>
        static (double seconds,double amount) Known(string key,double usual)
        {
            var kept=EditorPrefs.GetString(Prefix+key).Split(' ');
            if(kept.Length==2 && double.TryParse(kept[0],NumberStyles.Float,CultureInfo.InvariantCulture,out double seconds) && double.TryParse(kept[1],NumberStyles.Float,CultureInfo.InvariantCulture,out double amount) && seconds>0 && amount>0) return (seconds,amount);
            return usual>0?(Telling,Telling/usual):(0,0);
        }

        internal static void Forget(string key) => EditorPrefs.DeleteKey(Prefix+key);

        static ImportJob running;
        /// <summary>Where this import stands among others that run one after the other, for the title of the bar.</summary>
        internal static string Place="";
        readonly string title;
        readonly Stage[] stages;
        readonly Stopwatch all=Stopwatch.StartNew(), stage=new Stopwatch();
        int at=-1;
        double part, shown=-1;
        readonly ImportJob outer;

        public ImportJob(string title,params Stage[] stages)
        {
            this.title=title; this.stages=stages;
            outer=running; running=this;
        }

        /// <summary>Seconds that these stages should take on this computer.</summary>
        public static double Estimate(params Stage[] stages) => stages.Sum(s=>s.Expected);

        /// <summary>Starts a stage by its key. The one before it has ended.</summary>
        public void Begin(string key)
        {
            End();
            at=Array.FindIndex(stages,s=>s.key==key);
            if(at<0) throw new ArgumentException("No stage "+key);
            for(int i=0;i<at;i++) stages[i].ended=true;   // the ones that turned out not to be needed
            part=0; stage.Restart(); shown=-1;
            Show();
        }

        /// <summary>The share of the stage that is done, from 0 to 1. Throws OperationCanceledException after Cancel.</summary>
        public void Step(double share)
        {
            part=Math.Min(1,Math.Max(0,share));
            if(Stop!=null && Stop(stages[at].key,part)) throw new OperationCanceledException("Import cancelled");
            Show();
        }

        /// <summary>For tests, which have no bar to press Cancel on: gets the stage and its share.</summary>
        internal static Func<string,double,bool> Stop;

        /// <summary>The same for code that does not have the job at hand. Does nothing when no import is running.</summary>
        internal static void Tell(string key,double share)
        {
            if(running==null || !Array.Exists(running.stages,s=>s.key==key)) return;
            if(running.at<0 || running.stages[running.at].key!=key) running.Begin(key);
            running.Step(share);
        }

        void End()
        {
            if(at<0 || stages[at].ended) return;
            stages[at].took=stage.Elapsed.TotalSeconds; stages[at].ended=true;
        }

        /// <summary>Everything went well: the speeds are kept for the next estimate, and the times go to the Console.</summary>
        public void Finish()
        {
            End();
            foreach(var s in stages) if(s.ended && s.took>=Telling && s.amount>0)
            {
                var (seconds,amount)=Known(s.key,s.usual);
                EditorPrefs.SetString(Prefix+s.key,(seconds/2+s.took).ToString("R",CultureInfo.InvariantCulture)+" "+(amount/2+s.amount).ToString("R",CultureInfo.InvariantCulture));
            }
            UnityEngine.Debug.Log($"YmirLand: {title}, {all.Elapsed.TotalSeconds.ToString("0.0",CultureInfo.InvariantCulture)} s ("+string.Join(", ",stages.Where(s=>s.took>0).Select(s=>$"{s.name.ToLowerInvariant()} {s.took.ToString("0.0",CultureInfo.InvariantCulture)} s"))+").");
        }

        public void Dispose()
        {
            running=outer;
            if(!Application.isBatchMode) EditorUtility.ClearProgressBar();
        }

        /// <summary>Seconds left: the stage at hand by its own pace once it has one, the others by the usual speed.</summary>
        internal static double Left(double elapsed,double part,double expected,double after)
        {
            double usual=Math.Max(expected-elapsed,expected*(1-part)), pace=part>0?elapsed/part*(1-part):usual;
            double trust=elapsed<1?0:Math.Min(1,part*4);
            return after+usual+(pace-usual)*trust;
        }

        void Show()
        {
            double elapsed=all.Elapsed.TotalSeconds;
            if(shown>=0 && elapsed-shown<.1) return;   // drawing the bar costs more than most steps
            bool first=shown<0;
            shown=elapsed;
            var s=stages[at];
            double left=Left(stage.Elapsed.TotalSeconds,part,s.Expected,stages.Where((other,i)=>i!=at && !other.ended).Sum(other=>other.Expected));
            string text=$"{at+1} of {stages.Length}: {s.name}{(part>0?$", {Math.Floor(part*100)}%":"")}, {(left<10?"":"about ")}{Text(left)} left";
            if(Application.isBatchMode) { if(first) Console.WriteLine($"YmirLand: {title}, {text}"); return; }
            if(EditorUtility.DisplayCancelableProgressBar("YmirLand: "+Place+title,text,(float)(elapsed/Math.Max(.001,elapsed+left)))) throw new OperationCanceledException("Import cancelled");
        }

        /// <summary>A time in words, rounded the way an estimate should be.</summary>
        public static string Text(double seconds)
        {
            if(seconds<10) return "a few seconds";
            if(seconds<55) return $"{Math.Ceiling(seconds/5)*5:0} s";
            if(seconds<600) { int half=(int)Math.Ceiling(seconds/30); return half%2==0?$"{half/2} min":$"{half/2} min 30 s"; }
            if(seconds<3600) return $"{Math.Ceiling(seconds/60):0} min";
            return $"{Math.Floor(seconds/3600):0} h {Math.Floor(seconds%3600/60):0} min";
        }

        /// <summary>Asks before an import that will hold the Editor for a while. Short ones start at once.</summary>
        internal static bool Agreed(string what,params Stage[] stages) => Agreed(what,"Import",stages);
        internal static bool Agreed(string what,string yes,Stage[] stages)
        {
            double seconds=Estimate(stages);
            return Application.isBatchMode || seconds<20 ||
                EditorUtility.DisplayDialog("YmirLand",$"{what}\n\nThis should take about {Text(seconds)} on this computer. The Editor is busy until it ends, and you can cancel it.",yes,"Cancel");
        }
    }
}
