cask "lx1" do
  version "@VERSION@"
  sha256 "@SHA256@"

  url "https://github.com/louishuyng/LX1/releases/download/v#{version}/LX1-#{version}.dmg"
  name "LX1"
  desc "Keyboard launcher, clipboard history and notes"
  homepage "https://github.com/louishuyng/LX1"

  auto_updates true
  depends_on arch: :arm64
  depends_on macos: ">= :sequoia"

  app "LX1.app"

  uninstall quit: "sh.lx1.app"

  zap trash: [
    "~/Library/Application Support/sh.lx1.app",
    "~/Library/Preferences/sh.lx1.app.plist",
  ]
end
