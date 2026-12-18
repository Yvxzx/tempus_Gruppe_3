using System;
using System.Collections.Generic;
using System.Globalization;
using Tempus.Core;

namespace Tempus.Test;

[TestClass]
public sealed class ArbeitszeitEingabeTests
{

    [TestMethod]
    [DataRow("2026-11-30", 2026, 11, 30)]
    [DataRow("2026-12-01", 2026, 12, 1)]
    [DataRow("2000-01-01", 2000, 1, 1)] // untere Grenze
    [DataRow("2099-12-31", 2099, 12, 31)] // obere Grenze
    [DataRow("2028-02-29", 2028, 2, 29)] // Schaltjahr
    public void Datum_Gueltig_WirdGeparst(string text, int y, int m, int d)
        => Assert.AreEqual(new DateOnly(y, m, d), Arbeitszeit.Datum(text));

    [TestMethod]
    [DataRow("1999-12-31")] // knapp unter Grenze
    [DataRow("2100-01-01")] // knapp über Grenze
    [DataRow("2026-11-31")] // 31.11. existiert nicht
    [DataRow("2026-02-29")] // kein Schaltjahr
    [DataRow("2026-13-01")]
    [DataRow("2026-00-10")]
    [DataRow("abc")]
    [DataRow("")]
    [DataRow("   ")]
    [DataRow("30.11.2026")] // falsches Format
    [DataRow("2026-11-30 ")] // Leerraum
    [DataRow("2026-1-5")] // nicht zweistellig
    public void Datum_Ungueltig_WirftFachfehlerMitVerstaendlicherMeldung(string text)
    {
        var ex = Assert.ThrowsExactly<Fachfehler>(() => Arbeitszeit.Datum(text));
        StringAssert.Contains(ex.Message, "gültiges Datum");
    }

    [TestMethod]
    public void Datum_Null_WirftFachfehler()
    {
        var ex = Assert.ThrowsExactly<Fachfehler>(() => Arbeitszeit.Datum(null));
        StringAssert.Contains(ex.Message, "gültiges Datum");
    }

    [TestMethod]
    public void Iso_Roundtrip_IstKulturunabhaengig()
    {
        var alt = CultureInfo.CurrentCulture;
        try
        {
            CultureInfo.CurrentCulture = new CultureInfo("de-CH");
            Assert.AreEqual("2026-11-05", new DateOnly(2026, 11, 5).Iso());
            CultureInfo.CurrentCulture = new CultureInfo("en-US");
            Assert.AreEqual("2026-11-05", new DateOnly(2026, 11, 5).Iso());
        }
        finally { CultureInfo.CurrentCulture = alt; }
    }

    [TestMethod]
    [DataRow("00:00", 0)]
    [DataRow("08:00", 480)]
    [DataRow("12:30", 750)]
    [DataRow("16:54", 1014)]
    [DataRow("23:59", 1439)]
    public void Minute_Gueltig_LiefertMinutenSeitMitternacht(string text, int erwartet)
        => Assert.AreEqual(erwartet, Arbeitszeit.Minute(text));

    [TestMethod]
    public void Minute_2400_NurAlsTagesendeErlaubt()
    {
        Assert.AreEqual(1440, Arbeitszeit.Minute("24:00", tagesende: true));
        var ex = Assert.ThrowsExactly<Fachfehler>(() => Arbeitszeit.Minute("24:00", tagesende: false));
        StringAssert.Contains(ex.Message, "HH:mm");
    }

    [TestMethod]
    [DataRow("24:01", true)]
    [DataRow("24:01", false)]
    [DataRow("25:00", true)]
    [DataRow("12:60", false)]
    [DataRow("8:00", false)] // HH verlangt zwei Stellen
    [DataRow("0800", false)]
    [DataRow("abc", false)]
    [DataRow("abc", true)]
    [DataRow("", false)]
    [DataRow(" 08:00", false)]
    [DataRow("-1:00", false)]
    public void Minute_Ungueltig_WirftFachfehlerMitFeldHinweis(string text, bool tagesende)
    {
        var ex = Assert.ThrowsExactly<Fachfehler>(() => Arbeitszeit.Minute(text, tagesende));
        StringAssert.Contains(ex.Message, "HH:mm");
    }

    [TestMethod]
    public void Minute_Null_WirftFachfehler()
    {
        var ex = Assert.ThrowsExactly<Fachfehler>(() => Arbeitszeit.Minute(null));
        StringAssert.Contains(ex.Message, "HH:mm");
    }

