"""The extension gallery. The samples are site copy, never code to run at build time."""
import json

from markdown import code_block
from screen import draw, hints


AT = "/components/"
ABOUT = "Build an LX1 extension with JSON lines. Copy a screen, follow an action or draw a treemap with Small Storage."
STORAGE = "extensions/_storage/main.rb"


def panel(title, body, keys="esc back"):
    return (f'<div class="ground"><div class="panel"><div class="ph">{title}</div>'
            f'<div class="pb">{body}</div><div class="pf">{hints(keys)}</div></div></div>')


def line(text):
    wire = json.dumps(json.loads(text), ensure_ascii=False, separators=(",", ":"))
    return code_block(text, "json", wire)


def chart_markers():
    # The preview and the copyable reply share the same nine silhouettes.
    marks = [
        ("Diamond", [6, 0, 12, 6, 6, 12, 0, 6]),
        ("Square", [1, 1, 11, 1, 11, 11, 1, 11]),
        ("Triangle", [6, 0, 12, 11, 0, 11]),
        ("Circle", []),
        ("Plus", [0, 4, 4, 4, 4, 0, 8, 0, 8, 4, 12, 4, 12, 8, 8, 8, 8, 12, 4, 12, 4, 8, 0, 8]),
        ("Chevron", [0, 1, 6, 6, 12, 1, 12, 6, 6, 12, 0, 6]),
        ("Down triangle", [0, 1, 12, 1, 6, 12]),
        ("Hexagon", [0, 6, 3, 1, 9, 1, 12, 6, 9, 11, 3, 11]),
        ("Bar", [0, 3, 12, 3, 12, 9, 0, 9]),
    ]
    labels, shapes = [], []
    for i, (name, points) in enumerate(marks):
        role = f"series{i + 1}"
        x, y = 6 + i % 3 * 96, 6 + i // 3 * 26
        mark = dict(id=role, x=x, y=y, w=12, h=12, fill=role)
        if points:
            mark.update(kind="path", points=[round(n / 12, 4) for n in points])
            symbol = f'<polygon points="{" ".join(map(str, points))}"/>'
        else:
            mark.update(radius=6)
            symbol = '<circle cx="6" cy="6" r="6"/>'
        labels.append(f'<span><svg viewBox="0 0 12 12" role="img" aria-label="{name}">{symbol}</svg>{role}</span>')
        shapes.extend([mark, dict(id=f"label{i}", kind="text", x=x + 18, y=y - 4, w=68, h=20, text=role, fill="text")])
    rows = ",\n      ".join(json.dumps(shape) for shape in shapes)
    reply = """{
  "show": "page", "id": "key", "title": "Chart markers",
  "parts": [{"kind": "canvas", "id": "legend", "h": 80,
    "shapes": [
      %s
    ]
  }]
}""" % rows
    return '<div class="series-key">' + "".join(labels) + "</div>", reply


