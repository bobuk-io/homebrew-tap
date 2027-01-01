cask "hascs" do
  version "0.3.7"
  sha256 "350ed0a7924d35b5a685e0b7577811c5d60c4790ca6234d5865b77566003cd71"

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
