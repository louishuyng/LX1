# 1. Extensions describe screens, and Muỗi draws them

- **Status:** accepted by Louis Huy Nguyen on 2026-12-25. Built the day after. [Write an extension](../extensions.md) describes the result.
- **Scope:** how people add features without changing Muỗi's source. Sharing and a store are out of scope.

## Context

People need more than a list of results: forms, detail pages and several steps. Muỗi must stay fast and look like one app. pkg/ui draws natively and has no web view.

## Decision

An extension is a separate process in any language. It reads one JSON object a line and writes one JSON object a line. Each object it writes describes a screen: a list, a page or a form. Muỗi draws the screen with its own parts. The extension sends no colours, sizes or positions.

- Every extension is a folder with a `muoi.json` file. Its program may print a screen and exit, or stay alive while its screen is open. Both use the same JSON.
- Muỗi filters lists itself, so typing never waits for an extension.
- All extensions belong to one `Feature` case. Built-in features stay in the enum, where the compiler checks them.
- Muỗi skips fields it does not know. It refuses a screen it does not know and keeps the one before it.

## Alternatives

- **Web views:** authors get more freedom, but each extension looks different, and Muỗi has to ship and maintain a web view.
- **Plugins inside the app:** they start fastest, but a crash takes the launcher down, and authors must write Blood.
- **Features only in Muỗi's source:** every idea waits for a release and a review.

## Consequences

- Themes, fonts and shortcuts work in every extension without work from its author.
- Authors cannot draw a new kind of interface. A missing part is added to Muỗi once, for everyone.
- An extension can do anything its user can do, such as read files and use the network. Muỗi cannot stop it. Muỗi shows the command and asks before the first run and after each change to the files.
- macOS would let an extension use the permissions granted to Muỗi. Muỗi therefore starts it with `responsibility_spawnattrs_setdisclaim`, a call that Apple does not document. With it, a test program reports that it has no Accessibility.

## Evidence

A trial extension in Python showed four screens from one process on an Apple M3 Pro. The first screen took 35 to 48 ms and later ones about 0.1 ms. Later tests with the finished feature: a program that hangs is ended after five seconds with all it started, and one that sends 1,000 rows without a pause does not slow the panel.

## When to look at this again

Three real extensions need something that lists, pages and forms cannot show.
