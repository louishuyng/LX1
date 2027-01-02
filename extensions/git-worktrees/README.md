# Git Worktrees

Enter the root of a local Git checkout, such as `~/Code/atlas`. Use an absolute path or start with `~/`. The folder must contain a .git directory or file. Choosing a subfolder does not search its parents.

Type a branch or path to filter. Press ↵ to copy the selected path, or Esc to change repositories. A prunable entry may point to a missing folder. The extension does not remove it.

The preview traces the path to each checkout and marks locked worktrees.
The first eight entries get a diagram. The full path stays in Information
even when a long name is shortened in the diagram.

## What it uses

Requires Git with `worktree list --porcelain -z` through /usr/bin/git (Xcode Command Line Tools). It reads Git metadata for the chosen checkout and its linked worktrees. It does not scan your home folder, change the repository, keep a list of paths or connect to a remote.
