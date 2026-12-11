using Tempus.Core;

namespace Tempus.Test;

[TestClass]
public class LohnTest
{
    
    private static LohnEingabe ErstelleEingabe(
        string modell = "Stundenlohn",
        decimal ansatz = 30m,
        decimal korrektur = 0m,
        decimal zulagen = 0m,
        decimal sozialbeitraege = 0m,
        decimal pensionskasse = 0m,
        decimal versicherung = 0m,
        decimal steuer = 0m,
        decimal weitere = 0m)
    {
        return new LohnEingabe(
            "Muster AG",
            modell,
            ansatz,
            korrektur,
            zulagen,
            sozialbeitraege,
            pensionskasse,
            versicherung,
            steuer,
            weitere,
            "",
            true);
    }

    // Stundenlohn

    [TestMethod]
    public void Berechne_Stundenlohn_CalculatesBasis()
    {
        var eingabe = ErstelleEingabe(ansatz: 30m);

        var result = Lohn.Berechne(eingabe, 120);

        Assert.AreEqual(60m, result.Basis);
        Assert.AreEqual(60m, result.Brutto);
        Assert.AreEqual(0m, result.Abzuege);
        Assert.AreEqual(60m, result.Netto);
        Assert.AreEqual(120, result.Minuten);
    }

    [TestMethod]
    public void Berechne_StundenlohnMitZulagen_BerechnetBrutto()
    {
        var eingabe = ErstelleEingabe(
            ansatz: 30m,
            zulagen: 50m);

        var result = Lohn.Berechne(eingabe, 120);

        Assert.AreEqual(60m, result.Basis);
        Assert.AreEqual(110m, result.Brutto);
        Assert.AreEqual(110m, result.Netto);
    }

    [TestMethod]
    public void Berechne_StundenlohnMitKorrektur_BerechnetBrutto()
    {
        var eingabe = ErstelleEingabe(
            ansatz: 30m,
            korrektur: -10m);

        var result = Lohn.Berechne(eingabe, 120);

        Assert.AreEqual(60m, result.Basis);
        Assert.AreEqual(50m, result.Brutto);
        Assert.AreEqual(50m, result.Netto);
    }

    // Monatslohn

    [TestMethod]
    public void Berechne_Monatslohn_VerwendetAnsatzAlsBasis()
    {
        var eingabe = ErstelleEingabe(
            modell: "Monatslohn",
            ansatz: 5000m);

        var result = Lohn.Berechne(eingabe, 9600);

        Assert.AreEqual(5000m, result.Basis);
        Assert.AreEqual(5000m, result.Brutto);
        Assert.AreEqual(5000m, result.Netto);
    }

    [TestMethod]
    public void Berechne_MonatslohnBeruecksichtigtKorrekturUndZulagen()
    {
        var eingabe = ErstelleEingabe(
            modell: "Monatslohn",
            ansatz: 5000m,
            korrektur: -100m,
            zulagen: 200m);

        var result = Lohn.Berechne(eingabe, 9600);

        Assert.AreEqual(5000m, result.Basis);
        Assert.AreEqual(5100m, result.Brutto);
    }

    // Abzüge

    [TestMethod]
    public void Berechne_WithAbzuegen_BerechnetNetto()
    {
        var eingabe = ErstelleEingabe(
            modell: "Monatslohn",
            ansatz: 5000m,
            sozialbeitraege: 250m,
            pensionskasse: 150m,
            versicherung: 50m,
            steuer: 100m,
            weitere: 25m);

        var result = Lohn.Berechne(eingabe, 9600);

        Assert.AreEqual(575m, result.Abzuege);
        Assert.AreEqual(4425m, result.Netto);
    }

    [TestMethod]
    public void Berechne_WithAllValues_CalculatesCorrectly()
    {
        var eingabe = ErstelleEingabe(
            ansatz: 30m,
            korrektur: 10m,
            zulagen: 20m,
            sozialbeitraege: 5m,
            pensionskasse: 3m,
            versicherung: 2m,
            steuer: 4m,
            weitere: 1m);

        var result = Lohn.Berechne(eingabe, 120);

        Assert.AreEqual(60m, result.Basis);
        Assert.AreEqual(90m, result.Brutto);
        Assert.AreEqual(15m, result.Abzuege);
        Assert.AreEqual(75m, result.Netto);
    }

    // Rundung

    [TestMethod]
    public void Berechne_Stundenlohn_RundetAufZweiDezimalstellen()
    {
        var eingabe = ErstelleEingabe(ansatz: 10m);

        var result = Lohn.Berechne(eingabe, 1);

        Assert.AreEqual(0.17m, result.Basis);
    }

