cask "ahti" do
  version "0.3.0"
  sha256 "984c7d6876bb3cdcc276fe0572bf50143016b06e48c6913fd28c77ab16240220"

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
