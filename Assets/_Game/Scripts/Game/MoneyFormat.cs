namespace ApexBrake.Game
{
    /// <summary>Kısa para biçimi: 0..9999 olduğu gibi; 10 000+ → tek ondalıklı K/M/B (kültürden bağımsız, tamsayı aritmetiği).</summary>
    public static class MoneyFormat
    {
        static readonly string[] Units = { "K", "M", "B", "T" };

        public static string Short(long amount)
        {
            if (amount < 0) return "-" + Short(amount == long.MinValue ? long.MaxValue : -amount);
            if (amount < 10000) return amount.ToString(System.Globalization.CultureInfo.InvariantCulture);
            long divisor = 1000;
            for (int u = 0; u < Units.Length; u++)
            {
                // tenths = round(amount / divisor * 10), yarım yukarı
                long tenths = amount / (divisor / 10);
                long rem = amount % (divisor / 10);
                if (rem * 2 >= divisor / 10) tenths++;
                if (tenths < 10000 || u == Units.Length - 1)
                    return (tenths / 10).ToString(System.Globalization.CultureInfo.InvariantCulture) + "." + (tenths % 10) + Units[u];
                if (divisor > long.MaxValue / 1000) return (tenths / 10) + "." + (tenths % 10) + Units[u];
                divisor *= 1000;
            }
            return amount.ToString(System.Globalization.CultureInfo.InvariantCulture);
        }
    }
}
