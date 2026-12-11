using Tempus.Core;

namespace Tempus.Test;

[TestClass]
public class ArbeitszeitTest
{
    [TestMethod]
    [DataRow("2026-12-11")]
    [DataRow("2000-01-01")]
    [DataRow("2099-12-31")]
    public void Datum_ValidDate_ReturnsDateOnly(string input)
    {
        var result = Arbeitszeit.Datum(input);

        Assert.AreEqual(DateOnly.Parse(input), result);
    }

    [TestMethod]
    [DataRow("1999-12-31")]
    [DataRow("2100-01-01")]
    [DataRow("2026-13-01")]
    [DataRow("2026-02-30")]
    [DataRow("11.12.2026")]
    [DataRow("")]
    public void Datum_InvalidDate_TrowsFachfehler(string input)
    {
        Assert.ThrowsExactly<Fachfehler>(() => Arbeitszeit.Datum(input));
    }

    [TestMethod]
    public void Datum_Null_ThrowsFachfehler()
    {
        Assert.ThrowsExactly<Fachfehler>(() => Arbeitszeit.Datum(null));
    }

    // Iso()

    [TestMethod]
    public void Iso_ReturnsDatumInIsoFormat()
    {
        var datum = new DateOnly(2026, 12, 11);

        var result = datum.Iso();

        Assert.AreEqual("2026-12-11", result);
    }

    // Minute()

    [TestMethod]
    [DataRow("08:00", 480)]
    [DataRow("12:30", 750)]
    [DataRow("17:45", 1065)]
    [DataRow("00:00", 0)]
    public void Minute_ValidTime_ReturnsMinutes( string input, int expected)
    {
        var result = Arbeitszeit.Minute(input);

        Assert.AreEqual(expected, result);
    }

    [TestMethod]
    public void Minute_24UhrAsDayEnd_Returns1440()
    {
        var result = Arbeitszeit.Minute("24:00", true);

        Assert.AreEqual(1440, result);
    }

    [TestMethod]
    public void Minute_24UhrWithoutDayEnd_ThrowsFachfehler()
    {
        Assert.ThrowsExactly<Fachfehler>(() => Arbeitszeit.Minute("24:00"));
    }

    [TestMethod]
    [DataRow("25:00")]
    [DataRow("12:60")]
    [DataRow("abc")]
    [DataRow("")]
    public void Minute_InvalidTime_ThrowsFachfehler(string input)
    {
        Assert.ThrowsExactly<Fachfehler>(() => Arbeitszeit.Minute(input));
    }

    [TestMethod]
    public void Minute_Null_ThrowsFachfehler()
    {
        Assert.ThrowsExactly<Fachfehler>(() => Arbeitszeit.Minute(null));
    }

    // Netto()

    [TestMethod]
    [DataRow(480, 1020, 30, 510)]
    [DataRow(480, 720, 0, 240)]
    [DataRow(0, 1440, 60, 1380)]
    [DataRow(800, 900, 15, 85)]
    public void Netto_ValidArbeitszeit_CalculatesNettoTime(
        int von, int bis, int pause, int expected)
    {
        var result = Arbeitszeit.Netto(von, bis, pause);

        Assert.AreEqual(expected, result);
    }

    [TestMethod]
    [DataRow(-1, 600, 0)]
    [DataRow(600, 1500, 0)]
    [DataRow(600, 600, 0)]
    [DataRow(700, 600, 0)]
    [DataRow(480, 600, -1)]
    [DataRow(480, 600, 120)]
    public void Netto_InvalidArbeitszeit_ThrowsFachfehler(
        int von, int bis, int pause)
    {
        Assert.ThrowsExactly<Fachfehler>(
            () => Arbeitszeit.Netto(von, bis, pause));
    }

    // Wochentag()

    [TestMethod]
    [DataRow(2026, 12, 7, 0)]  // Montag
    [DataRow(2026, 12, 8, 1)]  // Dienstag
    [DataRow(2026, 12, 9, 2)]  // Mittwoch
    [DataRow(2026, 12, 10, 3)] // Donnerstag
    [DataRow(2026, 12, 11, 4)] // Freitag
    [DataRow(2026, 12, 12, 5)] // Samstag
    [DataRow(2026, 12, 13, 6)] // Sonntag
    public void Wochentag_ReturnsCorrectDayIndex(
        int jahr, int monat, int tag, int expected)
    {
        var datum = new DateOnly(jahr, monat, tag);

        var result = Arbeitszeit.Wochentag(datum);

        Assert.AreEqual(expected, result);
    }

    // Berechne()

    [TestMethod]
    public void Berechne_NormalDay_CalculatesDifference()
    {
        var result = Arbeitszeit.Berechne(480, 450, null);

        Assert.AreEqual(new Tageswert(480, 480, 450, 0, -30), result);
    }

    [TestMethod]
    public void Berechne_Ferien_ReturnsSollzeitAsGutschriftGutschrift()
    {
        var result = Arbeitszeit.Berechne(480, 0, "Ferien");

        Assert.AreEqual(new Tageswert(480, 480, 0, 480, 0), result);
    }

    [TestMethod]
    public void Berechne_Krankheit_ReturnsSollzeitAsGutschriftGutschrift()
    {
        var result = Arbeitszeit.Berechne(480, 0, "Krankheit");

        Assert.AreEqual(new Tageswert(480, 480, 0, 480, 0), result);
    }

    [TestMethod]
    [DataRow("Unbezahlter Urlaub")]
    [DataRow("Sabbatical")]
    public void Berechne_UnbezahlteAbwesenheit_SetsSollzeitToNull(
        string absenz)
    {
        var result = Arbeitszeit.Berechne(480, 0, absenz);

        Assert.AreEqual(new Tageswert(480, 0, 0, 0, 0), result);
    }

    [TestMethod]
    public void Berechne_Gleitzeitabbau_BehaltSollzeitBei()
    {
        var result = Arbeitszeit.Berechne(480, 0, "Gleitzeitabbau");

        Assert.AreEqual(new Tageswert(480, 480, 0, 0, -480), result);
    }

    [TestMethod]
    public void Berechne_ArbeitWithAbsenz_CalculatesDifferenzCorrectly()
    {
        var result = Arbeitszeit.Berechne(480, 240, "Ferien");

        Assert.AreEqual(new Tageswert(480, 480, 240, 480, 240), result);
    }
}