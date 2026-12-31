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
      url "https://github.com/bobuk/folio/releases/download/v0.3.0/folio-v0.3.0-aarch64-apple-darwin.tar.gz"
      sha256 "d682644351bedd8f98ca52b01c7b0d4e8eac690b4810527c7788f22b68912f01"
    end
    on_intel do
      url "https://github.com/bobuk/folio/releases/download/v0.3.0/folio-v0.3.0-x86_64-apple-darwin.tar.gz"
      sha256 "64424eaa87945fa90b9a00279dd4057b70c899444385beb449b6b885d4262734"
    end
  end

  on_linux do
    depends_on "libxkbcommon"
    depends_on "wayland"

    on_arm do
      url "https://github.com/bobuk/folio/releases/download/v0.3.0/folio-v0.3.0-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "c3aef13672528ecfdc0332f3bd4c43e6da3b6ee84aa3035895b3ce93ca07820c"
    end
    on_intel do
      url "https://github.com/bobuk/folio/releases/download/v0.3.0/folio-v0.3.0-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "06a2e92ae945d604629175c193dd164657511cea8852cf8fd2884c125ffc4ffe"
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
