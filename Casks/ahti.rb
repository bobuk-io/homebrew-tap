cask "ahti" do
  version "0.1.0"
  sha256 "d7481788cf5c12595beb4877ea403016b8f58c7e7f63c00e2a9c27068488ddea"

  url "https://github.com/bobuk-io/ahti/releases/download/v#{version}/Ahti-#{version}-universal.zip"
  name "Ahti"
  desc "Disk cleaner that knows what developers keep: caches, toolchains, AI agents"
  homepage "https://bobuk.io/apps/ahti/"

  livecheck do
    url :url
    strategy :github_latest
  end

  depends_on macos: :sonoma

  app "Ahti.app"

  zap trash: [
    "~/Library/Application Support/Ahti/agent",
    "~/Library/Preferences/io.bobuk.ahti.plist",
    "~/Library/Saved Application State/io.bobuk.ahti.savedState",
  ]
end
