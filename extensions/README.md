# Extensions

Each folder here contains an extension for the LX1 Store.

| Extension | What it does |
|---|---|
| [Blood Rush](blood-rush) | Measure typing speed and accuracy and keep a best score for each duration |
| [Case Converter](case-converter) | Copy a name or phrase in four common naming styles |
| [Color Picker](color-picker) | Pick one colour, check contrast and copy its CSS values |
| [Git Worktrees](git-worktrees) | Find a checkout in a repository and copy its path |
| [Homebrew](homebrew) | Browse installed packages and copy upgrade commands |
| [JSON Tools](json-tools) | Validate, format and minify JSON without dropping duplicate keys |
| [Ports](ports) | Inspect TCP listeners and confirm before stopping one |
| [QR Code](qr-code) | Make a scannable code from text or a link |
| [Time Zones](time-zones) | Compare local meeting times across cities |
| [Unix Time](unix-time) | Convert timestamps between seconds, milliseconds and ISO dates |

## Add yours

```sh
make extension id=my-tool        # copies _template to my-tool
make try id=my-tool              # links it into LX1 on this Mac
make check-extension id=my-tool  # says what to change
```

Then open a pull request. [Publish an extension](../docs/publish-an-extension.md) has the steps and the rules, and [Write an extension](../docs/extensions.md) says what a program can show.

`_template` is not packed. For maintainers: `stopped.json` here, such as `{"my-tool":"it deletes files"}`, withdraws an extension and tells people why.
