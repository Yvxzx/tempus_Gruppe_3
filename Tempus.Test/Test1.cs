namespace Tempus.Test;

[TestClass]
public sealed class WochenplanTests
{
    [TestMethod]
    public void Vollzeit_EntsprichtFuenfAchtstundentagen()
    {
        Assert.AreEqual(5 * 8 * 60, Tempus.Core.Arbeitszeit.VollzeitWoche);
    }
}
