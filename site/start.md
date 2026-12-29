# Muỗi docs

Type `mus` to find Music. Press ↵ to open it, or use ⌘K to see what else you can do without leaving the launcher.

![The actions menu shows shortcuts for Music.](../docs/media/steps/list-actions.webp "Press Esc to return to the results.")

## Use Muỗi

:::/docs/install/ /docs/list/ /docs/monitor/ /docs/clipboard/ /docs/translate/ /docs/snippets/ /docs/import/ /docs/shortcuts/ /docs/privacy/

## Make your own

There are two ways. Pick the smaller one that does the job.

- **A function** is one script of your own that you run from Muỗi. You type its name, fill in what it asks for, press ↵ and read the result.
- **An extension** is a small program in any language. It can show a list, a page, a form or a text to type, and you can publish it in the store.

:::/docs/make-your-own/ /docs/functions/first/ /docs/extensions/first/ /docs/extensions/publish/

## One line, one screen

An extension tells Muỗi what to show as JSON, one object a line. Muỗi draws it in the theme, font and size of the person who looks, and searches it without asking your program.

```json
{
  "show": "list",
  "id": "all",
  "title": "ports",
  "items": [
    { "id": "1", "title": "5000 node", "note": "127.0.0.1", "tag": "new" }
  ],
  "actions": [
    { "id": "read", "title": "read" },
    { "id": "stop", "title": "stop…" }
  ]
}
```

:::/docs/reference/list/ /docs/reference/page/ /docs/reference/form/ /docs/reference/events/

## With an AI agent

Claude Code and Codex can answer questions about Muỗi, and write functions and extensions with you.

:::/docs/skills/
