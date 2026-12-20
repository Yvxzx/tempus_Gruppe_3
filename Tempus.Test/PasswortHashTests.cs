using Tempus.Web;

namespace Tempus.Test.Unit;

[TestClass]
public sealed class PasswortHashTests
{
    [TestMethod]
    public void Hash_HatFormatSalzPunktSchluessel_MitErwartetenLaengen()
    {
        var teile = Datenbank.Hash("Tempus-Demo26!").Split('.');
        Assert.AreEqual(2, teile.Length);
        Assert.AreEqual(16, Convert.FromBase64String(teile[0]).Length); // Salz
        Assert.AreEqual(32, Convert.FromBase64String(teile[1]).Length); // SHA-256-Schlüssel
    }

    [TestMethod]
    public void Hash_EnthaeltKeinKlartextPasswort()
        => Assert.IsFalse(Datenbank.Hash("Tempus-Demo26!").Contains("Tempus-Demo26"));

    [TestMethod]
    public void Hash_GleichesPasswortZweimal_ergibtVerschiedeneHashes()
        => Assert.AreNotEqual(Datenbank.Hash("Gleiches-Passwort1"), Datenbank.Hash("Gleiches-Passwort1"));

    [TestMethod]
    public void Verify_RichtigesPasswort_IstWahr()
    {
        var hash = Datenbank.Hash("Richtig-1234567");
        Assert.IsTrue(Datenbank.Verify("Richtig-1234567", hash));
    }

    [TestMethod]
    [DataRow("richtig-1234567")]   // Gross-/Kleinschreibung
    [DataRow("Richtig-1234567 ")]  // Leerzeichen am Ende
    [DataRow("Richtig-123456")]
    [DataRow("")]
    public void Verify_FalschesPasswort_IstFalsch(string versuch)
    {
        var hash = Datenbank.Hash("Richtig-1234567");
        Assert.IsFalse(Datenbank.Verify(versuch, hash));
    }

    [TestMethod]
    public void Verify_HashEinesAnderenPasswortsPasstNicht()
    {
        var hashA = Datenbank.Hash("Passwort-AAAAAA");
        Assert.IsFalse(Datenbank.Verify("Passwort-BBBBBB", hashA));
    }

    [TestMethod]
    public void Verify_UnicodePasswort_Funktioniert()
    {
        var hash = Datenbank.Hash("Pässwörd-Žić-123");
        Assert.IsTrue(Datenbank.Verify("Pässwörd-Žić-123", hash));
    }
}
