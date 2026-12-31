cask "ahti" do
  version "0.2.3"
  sha256 "e02430360b17ba797a0cabf516f520875f74f8a2ed38994694b5df33495aa05a"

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
    "~/Library/Application Support/Ahti/history",
    "~/Library/Preferences/io.bobuk.ahti.plist",
    "~/Library/Saved Application State/io.bobuk.ahti.savedState",
  ]
end
