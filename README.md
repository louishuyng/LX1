[![BloodPkg](https://bloodpkg.org/badge/louishuyng/muoi.svg)](https://bloodpkg.org/pkg/louishuyng/muoi/)

<p align="center">
  <picture>
    <source media="(max-width: 600px)" srcset="docs/media/hero-narrow.webp">
    <source media="(prefers-reduced-motion: reduce)" srcset="docs/media/hero-still.webp">
    <img src="docs/media/hero.webp" alt="Muỗi: an engraved mosquito stands on its own name and drinks the red out of the letters" width="100%">
  </picture>
</p>

<h1 align="center">Muỗi: a keyboard launcher for macOS</h1>

<p align="center"><b>A mosquito for your Mac. It opens your apps, and kills the one eating your CPU.</b></p>

```sh
brew install --cask louishuyng/muoi/muoi
```

<!-- App frames rendered from 85afb3b539ce740baed814e880f48c03b215dcdd. -->
<p align="center">
  <picture>
    <source media="(max-width: 600px) and (prefers-reduced-motion: reduce)" srcset="docs/media/readme-app-s-still.webp">
    <source media="(prefers-reduced-motion: reduce)" srcset="docs/media/readme-app-still.webp">
    <source media="(max-width: 600px)" srcset="docs/media/readme-app-s.webp">
    <img src="docs/media/readme-app.webp" alt="Muỗi lists the Notes app, note titles and settings together as you type 'not'." width="560">
  </picture>
</p>

<p align="center">Or take the <code>.dmg</code> from the <a href="https://github.com/louishuyng/muoi/releases/latest">latest release</a>. Apple silicon, macOS 15 or later.</p>

<p align="center">Open source, written in <a href="https://blood-lang.org">Blood</a>. A small Raycast alternative.<br><i>Muỗi</i>, or Muoi without the accents, is Vietnamese for mosquito.</p>

<p align="center"><a href="https://muoi.app"><b>muoi.app</b></a> · <a href="https://muoi.app/docs/">Docs</a> · <a href="https://muoi.app/store/">Extension store</a> · <a href="https://github.com/louishuyng/muoi/releases/latest">Download</a></p>

Press a key, type a few letters, and open an app, a file, a note or a link. Muỗi draws its own interface on the GPU, and has no server and no analytics.

**The intro** walks you through your shortcut, where Muỗi looks for files, and what to bring over from Raycast if you have it. Search for *onboarding* to show it again. To change the shortcut, press <kbd>⌘,</kbd>, choose *general*, then *open Muỗi*.

[Features](#what-it-does) · [Speed](#a-million-files-one-key) · [Extensions](#a-store-and-your-own-in-20-lines) · [Compared with Raycast](#compared-with-raycast) · [Privacy](#privacy) · [Docs](https://muoi.app/docs/)

<p align="center"><img src="docs/media/divider-1.svg" alt="" width="100%"></p>

## Find what is eating your Mac

Press <kbd>⌥M</kbd> in any app. The greedy one is at the top. Force quit asks twice, because unsaved work is lost.

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="docs/media/clip-monitor-still.webp">
    <img src="docs/media/clip-monitor.webp" alt="A mosquito drinks from a block that says Chess, 94.3%, until a fist lands on it. ⌥M is pressed, and the monitor in Muỗi lists Safari, Music, Photos and Maps. Chess is gone" width="800">
  </picture>
</p>

## What it does

<table align="left">
  <tr>
    <td width="380" valign="top">
      <picture>
        <source media="(prefers-reduced-motion: reduce)" srcset="docs/media/clip-open-still.webp">
        <img src="docs/media/clip-open.webp" alt="A mosquito drinks from a block that says Music, open. The return key throws it out of the picture, and a drop of blood stays. In Muỗi, three typed letters put Music in the first row" width="100%">
      </picture><br>
      <b>Open an app</b><br>
      Type a few letters, press <kbd>↵</kbd>. Pick something once, and the same letters bring it to the top.
    </td>
  </tr>
</table>
<table align="left">
  <tr>
    <td width="380" valign="top">
      <picture>
        <source media="(prefers-reduced-motion: reduce)" srcset="docs/media/clip-search-still.webp">
        <img src="docs/media/clip-search.webp" alt="A mosquito bites, and 0 matches becomes 8 matches. Muỗi lists all eight for the word notes: an app, a feature, two settings, a note, a folder and two files" width="100%">
      </picture><br>
      <b>Search it all in one list</b><br>
      Apps, settings, actions, links, note names and file names. A wrong letter or a missing accent is fine.
    </td>
  </tr>
</table>
<br clear="all">
<table align="left">
  <tr>
    <td width="380" valign="top">
      <picture>
        <source media="(prefers-reduced-motion: reduce)" srcset="docs/media/clip-clipboard-still.webp">
        <img src="docs/media/clip-clipboard.webp" alt="The return key drops a large picture on a mosquito that drinks from the words paste to Notes. Then the clipboard history in Muỗi shows a picture of a sunset, chosen from what was copied" width="100%">
      </picture><br>
      <b>Find what you copied</b> <kbd>⌥V</kbd><br>
      Text, links, colours and images, pasted into the app you came from. Off until you say yes.
    </td>
  </tr>
</table>
<table align="left">
  <tr>
    <td width="380" valign="top">
      <picture>
        <source media="(prefers-reduced-motion: reduce)" srcset="docs/media/clip-notes-still.webp">
        <img src="docs/media/clip-notes.webp" alt="A fist lands on a mosquito, and the task swat the mosquito is ticked off. Then the note floats in a small window, with that task, one still to do and a flowchart" width="100%">
      </picture><br>
      <b>Write a note</b> <kbd>⌥N</kbd><br>
      Markdown files in a folder you own, floating over other apps if you like. It draws Mermaid flowcharts.
    </td>
  </tr>
</table>
<br clear="all">
<table align="left">
  <tr>
    <td width="380" valign="top">
      <picture>
        <source media="(prefers-reduced-motion: reduce)" srcset="docs/media/clip-calculator-still.webp">
        <img src="docs/media/clip-calculator.webp" alt="Four mosquitoes drink from a block. A swatter hits three of them, and the block says 4 - 3 = 1. In Muỗi, 4 - 3 is typed, and the first row says 1" width="100%">
      </picture><br>
      <b>Calculate and convert</b><br>
      Type <code>80 + 10%</code> or <code>5 km in miles</code>, and the answer shows as you type. <kbd>↵</kbd> copies it.
    </td>
  </tr>
</table>
<table align="left">
  <tr>
    <td width="380" valign="top">
      <picture>
        <source media="(prefers-reduced-motion: reduce)" srcset="docs/media/clip-emoji-still.webp">
        <img src="docs/media/clip-emoji.webp" alt="A mosquito looks into a mirror. At the word cool the mirror shows a face with sunglasses, at love one with hearts for eyes. At muỗi it shows the mosquito itself, and the mosquito flees. Then the emoji page in Muỗi finds a mosquito for the word muỗi" width="100%">
      </picture><br>
      <b>Find an emoji</b><br>
      Type <code>/emoji</code>, then a word in English or Vietnamese, such as <code>muỗi</code>. <kbd>↵</kbd> pastes it.
    </td>
  </tr>
</table>
<br clear="all">
<table align="left">
  <tr>
    <td width="380" valign="top">
      <picture>
        <source media="(prefers-reduced-motion: reduce)" srcset="docs/media/clip-improve-still.webp">
        <img src="docs/media/clip-improve.webp" alt="A mosquito drinks the words i has finish off a block, and I finished takes their place. Then Muỗi shows a whole message rewritten, with its 11 new words marked" width="100%">
      </picture><br>
      <b>Improve the text you selected</b> <kbd>⌥I</kbd><br>
      In any app, with your own ChatGPT plan. It shows what changed and waits for your yes.
    </td>
  </tr>
</table>
<table align="left">
  <tr>
    <td width="380" valign="top">
      <picture>
        <source media="(prefers-reduced-motion: reduce)" srcset="docs/media/clip-ask-still.webp">
        <img src="docs/media/clip-ask.webp" alt="A mosquito drinks from the question why am i itchy?, shakes its head and flies away. ⌘J is pressed, and Muỗi answers: a mosquito bit you" width="100%">
      </picture><br>
      <b>Ask a question</b> <kbd>⌘J</kbd><br>
      With your own ChatGPT plan or a Claude API key. Close Muỗi and it forgets the talk.
    </td>
  </tr>
</table>
<br clear="all">

<table align="left">
  <tr>
    <td width="380" valign="top">
      <picture>
        <source media="(prefers-reduced-motion: reduce)" srcset="docs/media/clip-translate-still.webp">
        <img src="docs/media/clip-translate.webp" alt="A mosquito leans in to bite. “Đừng đốt tôi.” becomes “Don’t bite me.” It pulls back, looks both ways and flies off." width="100%">
      </picture><br>
      <b><a href="docs/translate.md">Translate on your Mac</a></b><br>
      Type <code>/translate</code>, enter your text and press <kbd>↵</kbd> to copy the result.
    </td>
  </tr>
</table>
<table align="left">
  <tr>
    <td width="380" valign="top">
      <picture>
        <source media="(prefers-reduced-motion: reduce)" srcset="docs/media/clip-snippets-still.webp">
        <img src="docs/media/clip-snippets.webp" alt="At the letters ;ty a roll of paper opens under a mosquito and says Thank you for dinner. You were delicious. The snippets page in Muỗi shows that text, and then it stands in a plain text window" width="100%">
      </picture><br>
      <b>Fill in a snippet</b><br>
      Save a text once with a keyword such as <code>;ty</code>. Type the keyword in any app, and it becomes the text.
      That is off until you turn it on. You can also find a snippet by its name and press <kbd>↵</kbd>.
    </td>
  </tr>
</table>
<br clear="all">
<table align="left">
  <tr>
    <td width="380" valign="top">
      <picture>
        <source media="(prefers-reduced-motion: reduce)" srcset="docs/media/clip-functions-still.webp">
        <img src="docs/media/clip-functions.webp" alt="The mosquito runs say-hello Fern and gets a greeting back: Hello, Fern!" width="100%">
      </picture><br>
      <b><a href="docs/functions.md">Run a function</a></b><br>
      Type the script’s name, fill in what it asks for and press <kbd>↵</kbd> to run it.
    </td>
  </tr>
</table>
<table align="left">
  <tr>
    <td width="380" valign="top">
      <picture>
        <source media="(prefers-reduced-motion: reduce)" srcset="docs/media/clip-import-still.webp">
        <img src="docs/media/clip-import.webp" alt="The mosquito imports Thanks and leaves Greeting behind." width="100%">
      </picture><br>
      <b><a href="docs/import.md">Import from Raycast</a></b><br>
      Press <kbd>Space</kbd> to tick or untick a row, then <kbd>↵</kbd> to import. Press <kbd>⌘Z</kbd> to undo before leaving the result.
    </td>
  </tr>
</table>
<br clear="all">
<table align="left">
  <tr>
    <td width="380" valign="top">
      <picture>
        <source media="(prefers-reduced-motion: reduce)" srcset="docs/media/clip-quick-links-still.webp">
        <img src="docs/media/clip-quick-links.webp" alt="The mosquito follows a quick link from my links to Harbor Map." width="100%">
      </picture><br>
      <b><a href="docs/quick-links.md">Save a quick link</a></b><br>
      Type <code>/links</code> and press <kbd>⌘N</kbd>. Give the address a name and press <kbd>⌘↵</kbd> to save it.
    </td>
  </tr>
</table>
<table align="left">
  <tr>
    <td width="380" valign="top">
      <picture>
        <source media="(prefers-reduced-motion: reduce)" srcset="docs/media/clip-google-still.webp">
        <img src="docs/media/clip-google.webp" alt="The mosquito searches Google for tide pools and spots a starfish." width="100%">
      </picture><br>
      <b><a href="docs/google.md">Search Google</a></b><br>
      Type your search and press <kbd>⌘G</kbd> to open Google in your default browser.
    </td>
  </tr>
</table>
<br clear="all">
<table align="left">
  <tr>
    <td width="380" valign="top">
      <picture>
        <source media="(prefers-reduced-motion: reduce)" srcset="docs/media/clip-system-commands-still.webp">
        <img src="docs/media/clip-system-commands.webp" alt="Delete 12 items? The mosquito hits Escape and saves all twelve." width="100%">
      </picture><br>
      <b><a href="docs/system-commands.md">System commands</a></b><br>
      Type <code>trash</code> and press <kbd>⇧⌘⌫</kbd> to review the count. Press <kbd>Esc</kbd> to keep everything.
    </td>
  </tr>
</table>
<table align="left">
  <tr>
    <td width="380" valign="top">
      <picture>
        <source media="(prefers-reduced-motion: reduce)" srcset="docs/media/clip-settings-still.webp">
        <img src="docs/media/clip-settings.webp" alt="The mosquito buzzes louder and louder until someone switches sound off." width="100%">
      </picture><br>
      <b><a href="docs/settings.md">Find a setting</a></b><br>
      Press <kbd>⌘,</kbd>, type <code>sound</code> and press <kbd>↵</kbd> to jump to the setting.
    </td>
  </tr>
</table>
<br clear="all">
<table align="left">
  <tr>
    <td width="380" valign="top">
      <picture>
        <source media="(prefers-reduced-motion: reduce)" srcset="docs/media/clip-look-and-sound-still.webp">
        <img src="docs/media/clip-look-and-sound.webp" alt="The mosquito lights up when Glow turns on." width="100%">
      </picture><br>
      <b><a href="docs/look-and-sound.md#choose-a-background">Light the edges of Glass</a></b><br>
      In <i>look</i>, choose <i>glass</i> for the background, then turn on <i>glow</i> to see the change.
    </td>
  </tr>
</table>
<table align="left">
  <tr>
    <td width="380" valign="top">
      <picture>
        <source media="(prefers-reduced-motion: reduce)" srcset="docs/media/clip-resize-still.webp">
        <img src="docs/media/clip-resize.webp" alt="The mosquito stretches as the size changes from 560 × 520 to 720 × 600 pt." width="100%">
      </picture><br>
      <b><a href="docs/look-and-sound.md#size-the-window">Size the window</a></b><br>
      In <i>look</i> → <i>window size</i>, choose <i>custom…</i> and drag a corner. Press <kbd>↵</kbd> to save or <kbd>Esc</kbd> to cancel.
    </td>
  </tr>
</table>
<br clear="all">
<table align="left">
  <tr>
    <td width="380" valign="top">
      <picture>
        <source media="(prefers-reduced-motion: reduce)" srcset="docs/media/clip-shortcuts-still.webp">
        <img src="docs/media/clip-shortcuts.webp" alt="The mosquito jumps from ⌥V to ⌥M. That shortcut is taken, so it bounces back." width="100%">
      </picture><br>
      <b><a href="docs/settings.md#change-a-shortcut">Check a shortcut</a></b><br>
      Select a row in <i>shortcuts</i> and press <kbd>↵</kbd>. Muỗi can’t detect every conflict. For a shortcut under <i>from any app</i>, switch to another app and try it. If both apps respond or Muỗi doesn’t, choose different keys.
    </td>
  </tr>
</table>
<table align="left">
  <tr>
    <td width="380" valign="top">
      <picture>
        <source media="(prefers-reduced-motion: reduce)" srcset="docs/media/clip-whats-new-still.webp">
        <img src="docs/media/clip-whats-new.webp" alt="The mosquito sleeps while Muỗi 0.9 becomes 1.0, then a page shows what is new" width="100%">
      </picture><br>
      <b>Updates while you sleep</b><br>
      A new version installs itself while nobody uses Muỗi, and shows what it brought. You can turn that off.
    </td>
  </tr>
</table>
<br clear="all">

<details>
<summary><b>Every feature and its key</b></summary>

| | What it does | How |
|---|---|---|
| **Search** | One list for apps, features, settings, actions, quick links, extensions, note names and files. Pick something once, and the same letters bring it to the top. Forgives a wrong letter, and finds Vietnamese with accents, without them, or typed with the input method off: `howpj ddoongf` finds *hợp đồng* | Type, press <kbd>↵</kbd> |
| **Files** | Finds files and folders by name, without accents and with a wrong letter. The list shows the best few, <kbd>⌘F</kbd> shows all of them with filters for date, type and folder. Looks only where you let it | Type a name, press <kbd>↵</kbd> or <kbd>⌘F</kbd> |
| **Favorites** | Keeps the apps you choose at the top | <kbd>⌘P</kbd> |
| **Monitor** | CPU, memory and disk by app, with filters | <kbd>⌥M</kbd> from any app, or type `/monitor` |
| **Force quit** | Ends an app that hangs, after asking twice | <kbd>⌃⇧Q</kbd>, twice |
| **System commands** | Locks the screen, puts the Mac to sleep, opens the Trash or empties it. Asks before it empties anything | Type `lock screen`, `sleep` or `trash`, then <kbd>↵</kbd>. On *Trash*, <kbd>⇧⌘⌫</kbd> empties it |
| **Clipboard** | Finds text, links, colours and images you copied, and pastes them into the app you came from. Off until you say yes | <kbd>⌥V</kbd> from any app, or type `/clipboard` |
| **Emoji** | Finds emoji and symbols in English or Vietnamese, with or without accents. Keeps the last 16 you pasted and lets you choose a skin tone in settings | Type `/emoji`, then <kbd>↵</kbd> to paste, <kbd>⇧⌘C</kbd> to copy, or <kbd>Tab</kbd> to change groups |
| **Calculator** | Works out a sum or converts a unit while you type, and copies the answer | Type `80 + 10%` or `5 km in miles`, then <kbd>↵</kbd> |
| **Improve** | Rewrites the text you selected in any app with your own ChatGPT plan, shows what changed, and replaces it when you agree | Select text, then <kbd>⌥I</kbd> |
| **Ask** | Answers a question in the panel, with your own ChatGPT plan or a Claude API key. Closing Muỗi forgets the talk | Type it, then <kbd>⌘J</kbd> or click its tab |
| **Translate** | Translates typed or selected text on your Mac. Search source languages with <kbd>⌘1</kbd> or target languages with <kbd>⌘2</kbd>. Press <kbd>↵</kbd> to copy the result | Type `/translate` or use <kbd>⌥T</kbd> if available |
| **Notes** | Markdown notes, saved as files in a folder you own, on a page or in a small window that floats over other apps. Draws tasks, code and Mermaid flowcharts | <kbd>⌥N</kbd> from any app, or type `/notes` |
| **Quick links** | Opens a site, a file or a place in an app by a name you choose, with the text you type after it filled in. Imports the file Raycast exports | Type `/links`, then <kbd>⌘N</kbd> |
| **Snippets** | Find a saved reply, address or signature by name or keyword. Press <kbd>↵</kbd> to paste it into the app you came from. Turn on *fill in while you type*, and typing its keyword in any app becomes the text | Type `/snippets`, then <kbd>⌘N</kbd> |
| **Extensions** | Lists, pages and forms from small programs in any language. Install one from the store with <kbd>↵</kbd>, or write your own. Each can have its own shortcut, and can be turned off in settings | Type its name, `/extensions` or `/store` |
| **Import from Raycast** | Preview quick links, snippets or a folder of scripts. Press <kbd>↵</kbd> to bring over what you ticked. Undo with <kbd>⌘Z</kbd> before leaving the result. Scripts stay where they are | Type `import from Raycast` or open *general* in settings |
| **Functions** | Runs a script of your own by its name, asks for what it needs and shows what it prints. Reads the same header as Raycast's Script Commands. [Write a function](docs/functions.md) | Type its name, `new function` or `/functions` |
| **Google** | Searches what you typed in your default browser | Type, then <kbd>⌘G</kbd> or click its tab |
| **[Look and sound](docs/look-and-sound.md)** | Preview five themes, fonts, app icons and the mosquito. Choose full or compact, turn off the compact pour or mute sounds. | <kbd>⌘,</kbd> |
| **Settings** | Turns each feature on or off and changes every shortcut | <kbd>⌘,</kbd> |
| **Updates** | Installs a new version while nobody uses Muỗi, and shows what it brought | On its own, or off in settings |

</details>

## The film

https://github.com/user-attachments/assets/83de4dc1-f3ac-42cf-8327-7f8953a931c4

<p align="center"><sub>18 seconds. The film has sound and starts muted. No player here? <a href="docs/media/muoi-film.mp4">Open the file</a>.</sub></p>

<p align="center"><img src="docs/media/divider-2.svg" alt="" width="100%"></p>

## A million files, one key

<p align="center">
  <picture>
    <source media="(max-width: 600px) and (prefers-reduced-motion: reduce)" srcset="docs/media/search-chart-narrow-still.svg">
    <source media="(max-width: 600px)" srcset="docs/media/search-chart-narrow.svg">
    <source media="(prefers-reduced-motion: reduce)" srcset="docs/media/search-chart-still.svg">
    <img src="docs/media/search-chart.svg" alt="Bar chart of one search in a million files, middle of all runs. Muỗi 1.7 ms, fzf with its list ready 1,031 ms, fd 1,785 ms, fd and fzf together 2,901 ms" width="100%">
  </picture>
</p>

Muỗi keeps the names of your files in memory and searches them on every key. Of 100 keys, 99 take under 9 ms. It also put the right file first in 41 of 48 searches with typos and missing accents, where fzf did so in 31.

It pays for that: about 104 MB of memory for a million files, and a first read that took between 3 and 25 s. fd and fzf are made for the terminal, need no index, and start a new process for each search here. So this compares ways to answer while you type, not the tools. Spotlight, Raycast and Alfred are not measured.

<sub>Muỗi 1.0.0, Apple M3 Pro, 36 GB, macOS 26.6.2, on power, 26 December 2026. The Mac was busy, which slows every tool here. Made-up files from a fixed seed. Muỗi: 12,420 keys, the search and the file dates, without drawing. fd 10.5.2 and fzf 0.76.0: 48 runs, warm disk cache. <a href="bench/file-search/README.md">Method, commands and raw results</a>.</sub>

<details>
<summary><b>All the numbers</b></summary>

| 1,000,004 files and folders | Muỗi | fd | fzf, list ready | fd + fzf | find |
|---|---|---|---|---|---|
| One search, middle | **1.7 ms** | 1,785 ms | 1,031 ms | 2,901 ms | 75,442 ms |
| One search, 95 of 100 are faster than | **5.6 ms** | 3,078 ms | 2,589 ms | 4,498 ms | not enough runs |
| Right file first, of 48 searches | **41** | does not rank | 31 | 31 | does not rank |
| Right file in the first five | **43** | does not rank | 38 | 38 | does not rank |
| Ready after start | 3 to 25 s | **at once** | needs a list | **at once** | **at once** |
| Memory while it waits | 104 MB | **0** | **0** | **0** | **0** |

find: 5 runs, because one takes a minute.

**The list of everything else** is a different test. In Muỗi 1.0.0 the right row came first in all [206 searches](bench/search/README.md), with typos and Vietnamese among them. 36 of the 206 were written after the order was done, before anyone saw a result. The project's own tester wrote them all, so they are not real use.

With 250 apps, 50 links and 500 notes, the list is ready in about 0.3 ms in the middle, and in under 0.5 ms for 95 of 100 keys. Muỗi 1.0.0, Apple M3 Pro, 26 December 2026, in use while it was measured, without drawing and without files.

</details>

## A store, and your own in 20 lines

Type `/store`, choose an extension and press <kbd>↵</kbd>. A person reads each one before it gets in, and the list is signed, so Muỗi installs only what the store holds. Each can have its own shortcut. In settings you turn one off, or stop it from updating on its own.

The [store opens with three](extensions/): *Blood Rush*, a typing test where the blood runs out as your time does, *Ports*, which stops what listens on a port, and *Homebrew*, which lists what you installed with it. Raycast has more than 3,000. Yours could be the fourth.

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="docs/media/clip-extensions-still.webp">
    <img src="docs/media/clip-extensions.webp" alt="A mosquito types bzzz bzzz bzzz with its beak. Then the store in Muỗi shows Blood Rush, a typing test, with Homebrew and Ports below it in the list" width="800">
  </picture><br>
  <sub><i>Blood Rush</i> in the store. <kbd>↵</kbd> installs it.</sub>
</p>

An extension is a small program in any language that prints JSON. Muỗi draws it in your theme and font. This one lists what listens on your ports, and <kbd>↵</kbd> opens it in the browser. Both files, whole, in `~/.config/muoi/extensions/my-ports`:

`muoi.json`

```json
{
  "muoi": 1,
  "id": "my-ports",
  "title": "My Ports",
  "run": ["/usr/bin/ruby", "ports.rb"]
}
```

`ports.rb`

```ruby
require "json"
$stdout.sync = true
$stdin.each_line do |line|
  event = JSON.parse(line)
  if event["on"] == "pick"
    puts({ do: "open", link: "http://localhost:#{event["id"]}" }.to_json)
  elsif event["on"] == "open"
    rows = `/usr/sbin/lsof -nP -iTCP -sTCP:LISTEN`.lines.drop(1).map(&:split)
    found = rows.to_h { |row| [row[8][/\d+$/], row[0]] }
    items = found.map { |port, name| { id: port, title: "#{port} #{name}" } }
    puts({ show: "list", title: "my ports", items: items,
           actions: [{ id: "open", title: "open in browser" }] }.to_json)
  end
end
```

To give yours to other people, run `make extension id=my-tool` and follow [Publish an extension](docs/publish-an-extension.md). [Write an extension](docs/extensions.md) says what a program can show. Claude Code or Codex can write it with you, once you [add the skills](docs/skills.md).

For one script that only needs an answer or two, a [function](docs/functions.md) is less work.

An extension runs as you, so it can read your files and go online. Installing from the store is your yes. For one you add yourself, Muỗi shows the command and asks first, and asks again when its files change. Install only what you trust.

<p align="center"><img src="docs/media/divider-3.svg" alt="" width="100%"></p>

## Compared with Raycast

Raycast does more, and most of it is free. Muỗi is for you if you want something smaller that you can read and change. You can run both.

| | Muỗi 1.1 | Raycast |
|---|---|---|
| **Price** | Free | [Free, or Pro at $10 a month or $96 a year](https://www.raycast.com/pricing) |
| **Source code** | Open, MIT | [Extensions are open](https://github.com/raycast/extensions) |
| **Extensions** | Three in the store on day one, or your own in any language | [More than 3,000](https://www.raycast.com/pricing), in the free plan |
| **File search** | By name, in your home folder or only in folders you choose | [By name or by content](https://manual.raycast.com/file-search) |
| **Calculator** | Type a sum or unit conversion, then press <kbd>↵</kbd> to copy the result | [In the free plan](https://www.raycast.com/pricing) |
| **Snippets** | Built in | [In the free plan](https://www.raycast.com/pricing) |
| **Window management** | No | [In the free plan](https://www.raycast.com/pricing) |
| **Quick links** | Built in, with import from Raycast | [Built in](https://manual.raycast.com/quicklinks) |
| **Notes** | Markdown files in your own folder | [Free, with no limit on how many](https://manual.raycast.com/notes). Sync needs Pro |
| **Clipboard history** | The last 100, 300 or 1,000 items | [Up to 3 months free, longer with Pro](https://manual.raycast.com/clipboard-history) |
| **Force quit** | Built in | [Built in](https://manual.raycast.com/applications) |
| **CPU and memory by app** | Built in, with disk | [With an extension](https://www.raycast.com/rolandleth/kill-process) |
| **AI** | With your own ChatGPT plan. *Ask* also takes a Claude API key | [Its built-in AI needs Pro](https://manual.raycast.com/ai), and can use [your Claude or ChatGPT plan](https://manual.raycast.com/ai/bring-your-own-subscription) |
| **Themes** | Five, free | [Your own with Pro](https://manual.raycast.com/themes) |
| **Runs on** | macOS 15 or later, Apple silicon | [Version 2 needs macOS 26 and Apple silicon](https://www.raycast.com/new). Also on [Windows and iOS](https://manual.raycast.com/notes) |

<sub>Checked on Raycast's own pages on 26 December 2026. Muỗi is not affiliated with Raycast.</sub>

## Privacy

- Muỗi has no server, no account of its own and no analytics.
- The search list never shows what is in your clipboard or your notes, or an action that deletes.
- Your notes, clipboard history and what Muỗi learns stay on your Mac. Clipboard history is off until you turn it on, and it is not encrypted.
- Muỗi hears the keys you press in other apps only if you let snippets fill in while you type. That is off by default, stays in memory, and is never saved or sent.
- Text goes to an AI only when you use *improve* or *ask*: to OpenAI under your ChatGPT plan, or from *ask* to Anthropic with your API key.
- Every 15 minutes while running, Muỗi asks GitHub for a new version. You can turn that off. It asks GitHub for the store's list when you open the store, and once a day while you have something from it.

[Everything it reads, sends and stores](docs/privacy.md) fits on one page. [Security](SECURITY.md) says what Muỗi trusts and how to report a problem.

## Contribute

Bugs, fixes and features are welcome. [CONTRIBUTING.md](CONTRIBUTING.md) takes you from a fresh clone to a pull request, and [Add a feature](docs/adding-a-feature.md) lists the steps. To build it yourself, run `make install`.

## License

[MIT](LICENSE). No mosquito was harmed in the film. The hand is another story.
