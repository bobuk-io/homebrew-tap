cask "hascs" do
  version "0.3.5"
  sha256 "cd21af715d2b37a3b85fcfd17930ef6a3d6c9a8fa378abab4cb23a4faa4c901e"

  url "https://github.com/bobuk-io/HAScS/releases/download/v#{version}/HAScS-#{version}-universal.zip"
  name "HAScS"
  desc "Menu bar remote for Home Assistant scenes"
  homepage "https://bobuk.io/apps/hascs/"

  livecheck do
    url :url
    strategy :github_latest
  end

  depends_on macos: :sonoma

  app "HAScS.app"

  zap trash: [
    "~/.config/HAScS",
    "~/Library/Preferences/com.bobuk.HAScS.plist",
    "~/Library/Preferences/io.bobuk.HAScS.plist",
  ]
end
