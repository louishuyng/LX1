# Unix Time

Convert one timestamp to UTC, local time on this Mac, Unix seconds and Unix
milliseconds. Choose the format with ← or →, press ↵, enter the timestamp
and press ↵ to convert. The form keeps invalid entries for correction.
Select a row and press ↵ to copy its value. Esc returns to the form.
In versions with list previews, the selected value appears above the
three equivalent timestamps. The tick marks the position within the second:
`-0.001` lands at 999 ms in the second before the epoch. The local badge
shows the UTC offset in whole hours, or **Loc** for a fractional offset.

- **Seconds:** `-0.001` means one millisecond before 1970-01-01T00:00:00Z.
- **Milliseconds:** enter a whole number, such as `1740729600123`.
- **ISO 8601:** use `2025-02-28T15:00:00.123+07:00`. Include seconds and
  end with `Z` or a signed offset up to ±14:00. Use 00–23 for hours and
  00–59 for seconds.

Choose the unit explicitly: `1000` can mean either 1,000 seconds or one
second. Fractional seconds accept up to three digits. Both UTC and local
dates must fall in years 0001–9999.

## What it uses

The extension uses macOS Ruby (`/usr/bin/ruby`) and the Mac’s time zone.
It reads no personal files, saves nothing, runs no additional programs
and makes no network requests.
