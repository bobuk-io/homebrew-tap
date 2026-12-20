cask "hascs" do
  version "0.3.4"
  sha256 "82cb75d8fa40c2d004b8e49a699cea12f0b5497971f2da57c160108dcb2af839"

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
