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
      url "https://github.com/bobuk/folio/releases/download/v0.2.0/folio-v0.2.0-aarch64-apple-darwin.tar.gz"
      sha256 "bae1a20046c97ccf0884d2058e5ea7d4f04a46ca55a6347b9146e75fc5ac36d3"
    end
    on_intel do
      url "https://github.com/bobuk/folio/releases/download/v0.2.0/folio-v0.2.0-x86_64-apple-darwin.tar.gz"
      sha256 "fa254e47cac927ca8a7f40dab10003a9d85705d3cf4d884cdc5376f55a2839b5"
    end
  end

  on_linux do
    depends_on "libxkbcommon"
    depends_on "wayland"

    on_arm do
      url "https://github.com/bobuk/folio/releases/download/v0.2.0/folio-v0.2.0-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "9c95bd9130fdbf7db61aac5de18f0650c9bd602506da6ad8634345d63862bd94"
    end
    on_intel do
      url "https://github.com/bobuk/folio/releases/download/v0.2.0/folio-v0.2.0-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "d940c79937a70da1ae11185da5b5e57fa57d8ff7daf725285ed7716fec449450"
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
