# Extensions

Each folder here is one extension in the store of Muỗi.

| Extension | What it does |
|---|---|
| [Blood Rush](blood-rush) | Tests how fast and how exactly you type, and keeps your best results |
| [Homebrew](homebrew) | Shows what you installed with Homebrew, updates first |
| [Ports](ports) | Shows which programs listen on a port, and stops one |

## Add yours

```sh
make extension id=my-tool        # copies _template to my-tool
make try id=my-tool              # links it into Muỗi on this Mac
make check-extension id=my-tool  # says what to change
```

Then open a pull request. [Publish an extension](../docs/publish-an-extension.md) has the steps and the rules, and [Write an extension](../docs/extensions.md) says what a program can show.

`_template` is not packed. For maintainers: `stopped.json` here, such as `{"my-tool":"it deletes files"}`, withdraws an extension and tells people why.
