class Folio < Formula
  desc "Discuss a plan with a coding agent while you read it"
  homepage "https://github.com/bobuk/folio"
  license "MIT"

  livecheck do
    url :homepage
    strategy :github_latest
  end

  on_macos do
    on_arm do
      url "https://github.com/bobuk/folio/releases/download/v0.4.0/folio-v0.4.0-aarch64-apple-darwin.tar.gz"
      sha256 "3fefad446792b992b71be0ced163dc74373f40fe9b627e838b61c78013cea275"
    end
    on_intel do
      url "https://github.com/bobuk/folio/releases/download/v0.4.0/folio-v0.4.0-x86_64-apple-darwin.tar.gz"
      sha256 "5adebb53588b129e35e7ff4d8364efe12844cc0ab3c7095e816767018cdac0ae"
    end
  end

  on_linux do
    depends_on "libxkbcommon"
    depends_on "wayland"

    on_arm do
      url "https://github.com/bobuk/folio/releases/download/v0.4.0/folio-v0.4.0-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "ea6feca13ce699e80deb088072da4a44f553b56df5c84b481d4dbe3919105f49"
    end
    on_intel do
      url "https://github.com/bobuk/folio/releases/download/v0.4.0/folio-v0.4.0-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "1ec4682ca09618f27c04f5d3d0971aabd1c4f442524c31fe30741988a1e9ec50"
    end
  end

  def install
    bin.install "folio"
    generate_completions_from_executable(bin/"folio", "completions")
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/folio --version")
    (testpath/"plan.md").write <<~MARKDOWN
      ---
      folio: 1
      state: open
      ---

      ## Goal {#goal}

      One paragraph.
    MARKDOWN
    system bin/"folio", "check", "plan.md"
  end
end