def gallery(read, repo, icon, still):
    heads, examples = [], []

    def example(anchor, name, intro, sample, steps, preview=None, extra=""):
        heads.append([anchor, name])
        if preview is None:
            preview = draw(json.loads(sample))
        flow = "".join(f'<div><dt>{trigger}</dt><dd>{reply}</dd><dd>{result}</dd></div>'
                       for trigger, reply, result in steps)
        examples.append(f"""
<section aria-labelledby="{anchor}">
<h2 id="{anchor}"><a href="#{anchor}">{name}</a></h2>
<p>{intro}</p>
<div class="pair"><div class="preview">{preview}</div>{line(sample)}</div>
<div class="labels" aria-hidden="true"><span>Trigger</span><span>Reply</span><span>Result</span></div>
<dl class="steps">{flow}</dl>
{extra}
</section>""")

    example("list", "List", 'Use stable row ids. LX1 filters titles, notes and extra <code>words</code> locally.',
            """{
  "show": "list", "id": "all", "title": "Projects",
  "items": [
    {"id": "sea", "title": "Sea", "note": "Huế", "tag": "Live"},
    {"id": "bay", "title": "Bay", "note": "Hà Nội"}
  ],
  "actions": [{"id": "read", "title": "Read"}],
  "n": 1
}""", [
        ('Launch the extension.', 'Read <code>{"on":"open","n":1}</code>. Send the list above.', 'LX1 selects Sea.'),
        ('Type “Bay”.', 'No event. LX1 narrows the list.', 'Only Bay remains. Clear the search to see both rows.'),
        ('Press ↵ on Sea.', 'On <code>pick</code> with <code>id: sea</code> and <code>action: read</code>, send the <a href="#page">page</a>.', 'Sea opens above the list.'),
    ])

    example("title-runs", "Marked titles", 'Put the complete name in <code>title</code>. Join up to 32 runs to match it byte for byte. '
            'Keep each letter with its accents. Use a role such as <code>accent</code> and bold for emphasis.',
            """{
  "show": "list", "id": "results", "title": "Case Converter",
  "items": [
    {"id": "camel", "title": "httpServer24", "note": "camelCase",
     "icon": "text", "mark": "aB", "titleRuns": [
       {"text": "http"},
       {"text": "S", "tone": "accent", "bold": true},
       {"text": "erver24"}
     ]},
    {"id": "snake", "title": "http_server24",
     "note": "snake_case", "icon": "text", "mark": "a_b"}
  ],
  "actions": [{"id": "copy", "title": "Copy",
               "does": {"copy": "{title}"}}]
}""", [
        ('Type “httpS”.', 'LX1 searches the plain title, not the mark.', 'The S in httpServer24 stands out. VoiceOver reads the title and the emphasis.'),
        ('Press ↵ on the first row.', 'LX1 copies <code>{title}</code> without a <code>pick</code>.', 'The clipboard holds “httpServer24”, even if the runs don’t match and LX1 shows plain text.'),
    ], panel("Case Converter", """<div class="pr on"><b class="letters" aria-hidden="true">aB</b><div>http<strong>S</strong>erver24</div><span>camelCase</span></div>
<div class="pr"><b class="letters" aria-hidden="true">a_b</b>http_server24<span>snake_case</span></div>""", "↵ Copy · ⌘K Actions"))

    example("mark", "Clock marks", 'Replace a row icon with up to four characters or a still 32 × 32 canvas. '
            'Use <code>day</code> or <code>night</code> for the face and <code>text</code> for the hands. '
            'LX1 adjusts the hands for at least 3:1 contrast. Keep the time in the note for VoiceOver.',
            """{
  "show": "list", "id": "cities", "title": "Time Zones",
  "items": [
    {"id": "utc", "title": "UTC", "note": "09:00",
     "icon": "clock", "mark": {
       "kind": "canvas", "id": "utc", "box": [32,32],
       "shapes": [
         {"id": "face", "kind": "box", "fill": "day",
          "x": 1, "y": 1, "w": 30, "h": 30, "radius": 15},
         {"id": "hands", "kind": "line", "fill": "text",
          "w": 32, "h": 32, "width": 2,
          "points": [0.25,0.5, 0.5,0.5, 0.5,0.125]}
       ]
     }},
    {"id": "east", "title": "UTC+12", "note": "21:00",
     "icon": "clock", "mark": {
       "kind": "canvas", "id": "east", "box": [32,32],
       "shapes": [
         {"id": "face", "kind": "box", "fill": "night",
          "x": 1, "y": 1, "w": 30, "h": 30, "radius": 15},
         {"id": "hands", "kind": "line", "fill": "text",
          "w": 32, "h": 32, "width": 2,
          "points": [0.25,0.5, 0.5,0.5, 0.5,0.125]}
       ]
     }}
  ],
  "actions": [{"id": "copy", "title": "Copy time",
               "does": {"copy": "{note}"}}]
}""", [
        ('Open the list.', 'Send the shapes inline. No files or <code>draw</code> messages.', 'LX1 draws up to 24 visible marks. An invalid mark or one over 8 shapes or 1 KiB falls back to the icon.'),
        ('Press ↓, then ↵.', 'The row keeps focus. LX1 copies its note.', 'The clipboard holds “21:00”.'),
    ], panel("Time Zones", """<div class="pr on"><svg width="32" viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="15" fill="#ffd688" stroke="none"/><path d="M8 16H16V4" stroke="#18191d"/></svg>UTC<span>09:00</span></div>
<div class="pr"><svg width="32" viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="15" fill="#234c8e" stroke="none"/><path d="M8 16H16V4" stroke="#ffffff"/></svg>UTC+12<span>21:00</span></div>""", "↵ Copy time · ⌘K Actions"))

    example("row-detail", "Row details", 'Use <code>item.page.parts</code> to replace the selected row’s text or image with a still preview. '
            'Keep <code>text</code> for VoiceOver and older versions. The facts stay visible.',
            """{
  "show": "list", "id": "results", "title": "Unix Time",
  "items": [
    {"id": "ms", "title": "123 ms", "page": {
      "text": "123 milliseconds into the second",
      "facts": [{"name": "Seconds", "value": "0.123"}],
      "parts": [{"kind": "canvas", "id": "ms",
        "h": 32, "box": [300,32], "shapes": [
          {"id": "axis", "kind": "line", "fill": "muted",
           "w": 300, "h": 32, "points": [0,0.5, 1,0.5]},
          {"id": "tick", "kind": "line", "fill": "accent",
           "x": 35.9, "w": 2, "h": 32, "width": 3,
           "points": [0.5,0, 0.5,1]}
        ]}]
    }},
    {"id": "s", "title": "1 s", "page": {"text": "One second"}}
  ],
  "actions": [{"id": "copy", "title": "Copy",
               "does": {"copy": "{title}"}}]
}""", [
        ('Move ↓ then ↑, or use ⌃J then ⌃K by default.', 'LX1 switches the preview locally. No files, nested lists, clicks, focus or <code>draw</code> in the detail.', '“One second” gives way to a tick at 123 ms. VoiceOver reads the text and facts.'),
        ('Press ⌘K or ↵.', 'The menu and first action still belong to the row.', 'Choosing Copy puts “123 ms” on the clipboard.'),
    ], panel("Unix Time", """<div class="row-detail"><div><div class="pr on">123 ms</div><div class="pr">1 s</div></div>
<div><svg class="plot" viewBox="0 0 300 32" role="img" aria-label="123 milliseconds into the second"><path d="M0 16H300" stroke="var(--sub)"/><path d="M36.9 0V32" stroke="var(--tint)" stroke-width="4"/></svg>
<div class="pr">Seconds<span>0.123</span></div></div></div>""", "↵ Copy · ⌘K Actions"))

    example("search", "Search and paging", 'Use <code>filter: program</code> only when your program must search. '
            'Set <code>more</code> on each page except the last.',
            """{
  "show": "list", "id": "places", "title": "Places",
  "filter": "program", "more": true,
  "items": [{"id": "40", "title": "Huế", "tag": "VN"}],
  "n": 3
}""", [
        ('Type “huế” and pause for 120 ms.', 'On <code>search</code> with <code>text: huế</code> and <code>n: 3</code>, return the matching list above.', 'Old rows stay visible until the reply arrives.'),
        ('Reach the last 20 rows.', 'On <code>more</code> with <code>after: 40</code>, the query and <code>n: 4</code>, send the line below.', 'Row 41 joins the list. The same id replaces a row. Add <code>gone: true</code> to remove it.'),
    ], extra=line("""{
  "show": "list", "id": "places", "add": true, "n": 4,
  "items": [{"id": "41", "title": "Huế Station"}]
}"""))

    example("grid", "Grid", 'Set <code>grid</code> to <code>small</code>, <code>medium</code> or <code>large</code>. '
            'Use colour swatches or local images for the tiles.',
            """{
  "show": "list", "id": "inks", "title": "Inks",
  "grid": "medium",
  "items": [
    {"id": "a", "title": "Clay", "color": "#ff9b7f"},
    {"id": "b", "title": "Sand", "color": "#fff0cf"},
    {"id": "c", "title": "Tide", "color": "#90d4de"}
  ],
  "actions": [{"id": "copy", "title": "Copy name",
               "does": {"copy": "{title}"}}]
}""", [
        ('Move right to Sand.', 'No event. LX1 moves the selection.', 'Sand takes the highlight.'),
        ('Press ↵.', 'LX1 expands <code>{title}</code> locally. No <code>pick</code>.', 'The clipboard holds “Sand”. The grid stays open.'),
    ], panel("Inks", '<div class="swatches"><span>Clay</span><span>Sand</span><span>Tide</span></div>', "↵ Copy name · esc back"))

    example("page", "Page and facts", 'Write the story in Markdown and put values in <code>facts</code>. '
            'For a side preview, nest <code>text</code> and <code>facts</code> in a list row’s <code>page</code>.',
            """{
  "show": "page", "id": "info", "title": "Sea",
  "text": "**Survey** is ready for review.",
  "facts": [
    {"name": "City", "value": "Huế"},
    {"name": "Files", "value": "12"}
  ],
  "n": 2
}""", [
        ('Pick Read on the <a href="#list">list</a>.', 'Return this page with the request number.', 'A new id opens a page. Reuse an earlier id to update it and dismiss the screens above it.'),
        ('Press Esc.', 'LX1 sends <code>{"on":"back","screen":"all"}</code>. No reply needed.', 'The project list is already back.'),
    ])

    example("code-marks", "Code warnings", 'Count fenced blocks and source lines from 1, before wrapping. '
            'The paragraph just before the block must match <code>label</code>, one space and <code>detail</code> exactly. '
            'LX1 replaces that paragraph with one warning. A mismatch leaves the plain text intact.',
            r"""{
  "show": "page", "id": "result", "title": "Valid JSON",
  "text": "Repeated key: port. Both values kept.\n\n```json\n{\n  \"port\": 5000,\n  \"port\": 1e+2\n}\n```",
  "codeMarks": [
    {"block": 1, "lines": [2,3], "tone": "warning",
     "label": "Repeated key: port.",
     "detail": "Both values kept."}
  ],
  "actions": [{"id": "pretty", "title": "Copy formatted"}]
}""", [
        ('Open the page.', 'Use up to 16 warnings and 64 marked lines.', 'The gutter connects lines 2 and 3. VoiceOver reads the warning once, then the line numbers and code.'),
        ('Click Copy on the block or press ⌃⌘C.', 'LX1 copies the source locally.', 'Both keys and <code>1e+2</code> survive. No warning or line numbers come along.'),
        ('Press ↵ for Copy formatted.', 'On <code>pick</code> for <code>pretty</code>, send <code>do: copy</code> with the full formatted text.', 'The clipboard gets the whole result even if you show only the first 40 lines.'),
    ], panel("Valid JSON", """<div class="pp"><strong>Repeated key: port.</strong> Both values kept.
<ol class="source" aria-label="JSON with a repeated key on lines 2 and 3">
<li>{</li><li class="marked">  "port": 5000,</li><li class="marked">  "port": 1e+2</li><li>}</li>
</ol></div>""", "↵ Copy formatted · ⌃⌘C Copy code"))

    example("status", "Status and progress", 'Use <code>busy</code>, <code>empty</code>, <code>failed</code>, '
            '<code>done</code> or <code>asks</code> for a status page. For an empty list, put <code>head</code> and '
            '<code>text</code> inside <code>empty</code>.',
            """{
  "show": "page", "id": "scan", "title": "Survey",
  "kind": "busy", "head": "Counting files",
  "text": "6 of 12 files", "progress": 0.5
}""", [
        ('Start a count.', 'Return this page. Set <code>progress</code> between 0 and 1.', 'The bar shows how far the count has come.'),
        ('Open Survey and wait 350 ms.', 'LX1 shows its own running sign only if work continues. Don’t send a spinner.', 'The sign appears in the header without replacing the icon. LX1 respects Reduce Motion.'),
        ('Finish the count.', 'Send the same id with <code>kind: done</code> and a final count.', 'The result replaces the wait and the sign stops. It also stops on failure, cancellation or leaving with Esc.'),
    ], panel('Survey <b aria-hidden="true">◌</b>', '<div class="message"><b>Counting files</b>6 of 12 files<progress value="0.5" aria-label="Counting files"></progress></div>'))

    example("form", "Form", 'Use text, a choice, a <code>switch</code> or a masked <code>secret</code>. '
            '<code>send</code> labels the last key. Values arrive as strings.',
            """{
  "show": "form", "id": "review", "title": "Review",
  "send": "Save",
  "fields": [
    {"id": "note", "label": "Comment"},
    {"id": "vote", "label": "Verdict",
     "options": ["Hold", "Approve"], "value": "Approve"}
  ]
}""", [
        ('Press ↵ in Comment, then ← or →.', 'No event. LX1 moves to Verdict and changes the choice.', 'The selected option lights up.'),
        ('Press ↵ on Verdict.', 'Read <code>send</code> and <code>values</code> by field id. Return the same form with values and <code>wrong</code> on an invalid field.', 'LX1 shows the error beside the field. On success, return a result page.'),
        ('Press Esc after editing.', 'No save request. LX1 asks before discarding.', 'Cancel to keep editing or discard to go back.'),
    ])

    example("type", "Typing test", 'Send one line of up to 5,000 letters. Allow 10 to 600 seconds, or use zero for no clock.',
            """{
  "show": "type", "id": "race", "title": "Sprint",
  "text": "river stone, cedar sail",
  "seconds": 30
}""", [
        ('Type the first letter.', 'No event. LX1 starts the clock.', 'LX1 marks the letters as the user types.'),
        ('Finish or run out of time.', 'Read <code>typed</code>: <code>ms</code>, <code>right</code>, <code>wrong</code>, <code>keys</code> and <code>done</code>. Return a result page.', 'The score replaces the test. Keys include erased letters. Leaving early sends no score.'),
    ])

    example("settings", "Settings", 'Put these fields in <code>lx1.json</code>, not on standard output. '
            'Give each setting a stable id. Never set a default secret or log events. '
            '<strong>LX1 stores the token in Keychain, but the extension can send it over the network.</strong> '
            'For the Store, include <code>"network"</code> in <code>uses</code> and put '
            '<code>Token destination: https://api.example.com</code> on its own line in your README. '
            'Replace the example host with the one that receives the token.',
            """{
  "lx1": 1, "id": "palette", "title": "Palette",
  "run": ["/usr/bin/ruby", "main.rb"], "from": "1.6.0",
  "uses": ["network"],
  "settings": [
    {"id": "project", "label": "Project", "needed": true},
    {"id": "alpha", "label": "Show opacity",
     "kind": "switch", "value": "no"},
    {"id": "token", "label": "Token", "kind": "secret"}
  ]
}""", [
        ('Launch without a project.', 'No <code>open</code> yet. LX1 asks for the required setting.', 'Setup appears before the program starts.'),
        ('Enter “Sea” and save.', 'Read <code>settings.project</code> on <code>open</code> and subsequent events. Return a screen.', 'LX1 keeps ordinary values locally. A masked form field alone saves nothing.'),
    ], panel("Palette", '<div class="pr on">Project <span></span>Required</div><div class="pr">Show opacity <span></span>Off</div><div class="pr">Token <span></span>—</div>', "↵ Save"))

    example("icons", "Icons and images", 'Design <code>icon.png</code> in your own style. It doesn’t have to look like LX1. '
            'In lists, the Store, Settings and the extension header, LX1 neither tints it to match the theme nor replaces it with a line icon. '
            'The same colour settings as for app icons still apply: <em>grayscale</em>, <em>on selection</em> and <em>full colour</em>.',
            """{
  "show": "list", "id": "art", "title": "Artwork",
  "items": [
    {"id": "folder", "title": "Sketches", "icon": "folder"},
    {"id": "art", "title": "My icon", "image": "icon.png"}
  ]
}""", [
        ('Show the list.', 'Use one of <a href="/docs/reference/list/">89 named icons</a> in a row, action or icon part. For an icon shape put the name in <code>text</code>.', 'LX1 draws the folder beside Sketches.'),
        ('Use a custom image.', 'Here the second row reuses <code>icon.png</code>. For images inside a screen, use relative paths in the extension folder or <code>LX1_DATA</code>, without symlinks or parent steps.', 'LX1 loads the image locally. Keep it within 2 MiB, 4,096 pixels per side and 4 million pixels total.'),
    ], panel("Artwork", f"""<div class="pr on"><svg aria-hidden="true" width="24" viewBox="0 0 24 24"><path d="M2 19V5h8l3 3h9v11Z"/></svg>Sketches</div>
<div class="pr"><img src="{icon}" alt="" width="24" height="24" loading="lazy">My icon</div>"""))

    example("actions", "Actions", 'Define actions once. A row or shape can list the ids it accepts. Use <code>always: true</code> for a screen action without a row. '
            'The first shortcut is ↵ (Tab in a typing test), then ⌘↵ and ⌥⌘3 through ⌥⌘9. Reserved keys win.',
            """{
  "show": "list", "id": "files", "title": "Files",
  "items": [{"id": "sea", "title": "Sea",
             "values": {"path": "~/Sea", "link": "https://example.org"}}],
  "actions": [
    {"id": "copy", "title": "Copy", "does": {"copy": "{title}"}},
    {"id": "open", "title": "Open", "does": {"open": "{link}"}},
    {"id": "find", "title": "Reveal", "does": {"reveal": "{path}"}},
    {"id": "archive", "title": "Archive…", "style": "danger",
     "sure": "Archive Sea?"}
  ]
}""", [
        ('Press ⌘K.', 'LX1 lists the actions. Each <code>does</code> runs locally, without a <code>pick</code>.', 'Choose by name, key or click.'),
        ('Copy · ↵', 'LX1 copies the title. A program can instead send <code>{"do":"copy","text":"Sea"}</code>.', 'The clipboard holds “Sea”. The list stays open.'),
        ('Open · ⌘↵', 'LX1 checks the link. The program equivalent is <code>{"do":"open","link":"https://example.org"}</code>.', 'A valid link opens outside LX1 and closes the launcher. Invalid input shows an error.'),
        ('Reveal · ⌥⌘3', 'LX1 passes the absolute or home-relative path to Finder. There is no <code>do: reveal</code>.', 'Finder reveals the item. No new extension screen opens.'),
        ('Archive… · ⌥⌘4', 'Esc cancels without an event. Confirm sends a <code>pick</code> for <code>archive</code> with <code>sure: yes</code>.', 'Your program must recheck the target and do the work. Return a <a href="#message">message</a> or a refreshed list.'),
    ], panel("Actions", """<div class="pr on">Copy<span></span>↵</div><div class="pr">Open<span></span>⌘↵</div>
<div class="pr">Reveal<span></span>⌥⌘3</div><div class="pr danger">Archive…<span></span>⌥⌘4</div>"""))

    example("message", "Message and undo", 'Use <code>say</code> for a short result. Add <code>tone: bad</code> for a failure.',
            """{
  "do": "say", "text": "Archived Sea",
  "undo": "restore"
}""", [
        ('Archive succeeds.', 'Return this message.', 'The screen stays open.'),
        ('Press ⌘Z while it’s visible.', 'Handle <code>pick</code> for <code>restore</code> with the original id. Reverse the change and return the list.', 'Sea appears again. LX1 never restores the item itself.'),
        ('Finish instead of offering undo.', 'Send <code>{"do":"close","say":"Saved"}</code>.', 'LX1 shows the final message and closes.'),
    ], panel("Files", '<div class="message">Archived Sea</div>', "⌘Z Undo"))

    example("sample", "Colour picker", 'Return this command as the first answer to a deliberate user action. Never sample on launch or in a loop.',
            """{"do": "sample"}""", [
        ('Pick a Sample action.', 'Send the command above.', 'LX1 steps aside for the macOS picker.'),
        ('Click a colour.', 'Read <code>sampled</code> with <code>hex: #336699</code>. Return the original page or a message.', 'LX1 returns to the extension with one colour, never a screenshot or coordinates.'),
        ('Press Esc instead.', 'The <code>sampled</code> event has an empty <code>hex</code>. Don’t reply.', 'The previous colour stays put.'),
    ], panel("Palette", '<div class="message"><span class="chip"></span>#336699</div>', "Sampled colour"))

    example("layout", "Layout parts", 'On a page, <code>parts</code> replaces the body. Nest rows, columns and scroll areas. '
            'Set <code>w</code> and <code>h</code> in points or shares of the remaining space. Start the heading row with a space of width <code>inset</code> to match the fixed 10 points inside the facts below. Never nest a list or scroll area inside a scroll area.',
            """{
  "show": "page", "id": "sync", "title": "Sync",
  "parts": [{"kind": "column", "h": "1fr", "gap": 12, "pad": 8,
    "parts": [
      {"kind": "row", "gap": 8, "parts": [
        {"kind": "icon", "icon": "cloud"},
        {"kind": "text", "text": "Backup", "bold": true},
        {"kind": "space", "w": "1fr"},
        {"kind": "text", "text": "75%", "w": 48}
      ]},
      {"kind": "bar", "hold": 0.75},
      {"kind": "row", "h": 26, "parts": [
        {"kind": "space", "w": "inset"},
        {"kind": "text", "text": "Information", "bold": true}
      ]},
      {"kind": "facts", "facts": [{"name": "Files", "value": "9 of 12"}]},
      {"kind": "list", "id": "jobs", "h": "2fr", "items": [
        {"id": "sea", "title": "Sea", "tick": "part"},
        {"id": "bay", "title": "Bay", "tick": "yes"}
      ]},
      {"kind": "scroll", "id": "log", "h": "1fr",
       "parts": [{"kind": "text", "text": "Bay finished"}]}
    ]
  }]
}""", [
        ('Open Sync.', 'Give each interactive part a unique id. A bar’s <code>hold</code> runs from 0 to 1.', 'The list gets twice the free height of the log.'),
        ('Press Tab, then use the arrows.', 'LX1 changes focus and selection locally. List keys also work.', 'The user can move between the jobs and the log. A later <code>pick</code> names the focused <code>part</code>.'),
    ], panel("Sync", """<div class="pr">☁ Backup<span></span>75%</div><progress value="0.75" aria-label="Backup"></progress>
<div class="pr"><b>Information</b></div><div class="pr">Files<span></span>9 of 12</div><div class="pr on">⊟ Sea</div><div class="pr">☑ Bay</div><div class="pr">Bay finished</div>""", "Tab Change area"))

    example("canvas", "Canvas", 'Use <code>series1</code> to <code>series9</code> for soft colours that follow the theme. '
            'Colour alone is not enough: give each series its own shape. Repeat it in the legend and on the line or points. '
            'Match the canvas and its <code>box</code> proportions (312 × 130 and 240 × 100 here) so both axes scale equally. Flexible spaces centre the chart. '
            'Without a box, use points. Lines and paths take x and y pairs between 0 and 1. Arcs count turns from the top.',
            read("site/pictures/visits.json").strip(), [
        ('Show or resize the canvas.', 'LX1 sends <code>size</code> with <code>part</code>, <code>w</code>, <code>h</code> and <code>zoom</code>. Recompute if needed.', 'A fixed box like this one scales without a reply.'),
        ('Press ↵ on Visits.', 'On <code>pick</code> for <code>reset</code>, send the draw below. Supply a complete shape for each changed id.', 'This week flattens. Last week and both markers stay because their ids were omitted. Use <code>gone</code> to remove one shape or <code>clear</code> to discard all omitted shapes.'),
    ], panel("Visits", """<svg class="plot" viewBox="0 0 240 100" role="img" aria-label="This week, marked with a diamond, ends above last week, marked with a square.">
<g fill="currentColor" font-size="10"><text x="24" y="17">This week</text><text x="140" y="17">Last week</text></g>
<g fill="var(--visits-now)"><path d="M16 10l4 4-4 4-4-4Z M16 80l4 4-4 4-4-4Z"/>
<path d="M16 84L68 58L120 71L172 45L224 32" fill="none" stroke="var(--visits-now)" stroke-width="3"/></g>
<g fill="var(--visits-last)"><rect x="128" y="10" width="8" height="8"/><rect x="12" y="54" width="8" height="8"/>
<path d="M16 58L68 45L120 58L172 71L224 58" fill="none" stroke="var(--visits-last)" stroke-width="2"/></g></svg>""", "↵ Reset"),
            line("""{
  "draw": "plot", "shapes": [
    {"id": "week", "kind": "line", "inside": "chart",
     "x": 16, "y": 32, "w": 208, "h": 52,
     "width": 3, "fill": "series1", "points": [0,1, 1,1]}
  ]
}"""))

    markers, reply = chart_markers()
    example("chart-markers", "Chart markers", 'Give each series a stable shape. These nine examples use the same order as the colour roles. '
            'Copy each marker to its line or points with a new <code>id</code> and the same <code>fill</code>.',
            reply, [
        ('Show the legend.', 'Send the page above.', 'LX1 draws the shapes at their point sizes and resolves the colours against the active theme.'),
    ], panel("Chart markers", markers))

    example("small-storage", "Small Storage", 'Build a live treemap from a canvas and a list. '
            f'<a href="{repo}/blob/main/{STORAGE}">{STORAGE}</a> starts with invented folders. '
            'Choosing a real folder reads names and sizes. '
            '<strong>Small Storage only simulates cleanup.</strong> It never moves or deletes files.',
            read("extensions/_storage/lx1.json").strip(), [
        ('Launch Small Storage.', 'On <code>open</code>, send the map page. On <code>size</code>, use <code>squares</code> to divide the space by byte count.', 'The program sends <code>draw</code> for <code>tiles</code> as counts arrive. LX1 interpolates the bounds.'),
        ('Open a folder · ↵', 'On <code>go</code>, return the child map. Use <code>from</code> to start at the selected rectangle.', 'The folder expands. The rows now show its contents.'),
        ('Go back · Esc', 'Inside a folder, <code>esc</code> routes to the <code>up</code> action. Send the parent map.', 'The previous level returns.'),
        ('Select · Space or click a tick.', 'On <code>tick</code>, change the selection and redraw. The tick uses <code>click</code> and <code>inside</code> to target its parent.', 'The mark, row and selected total agree.'),
        ('Review · ⌘⇧R', 'On <code>review</code>, send a list of selected items or a message if none are selected.', 'The user can check each name and size.'),
        ('Leave it out · ↵ in Review', 'On <code>drop</code>, remove that id from the selection.', 'Review updates or the map returns if the selection is empty.'),
        ('Clean up · ⌘⌫ in Review', 'LX1 asks first. On a confirmed <code>clean</code>, return a <code>done</code> page.', '“Nothing was moved”. Esc cancels without sending a pick.'),
        ('Choose a folder · ⌘⇧F', 'On <code>choose</code>, return a form. On <code>send</code>, read <code>values.path</code> and count the folder.', 'The map shows the new folder or reports a problem.'),
    ], still("site/art/small-storage.webp",
             "Small Storage shows the same folders in a treemap and a list. Movies takes 56 GB of the 126 GB total.",
             ' loading="lazy"'),
            '<h3>main.rb</h3><p>Save the manifest above as <code>lx1.json</code> beside this program in '
            '<code>small-storage/</code>. Keep the process alive for size events and live counts.</p>' + code_block(read(STORAGE), "ruby"))

    links = "".join(f'<a href="#{key}">{name}</a>' for key, name in heads)
    return f"""
<header><h1 tabindex="-1">Components</h1>
<p class="asks">Pick a screen. Copy its JSON. Follow each key from the event to the result.</p></header>
<div class="catalogue"><nav aria-label="Components">{links}</nav>
<div class="samples">
<p>New to extensions? <a href="/docs/extensions/">Write an extension</a> first.
Read one JSON object per line from standard input. Write one per line to standard output and flush.
Echo the request’s <code>n</code> in your reply, even where examples omit it.
<strong>Copy line</strong> removes the formatting for you.</p>
{"".join(examples)}
</div></div>""", heads
