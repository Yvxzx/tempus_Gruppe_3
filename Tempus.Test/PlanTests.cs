using Tempus.Web;

namespace Tempus.Test.Unit;

[TestClass]
public sealed class PlanTests
{
    [TestMethod]
    public void Tage_ZerlegtSiebenTageswerteInReihenfolgeMontagBisSonntag()
    {
        var plan = new Plan { Since = "2026-11-01", Minutes = "480,480,0,480,0,0,0" };
        CollectionAssert.AreEqual(new[] { 480, 480, 0, 480, 0, 0, 0 }, plan.Tage);
    }

    [TestMethod]
    public void Tage_Vollzeitplan_ErgibtSumme2400()
        => Assert.AreEqual(2400, new Plan { Minutes = "480,480,480,480,480,0,0" }.Tage.Sum());

    [TestMethod]
    [DataRow("")]
    [DataRow("abc")]
    [DataRow("480,abc,0,0,0,0,0")]
    [DataRow("480,,480,0,0,0,0")]
    public void Tage_UngueltigeMinutenliste_WirftFormatException(string minuten)
        => Assert.ThrowsExactly<FormatException>(() => new Plan { Minutes = minuten }.Tage);
}
