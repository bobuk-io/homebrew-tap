cask "hascs" do
  version "0.3.6"
  sha256 "37de14124d5a2ae5920ff577be982d083e5d5a67e14427aacf9e5abbab9c5185"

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
