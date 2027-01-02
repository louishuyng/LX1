# Time Zones

Check a meeting time in 17 cities and UTC. Choose the starting city or UTC
with ← or →. Press ↵ to move through the date (YYYY-MM-DD, from 1970)
and local time (HH:MM, 24-hour clock). Press ↵ to see the destinations.

In LX1 1.6, set **Default source city** in the extension settings to a city
as written in the form, such as **Berlin**. A blank or unknown name starts
at UTC. You can still change the city for a single conversion.

For example, enter **New York**, **2025-07-14**, **17:30**. Ho Chi Minh
City shows **2025-07-15 04:30 +07:00**. The `+1d` tag means the next day
and `-1d` means the previous day. Type a city to filter the list. Press ↵
to copy its name, date, time and UTC offset. Esc returns to the form.

Each clock shows the local time for the meeting, not the current time.
The day face covers 06:00 to 17:59 and the night face covers 18:00 to 05:59.
These are fixed hours, not sunrise and sunset.

If a value is invalid, the form keeps your entries so you can correct it.
If the clock skips the time you enter, choose a valid time. If the clock
shows it twice, the extension lists both UTC times instead of guessing.
Select UTC as the starting zone and enter the one you mean.

## What it uses

The extension uses macOS Ruby (`/usr/bin/ruby`) and the time zone rules
on this Mac. It changes the zone only inside its own process. It reads no
personal files, runs no additional programs and makes no network requests.
LX1 stores the optional default city locally, not the meeting times.
