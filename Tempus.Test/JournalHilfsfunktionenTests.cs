using Tempus.Core;
using Tempus.Web;

namespace Tempus.Test.Unit;

[TestClass]
public sealed class JournalHilfsfunktionenTests
{

    [TestMethod]
    public void Text_Null_WirdZuLeeremText()
        => Assert.AreEqual("", Journal.Text(null, 10));

    [TestMethod]
    public void Text_RandleerzeichenWerdenEntfernt()
        => Assert.AreEqual("abc", Journal.Text("  abc \t", 10));

    [TestMethod]
    public void Text_GenauMaximallaenge_IstErlaubt()
        => Assert.AreEqual(new string('x', 300), Journal.Text(new string('x', 300), 300));

    [TestMethod]
    public void Text_MaximallaengePlusEins_WirdAbgewiesen()
    {
        var ex = Assert.ThrowsExactly<Fachfehler>(() => Journal.Text(new string('x', 301), 300));
        StringAssert.Contains(ex.Message, "300");
    }

    [TestMethod]
    public void Text_LaengeWirdNachDemTrimmenGeprueft()
        => Assert.AreEqual(new string('x', 5), Journal.Text("  xxxxx  ", 5));

    [TestMethod]
    [DataRow("")]
    [DataRow("    ")]
    public void Text_Pflichtfeld_LeerWirdAbgewiesen(string wert)
    {
        var ex = Assert.ThrowsExactly<Fachfehler>(() => Journal.Text(wert, 80, required: true));
        StringAssert.Contains(ex.Message, "zwischen 1 und 80");
    }

    [TestMethod]
    public void Text_Pflichtfeld_NullWirdAbgewiesen()
        => Assert.ThrowsExactly<Fachfehler>(() => Journal.Text(null, 80, required: true));

    [TestMethod]
    public void Text_Optional_LeerIstErlaubt()
        => Assert.AreEqual("", Journal.Text("   ", 80));

    [TestMethod]
    [DataRow("Müller-Žić")]
    [DataRow("<script>alert(1)</script>")]
    [DataRow("' OR '1'='1")]
    [DataRow("Zeile1\nZeile2")]
    public void Text_Sonderzeichen_WerdenUnveraendertUebernommen(string wert)
    {
        Assert.AreEqual(wert, Journal.Text(wert, 300));
    }


    [TestMethod]
    [DataRow(10)]
    [DataRow(64)]
    [DataRow(128)]
    public void Passwort_ErlaubteLaenge_WirdAkzeptiert(int laenge)
        => Journal.PasswordLength(new string('a', laenge));

    [TestMethod]
    [DataRow(0)]
    [DataRow(9)]
    [DataRow(129)]
    public void Passwort_UnzulaessigeLaenge_WirdAbgewiesen(int laenge)
    {
        var ex = Assert.ThrowsExactly<Fachfehler>(() => Journal.PasswordLength(new string('a', laenge)));
        StringAssert.Contains(ex.Message, "10 bis 128");
    }

    [TestMethod]
    public void Passwort_Null_WirdAbgewiesen()
        => Assert.ThrowsExactly<Fachfehler>(() => Journal.PasswordLength(null));


    [TestMethod]
    [DataRow("2026-11", 2026, 11)]
    [DataRow("2026-12", 2026, 12)]
    [DataRow("2000-01", 2000, 1)]
    [DataRow("2099-12", 2099, 12)]
    public void Monat_Gueltig_LiefertErstenTag(string text, int y, int m)
        => Assert.AreEqual(new DateOnly(y, m, 1), Journal.Month(text));

    [TestMethod]
    [DataRow("2026-13")]
    [DataRow("2026-00")]
    [DataRow("1999-12")]
    [DataRow("2100-01")]
    [DataRow("abc")]
    [DataRow("")]
    [DataRow("2026-11-05")]
    [DataRow("2026-1")]
    public void Monat_Ungueltig_WirdAbgewiesen(string text)
        => Assert.ThrowsExactly<Fachfehler>(() => Journal.Month(text));

    [TestMethod]
    public void Monat_Null_WirdAbgewiesen()
        => Assert.ThrowsExactly<Fachfehler>(() => Journal.Month(null));


    [TestMethod]
    public void Today_EntsprichtDemSystemdatum()
    {
        var vorher = DateOnly.FromDateTime(DateTime.Now);
        var heute = Journal.Today;
        var nachher = DateOnly.FromDateTime(DateTime.Now);
        Assert.IsTrue(heute >= vorher && heute <= nachher);
    }
}
