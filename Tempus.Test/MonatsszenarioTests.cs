using System;
using System.Collections.Generic;
using System.Text;
using Tempus.Core;
namespace Tempus.Test.Unit;

[TestClass]
public sealed class MonatsszenarioTests
{
    const int Tag = 480; // 8:00
    static readonly int[] PlanMoBisDo = [Tag, Tag, Tag, Tag, 0, 0, 0];

    record Monatssumme(int Arbeit, int Soll, int Gutschrift, int Differenz, int Arbeitstage);

    static Monatssumme Rechne(int[] wochenplan, Func<DateOnly, int> arbeit, Func<DateOnly, string?> absenz)
    {
        int a = 0, s = 0, g = 0, d = 0, tage = 0;
        for (var tag = new DateOnly(2026, 11, 1); tag <= new DateOnly(2026, 11, 30); tag = tag.AddDays(1))
        {
            var w = Arbeitszeit.Berechne(wochenplan[Arbeitszeit.Wochentag(tag)], arbeit(tag), absenz(tag));
            a += w.Arbeit; s += w.Soll; g += w.Gutschrift; d += w.Differenz;
            if (w.Soll > 0) tage++;
        }
        return new(a, s, g, d, tage);
    }

    static int Ma80Arbeit(DateOnly t, int am19)
    {
        if (Arbeitszeit.Wochentag(t) > 3) return 0; // nur Mo–Do
        if (t.Day is 10 or 11) return 0; // Ferien
        return t.Day == 19 ? am19 : Tag; // 19.11. abweichend
    }

    static string? Ma80Absenz(DateOnly t) => t.Day is 10 or 11 ? "Ferien" : null;

    [TestMethod]
    public void Ma80_Ausgang_SollwerteAusTestkonzept()
    {
        // 19.11.: 6:00 P-ALPHA + 3:00 P-BETA = 9:00 = 540 Min
        var m = Rechne(PlanMoBisDo, t => Ma80Arbeit(t, 540), Ma80Absenz);
        Assert.AreEqual(121 * 60, m.Arbeit); // gearbeitet 121:00
        Assert.AreEqual(2 * Tag, m.Gutschrift); // Ferien 16:00
        Assert.AreEqual(17 * Tag, m.Soll); // Sollzeit 136:00
        Assert.AreEqual(137 * 60, m.Arbeit + m.Gutschrift);
        Assert.AreEqual(60, m.Differenz); // Monatssaldo +1:00
        Assert.AreEqual(17, m.Arbeitstage);
    }

    [TestMethod]
    public void Ma80_NachKorrektur19_11_SaldoWirdMinusEineStunde()
    {
        // Korrektur 19.11.: P-ALPHA 6:00 -> 4:00, also 4:00 + 3:00 = 7:00 = 420 min
        var m = Rechne(PlanMoBisDo, t => Ma80Arbeit(t, 420), Ma80Absenz);
        Assert.AreEqual(119 * 60, m.Arbeit); // gearbeitet 119:00
        Assert.AreEqual(2 * Tag, m.Gutschrift);
        Assert.AreEqual(17 * Tag, m.Soll);
        Assert.AreEqual(-60, m.Differenz); // Monatssaldo −1:00
        // Total Monat 135:00 = Arbeit + Gutschrift
        Assert.AreEqual(135 * 60, m.Arbeit + m.Gutschrift);
    }

    [TestMethod]
    public void Ma80_GleitzeitsaldoMitVortrag_VorUndNachKorrektur()
    {
        const int vortrag = 5 * 60; // +5:00 per 31.10.
        var vorher = Rechne(PlanMoBisDo, t => Ma80Arbeit(t, 540), Ma80Absenz);
        var nachher = Rechne(PlanMoBisDo, t => Ma80Arbeit(t, 420), Ma80Absenz);
        Assert.AreEqual(6 * 60, vortrag + vorher.Differenz);  // +6:00
        Assert.AreEqual(4 * 60, vortrag + nachher.Differenz); // +4:00
    }

