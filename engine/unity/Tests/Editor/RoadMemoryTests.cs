using NUnit.Framework;
using YmirLand.Editor;

namespace YmirLand.Tests
{
    public class RoadMemoryTests
    {
        [Test]
        public void AnIslandNeedsWhatWasMeasured() => Assert.AreEqual(34,RoadMemory.Needs(48000),1);

        [Test]
        public void TheNoteTellsWhatIsMissingAndHowPartsHelp()
        {
            StringAssert.Contains("This computer has 16 GB",RoadMemory.Note(48000,16,10,true));
            StringAssert.Contains("About 20 of the 64 GB",RoadMemory.Note(48000,64,20,true));
            StringAssert.Contains("saved and unloaded before the next one",RoadMemory.Note(48000,16,10,true));
            StringAssert.DoesNotContain("The next window",RoadMemory.Note(48000,16,10,false));
            StringAssert.Contains("update Arcade Road Builder",RoadMemory.Note(48000,16,10,false));
        }

        [Test]
        public void MemoryIsKnown() => Assert.That(RoadMemory.Available,Is.GreaterThan(0).And.LessThanOrEqualTo(RoadMemory.Total));
    }
}
