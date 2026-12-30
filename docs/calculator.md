# Calculator

Type a sum or a unit conversion in the main list, such as `12*7` or `5 km in miles`. The result shows as you type. Select its row and press <kbd>↵</kbd> to copy it.

## Work out a sum

Type `12*7`. The calculator row shows the sum as Muỗi understood it, with `84` below.

![The selected Calculator row shows 84 below 12 times 7.](media/steps/calculator-sum.webp "Type `12*7` to see 84.")

| Type | Result |
|---|---|
| `12*7` | 84 |
| `(80+15)/3` | 31.6666666667 |
| `3 × 4 ÷ 2` | 6 |
| `2^3^2` | 512 |
| `20% of 80` | 16 |
| `80 + 10%` | 88 |
| `80 - 10%` | 72 |

Write `*` or `×` to multiply. The letter `x` does not work, so that you can still search for a name such as `1920x1080`. While you are in the middle of a sum, the row keeps the last part that was complete: `(80+15)/` shows 95.

Muỗi writes decimals as your Mac’s region does, and takes a point or a comma when only one reading is possible. Where both are possible, the region decides. With a decimal point, `1.500 + 1` is 2.5. With a decimal comma, it is 1501. Check the sum in the row when you paste numbers from somewhere else.

## Convert a unit

Type one number, its unit, `in` or `to`, and the unit you want. For example, `5 km in miles` gives `3.106856 miles` with a decimal point, or `3,106856 miles` with a decimal comma.

![Calculator shows 3.106856 miles for 5 kilometres.](media/steps/calculator-convert.webp "The result includes the target unit.")

Capital letters do not matter, and most units also work by their full name, such as `kilometres`.

| Kind | Units | Example |
|---|---|---|
| Length | `mm`, `cm`, `m`, `km`, `inches`, `feet`, `yards`, `miles` | `5 km in miles` is 3.106856 miles |
| Weight | `mg`, `g`, `kg`, `t`, `ounces`, `pounds` | `1 lb to kg` is 0.453592 kg |
| Degrees | `c`, `f`, `k` | `30 c to f` is 86 °F |
| Area | `cm2`, `m2`, `km2`, `ha`, `ft2`, `acres` | `1 acre to m2` is 4046.856422 m² |
| Volume | `ml`, `l`, `gal` (US gallon) | `1 gal to l` is 3.785412 L |
| Speed | `m/s`, `km/h`, `mph` | `1 mph in km/h` is 1.609344 km/h |
| Time | `ms`, `s`, `min`, `h`, `d`, `week` | `1 day in h` is 24 h |
| Data | `B`, `kB`, `MB`, `GB`, `TB`, `KiB`, `MiB`, `GiB`, `TiB` | `1 MiB in KiB` is 1024 KiB |

## Copy the result

| Action | Default key |
|---|---|
| Copy what the row shows, with its unit | <kbd>↵</kbd> |
| *Copy result* | <kbd>⇧⌘C</kbd>, or choose it from <kbd>⌘K</kbd> |

An app, a quick link or a feature whose name starts with what you typed stays above the result. Use the arrow keys to reach it.

## Limits

- **Dates and names stay searches.** `2026-12`, `12/26/2026` and `7-zip` show no result. To work one out as a sum, put `=` in front of it or after it: `2026-12=` is 2014.
- **Digits:** whole numbers are exact up to 9,999,999,999,999,999,999. Larger numbers and decimal sums are rounded to 12 significant digits. Unit conversions use separate rounding and may appear in scientific notation.
- **Length:** a sum has at most 64 characters.
- **Not included:** currencies, functions such as `sqrt(4)`, and sums that contain units.
- **No row** means that Muỗi could not work it out, for example because it divides by zero or the two units measure different things.

If the result uses the wrong decimal sign after you changed the region in macOS, quit Muỗi and start it again.

The calculator works on your Mac and sends nothing. Muỗi does not save what you work out, and only copying puts the result on the clipboard. To turn it off, open settings with <kbd>⌘,</kbd> and use the switch of *Calculator* under *Features*. See [Privacy](privacy.md) for what Muỗi reads and stores.
