using System;
using System.Collections.Generic;
using System.Text;
using Tempus.Core;

namespace Tempus.Test.Unit;

[TestClass]
public sealed class TageswertTests
{
    const int Tag = 504; // 8:24

    [TestMethod]
    public void OhneAbsenz_SollunterschreitungGibtNegativeDifferenz()
    {
        var w = Arbeitszeit.Berechne(Tag, 480, null);
        Assert.AreEqual(new Tageswert(Tag, Tag, 480, 0, -24), w);
    }

    [TestMethod]
    public void OhneAbsenz_SollErreichtGibtDifferenzNull()
    {
        var w = Arbeitszeit.Berechne(Tag, Tag, null);
        Assert.AreEqual(0, w.Differenz);
        Assert.AreEqual(0, w.Gutschrift);
    }

    [TestMethod]
    public void OhneAbsenz_UeberzeitGibtPositiveDifferenz()
        => Assert.AreEqual(60, Arbeitszeit.Berechne(Tag, Tag + 60, null).Differenz);

    [TestMethod]
    public void OhneAbsenz_NichtGearbeitetAnPlantag_GibtMinusSoll()
        => Assert.AreEqual(-Tag, Arbeitszeit.Berechne(Tag, 0, null).Differenz);

    [TestMethod]
    public void PlanfreierTag_ErfassteArbeitErhoehtSaldo()
    {
        var w = Arbeitszeit.Berechne(0, 120, null);
        Assert.AreEqual(0, w.Soll);
        Assert.AreEqual(120, w.Differenz);
    }

    [TestMethod]
    public void PlanfreierTag_OhneArbeit_IstNeutral()
        => Assert.AreEqual(new Tageswert(0, 0, 0, 0, 0), Arbeitszeit.Berechne(0, 0, null));

    [TestMethod]
    [DataRow("Ferien")]
    [DataRow("Krankheit")]
    public void FerienUndKrankheit_SchreibenGeplanteMinutenGut_DifferenzNull(string art)
    {
        var w = Arbeitszeit.Berechne(Tag, 0, art);
        Assert.AreEqual(Tag, w.Soll);
        Assert.AreEqual(Tag, w.Gutschrift);
        Assert.AreEqual(0, w.Differenz);
    }

    [TestMethod]
    [DataRow("Ferien")]
    [DataRow("Krankheit")]
    public void FerienUndKrankheit_MitArbeit_ArbeitZaehltZusaetzlich(string art)
        => Assert.AreEqual(120, Arbeitszeit.Berechne(Tag, 120, art).Differenz);

    [TestMethod]
    [DataRow("Ferien")]
    [DataRow("Krankheit")]
    public void FerienUndKrankheit_AnPlanfreiemTag_GebenKeineGutschrift(string art)
    {
        var w = Arbeitszeit.Berechne(0, 0, art);
        Assert.AreEqual(0, w.Gutschrift);
        Assert.AreEqual(0, w.Differenz);
    }

    [TestMethod]
    [DataRow("Unbezahlter Urlaub")]
    [DataRow("Sabbatical")]
    public void UnbezahlterUrlaubUndSabbatical_SetzenSollAufNull_OhneGutschrift(string art)
    {
        var w = Arbeitszeit.Berechne(Tag, 0, art);
        Assert.AreEqual(Tag, w.Plan);
        Assert.AreEqual(0, w.Soll);
        Assert.AreEqual(0, w.Gutschrift);
        Assert.AreEqual(0, w.Differenz);
    }

    [TestMethod]
    [DataRow("Unbezahlter Urlaub")]
    [DataRow("Sabbatical")]
    public void UnbezahlterUrlaubUndSabbatical_MitArbeit_ErhoehenSaldoVollstaendig(string art)
        => Assert.AreEqual(90, Arbeitszeit.Berechne(Tag, 90, art).Differenz);

    [TestMethod]
    public void Gleitzeitabbau_BehaeltSoll_KeineGutschrift_DifferenzMinusSoll()
    {
        var w = Arbeitszeit.Berechne(Tag, 0, "Gleitzeitabbau");
        Assert.AreEqual(Tag, w.Soll);
        Assert.AreEqual(0, w.Gutschrift);
        Assert.AreEqual(-Tag, w.Differenz);
    }

    [TestMethod]
    [DataRow("ferien")]       // Gross-/Kleinschreibung ist relevant
    [DataRow("Feiertag")]     // nicht definierte Art
    [DataRow("")]
    public void UnbekannteAbsenzart_WirdWieKeineAbsenzBehandelt(string art)
    {
        var w = Arbeitszeit.Berechne(Tag, 0, art);
        Assert.AreEqual(Tag, w.Soll);
        Assert.AreEqual(0, w.Gutschrift);
        Assert.AreEqual(-Tag, w.Differenz);
    }

    [TestMethod]
    public void Invariante_DifferenzIstArbeitPlusGutschriftMinusSoll_FuerAlleArten()
    {
        string?[] arten = [null, .. Arbeitszeit.Abwesenheitsarten];
        foreach (var art in arten)
            foreach (var plan in new[] { 0, 1, 480, Tag, 1440 })
                foreach (var arbeit in new[] { 0, 1, 240, Tag, 1440 })
                {
                    var w = Arbeitszeit.Berechne(plan, arbeit, art);
                    var kontext = $"Art={art ?? "–"}, Plan={plan}, Arbeit={arbeit}";
                    Assert.AreEqual(arbeit + w.Gutschrift - w.Soll, w.Differenz, kontext);
                    Assert.IsTrue(w.Soll >= 0 && w.Soll <= w.Plan, kontext);
                    Assert.IsTrue(w.Gutschrift >= 0 && w.Gutschrift <= w.Soll, kontext);
                    Assert.AreEqual(plan, w.Plan, kontext);
                    Assert.AreEqual(arbeit, w.Arbeit, kontext);
                }
    }
}
