cask "ahti" do
  version "0.2.1"
  sha256 "f82f81745de780becd81cbb6e42d97caa867161716639482ba97afe311eee7a9"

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
