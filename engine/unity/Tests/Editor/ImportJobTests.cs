using System;
using NUnit.Framework;
using YmirLand.Editor;

namespace YmirLand.Tests
{
    public class ImportJobTests
    {
        const string A="test-a", B="test-b";

        [SetUp, TearDown] public void Forget() { ImportJob.Forget(A); ImportJob.Forget(B); }

        [Test]
        public void TheEstimateAddsTheStages() =>
            Assert.AreEqual(25,ImportJob.Estimate(new ImportJob.Stage("a",A,10,2),new ImportJob.Stage("b",B,50,.1)),1e-9);

        [Test]
        public void ThePaceOfTheStageTakesOverFromTheUsualSpeed()
        {
            Assert.AreEqual(110,ImportJob.Left(0,0,100,10),1e-6,"nothing measured yet");
            Assert.AreEqual(60,ImportJob.Left(50,.5,30,10),1e-6,"half in 50 s: another 50 s, and 10 s of what follows");
            double slow=ImportJob.Left(20,.1,100,0);
            Assert.That(slow,Is.GreaterThan(90).And.LessThan(180),"between the two early on");
        }

        [Test]
        public void ASpeedIsLearnedOnlyAfterTheImportEnds()
        {
            var stage=new ImportJob.Stage("a",A,100,.001);
            using(var job=new ImportJob("test",stage)) { job.Begin(A); System.Threading.Thread.Sleep(600); }
            Assert.AreEqual(.1,ImportJob.Estimate(new ImportJob.Stage("a",A,100,.001)),1e-9,"cancelled");
            using(var job=new ImportJob("test",new ImportJob.Stage("a",A,100,.001))) { job.Begin(A); System.Threading.Thread.Sleep(600); job.Finish(); }
            Assert.AreEqual(.1,ImportJob.Estimate(new ImportJob.Stage("a",A,100,.001)),1e-9,"too short to tell the speed");
            using(var job=new ImportJob("test",new ImportJob.Stage("a",A,100,.01))) { job.Begin(A); System.Threading.Thread.Sleep((int)(ImportJob.Telling*1000)+200); job.Finish(); }
            Assert.That(ImportJob.Estimate(new ImportJob.Stage("a",A,200,.01)),Is.GreaterThan(3).And.LessThan(5),"half way from the usual 2 s to the 6.4 s measured");
        }

        [Test]
        public void ASmallMapDoesNotMakeALargeOneLookSlow()
        {
            using(var job=new ImportJob("test",new ImportJob.Stage("a",A,1,.004))) { job.Begin(A); System.Threading.Thread.Sleep((int)(ImportJob.Telling*1000)+200); job.Finish(); }
            Assert.That(ImportJob.Estimate(new ImportJob.Stage("a",A,256,.004)),Is.LessThan(10),"one kilometre took 3 s, mostly to start");
        }

        [Test]
        public void AStageThatWasSkippedIsNotLearned()
        {
            using(var job=new ImportJob("test",new ImportJob.Stage("a",A,100,.5),new ImportJob.Stage("b",B,1,.5))) { job.Begin(B); job.Step(.5); job.Finish(); }
            Assert.AreEqual(50,ImportJob.Estimate(new ImportJob.Stage("a",A,100,.5)),1e-9);
        }

        [TestCase(4,"a few seconds")] [TestCase(41,"45 s")] [TestCase(58,"1 min")] [TestCase(100,"2 min")] [TestCase(75,"1 min 30 s")] [TestCase(700,"12 min")] [TestCase(3700,"1 h 1 min")]
        public void TimesReadAsEstimates(double seconds,string text) => Assert.AreEqual(text,ImportJob.Text(seconds));
    }
}