    [TestMethod]
    [DataRow(480, 720, 0, 240)] // 08:00–12:00
    [DataRow(750, 1014, 0, 264)] // 12:30–16:54
    [DataRow(480, 1014, 30, 504)] // 8:24 netto mit 30 Min Pause
    [DataRow(0, 1, 0, 1)]  // kleinstmögliche Buchung: 1 Minute
    [DataRow(0, 1440, 0, 1440)] // voller Tag
    [DataRow(1320, 1440, 0, 120)] // 22:00–24:00
    [DataRow(480, 481, 0, 1)]
    [DataRow(480, 490, 9, 1)] // Pause = Dauer − 1: gerade noch erlaubt
    public void Netto_Gueltig_BerechnetEndeMinusBeginnMinusPause(int von, int bis, int pause, int erwartet)
        => Assert.AreEqual(erwartet, Arbeitszeit.Netto(von, bis, pause));

    [TestMethod]
    [DataRow(720, 480, 0)] // Ende vor Beginn
    [DataRow(720, 720, 0)] // Dauer 0
    [DataRow(721, 720, 0)] // Dauer −1
    [DataRow(-1, 60, 0)] // Beginn vor Tagesanfang
    [DataRow(0, 1441, 0)] // Ende nach 24:00
    [DataRow(1320, 120, 0)] // 22:00–02:00 (über Mitternacht) ist manuell nicht zulässig
    public void Netto_UngueltigerZeitraum_WirftFachfehler(int von, int bis, int pause)
    {
        var ex = Assert.ThrowsExactly<Fachfehler>(() => Arbeitszeit.Netto(von, bis, pause));
        StringAssert.Contains(ex.Message, "Ende");
    }

    [TestMethod]
    [DataRow(480, 540, -1)] // negative Pause
    [DataRow(480, 540, 60)] // Pause = Dauer
    [DataRow(480, 540, 61)] // Pause > Dauer
    [DataRow(480, 481, 1)]
    public void Netto_UngueltigePause_WirftFachfehler(int von, int bis, int pause)
    {
        var ex = Assert.ThrowsExactly<Fachfehler>(() => Arbeitszeit.Netto(von, bis, pause));
        StringAssert.Contains(ex.Message, "Pause");
    }

    [TestMethod]
    public void Netto_MehrereBuchungenProTag_SummierenSich()
    {
        var summe = Arbeitszeit.Netto(Arbeitszeit.Minute("08:00"), Arbeitszeit.Minute("12:00"), 0)
                  + Arbeitszeit.Netto(Arbeitszeit.Minute("12:30"), Arbeitszeit.Minute("16:54"), 0);
        Assert.AreEqual(504, summe); // 8:24
    }

    [TestMethod]
    [DataRow(2026, 11, 2, 0)] // Montag
    [DataRow(2026, 11, 3, 1)]
    [DataRow(2026, 11, 10, 1)] // Dienstag
    [DataRow(2026, 11, 19, 3)] // Donnerstag
    [DataRow(2026, 11, 28, 5)] // Samstag
    [DataRow(2026, 11, 1, 6)] // Sonntag
    [DataRow(2026, 11, 30, 0)] // Montag (Monatsende)
    [DataRow(2026, 12, 1, 1)] // Dienstag (Monatswechsel)
    public void Wochentag_MontagIstNull_SonntagIstSechs(int y, int m, int d, int erwartet)
        => Assert.AreEqual(erwartet, Arbeitszeit.Wochentag(new DateOnly(y, m, d)));

    [TestMethod]
    public void Vollzeitwoche_Ist40Stunden_Testkonzept_F1_Annahme42h_WeichtAb()
    {
        // Befund: Das Testkonzept (F1) nimmt 42 h / 8:24 pro Tag an, die Software definiert 40 h.
        Assert.AreEqual(2400, Arbeitszeit.VollzeitWoche);
        Assert.AreNotEqual(42 * 60, Arbeitszeit.VollzeitWoche);
    }

    [TestMethod]
    public void Abwesenheitsarten_EnthaltenGenauDieFuenfFachlichenArten()
        => CollectionAssert.AreEquivalent(
            new[] { "Ferien", "Krankheit", "Unbezahlter Urlaub", "Sabbatical", "Gleitzeitabbau" },
            Arbeitszeit.Abwesenheitsarten);
}
