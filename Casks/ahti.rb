cask "ahti" do
  version "0.2.0"
  sha256 "a55ed69fa15865c5cbd30e0be97cc34cd5f3978adfb3ae325ae61fddf7f0a450"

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