    [TestMethod]
    public void Ma80_OhneAbsenzEintrag_FehltGutschrift_Saldo_WaereMinus15h()
    {
        // Negativkontrolle: Ohne bewilligte Ferien entsteht ein Minus von 2 × 8:00
        var m = Rechne(PlanMoBisDo, t => Ma80Arbeit(t, 540), _ => null);
        Assert.AreEqual(60 - 2 * Tag, m.Differenz);
    }

    [TestMethod]
    public void Ma60_13Tage_MoDiDo_104h()
    {
        int[] plan = [Tag, Tag, 0, Tag, 0, 0, 0];
        var m = Rechne(plan, t => plan[Arbeitszeit.Wochentag(t)] > 0 ? Tag : 0, _ => null);
        Assert.AreEqual(13, m.Arbeitstage);
        Assert.AreEqual(104 * 60, m.Arbeit);
        Assert.AreEqual(104 * 60, m.Soll);
        Assert.AreEqual(0, m.Differenz);
    }

    [TestMethod]
    public void Ma60_ZusatzbuchungAmMittwoch_PlanfreierTag_ErhoehtSaldoUm4h()
    {
        int[] plan = [Tag, Tag, 0, Tag, 0, 0, 0];
        var m = Rechne(plan, t => plan[Arbeitszeit.Wochentag(t)] > 0 ? Tag : t.Day == 4 ? 240 : 0, _ => null);
        Assert.AreEqual(240, m.Differenz);   // +4:00
    }

    [TestMethod]
    public void Ma100_21Arbeitstage_Mo_bis_Fr_168h()
    {
        int[] plan = [Tag, Tag, Tag, Tag, Tag, 0, 0];
        var m = Rechne(plan, t => Arbeitszeit.Wochentag(t) <= 4 ? Tag : 0, _ => null);
        Assert.AreEqual(21, m.Arbeitstage);
        Assert.AreEqual(168 * 60, m.Arbeit);
        Assert.AreEqual(Arbeitszeit.VollzeitWoche, plan.Sum());
    }

    [TestMethod]
    public void Mawechsel_PensumwechselAm16_11_Sollzeit136h()
    {
        // 100 % (Mo–Fr 480) bis 15.11., ab 16.11. 60 % (Mo–Mi 480)
        int[] vorher = [Tag, Tag, Tag, Tag, Tag, 0, 0];
        int[] nachher = [Tag, Tag, Tag, 0, 0, 0, 0];
        int soll = 0, tage = 0;
        for (var t = new DateOnly(2026, 11, 1); t <= new DateOnly(2026, 11, 30); t = t.AddDays(1))
        {
            var plan = (t < new DateOnly(2026, 11, 16) ? vorher : nachher)[Arbeitszeit.Wochentag(t)];
            var w = Arbeitszeit.Berechne(plan, 0, null);
            soll += w.Soll; if (w.Soll > 0) tage++;
        }
        Assert.AreEqual(17, tage); // 10 + 7 Tage
        Assert.AreEqual(17 * Tag, soll); // 136:00
    }

    [TestMethod]
    public void UnbezahlterUrlaubImMonat_ReduziertSoll_OhneGutschrift()
    {
        // Eine volle Woche (2.–6.11.) unbezahlt bei Mo–Fr-Plan: Soll sinkt um 5 Tage, Saldo bleibt 0.
        int[] plan = [Tag, Tag, Tag, Tag, Tag, 0, 0];
        string? Absenz(DateOnly t) => t.Day is >= 2 and <= 6 ? "Unbezahlter Urlaub" : null;
        var m = Rechne(plan, t => t.Day is >= 2 and <= 6 || Arbeitszeit.Wochentag(t) > 4 ? 0 : Tag, Absenz);
        Assert.AreEqual(16 * Tag, m.Soll);
        Assert.AreEqual(0, m.Gutschrift);
        Assert.AreEqual(0, m.Differenz);
    }
}