    [TestMethod]
    public void Berechne_Stundenlohn_RundetHalbeCentAuf()
    {
        var eingabe = ErstelleEingabe(ansatz: 0.30m);

        var result = Lohn.Berechne(eingabe, 1);

        Assert.AreEqual(0.01m, result.Basis);
    }

    // Ungültige Eingaben

    [TestMethod]
    [DataRow("Tageslohn")]
    [DataRow("Wochenlohn")]
    [DataRow("")]
    public void Berechne_UnknownModell_ThrowsFachfehler(string modell)
    {
        var eingabe = ErstelleEingabe(modell: modell);

        Assert.ThrowsExactly<Fachfehler>(
            () => Lohn.Berechne(eingabe, 120));
    }

    [TestMethod]
    public void Berechne_NegativeMinuten_ThrowsFachfehler()
    {
        var eingabe = ErstelleEingabe();

        Assert.ThrowsExactly<Fachfehler>(
            () => Lohn.Berechne(eingabe, -1));
    }

    [TestMethod]
    public void Berechne_NegativeAnsatz_ThrowsFachfehler()
    {
        var eingabe = ErstelleEingabe(ansatz: -10m);

        Assert.ThrowsExactly<Fachfehler>(
            () => Lohn.Berechne(eingabe, 120));
    }

    [TestMethod]
    public void Berechne_NegativeZulagen_ThrowsFachfehler()
    {
        var eingabe = ErstelleEingabe(zulagen: -10m);

        Assert.ThrowsExactly<Fachfehler>(
            () => Lohn.Berechne(eingabe, 120));
    }

    [TestMethod]
    public void Berechne_NegativeAbzuege_ThrowsFachfehler()
    {
        var eingabe = ErstelleEingabe(steuer: -10m);

        Assert.ThrowsExactly<Fachfehler>(
            () => Lohn.Berechne(eingabe, 120));
    }

    [TestMethod]
    public void Berechne_MoreThanTwoDecimalPoints_ThrowsFachfehler()
    {
        var eingabe = ErstelleEingabe(ansatz: 30.123m);

        Assert.ThrowsExactly<Fachfehler>(
            () => Lohn.Berechne(eingabe, 120));
    }

    [TestMethod]
    public void Berechne_BetragOverMax_ThrowsFachfehler()
    {
        var eingabe = ErstelleEingabe(ansatz: 1000000.01m);

        Assert.ThrowsExactly<Fachfehler>(
            () => Lohn.Berechne(eingabe, 120));
    }

    [TestMethod]
    public void Berechne_BetragBelowMin_ThrowsFachfehler()
    {
        var eingabe = ErstelleEingabe(ansatz: -1000000.01m);

        Assert.ThrowsExactly<Fachfehler>(
            () => Lohn.Berechne(eingabe, 120));
    }

    // Brutto und Abzüge

    [TestMethod]
    public void Berechne_NegativeBrutto_ThrowsFachfehler()
    {
        var eingabe = ErstelleEingabe(
            ansatz: 10m,
            korrektur: -20m);

        Assert.ThrowsExactly<Fachfehler>(
            () => Lohn.Berechne(eingabe, 60));
    }

    [TestMethod]
    public void Berechne_AbzuegeHigherBrutto_ThrowsFachfehler()
    {
        var eingabe = ErstelleEingabe(
            ansatz: 100m,
            sozialbeitraege: 60m,
            pensionskasse: 50m);

        Assert.ThrowsExactly<Fachfehler>(
            () => Lohn.Berechne(eingabe, 60));
    }

    [TestMethod]
    public void Berechne_AbzuegeEqualsBrutto_NettoIsZero()
    {
        var eingabe = ErstelleEingabe(
            modell: "Monatslohn",
            ansatz: 100m,
            sozialbeitraege: 100m);

        var result = Lohn.Berechne(eingabe, 9600);

        Assert.AreEqual(100m, result.Brutto);
        Assert.AreEqual(100m, result.Abzuege);
        Assert.AreEqual(0m, result.Netto);
    }

    // Grenzwerte

    [TestMethod]
    public void Berechne_ZeroMinutes_ReturnsZeroAsBasis()
    {
        var eingabe = ErstelleEingabe(ansatz: 30m);

        var result = Lohn.Berechne(eingabe, 0);

        Assert.AreEqual(0m, result.Basis);
        Assert.AreEqual(0m, result.Brutto);
        Assert.AreEqual(0m, result.Netto);
    }

    [TestMethod]
    public void Berechne_MaxAnsatz_IstValid()
    {
        var eingabe = ErstelleEingabe(
            modell: "Monatslohn",
            ansatz: 1000000m);

        var result = Lohn.Berechne(eingabe, 9600);

        Assert.AreEqual(1000000m, result.Netto);
    }
}