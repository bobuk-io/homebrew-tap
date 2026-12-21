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
      url "https://github.com/bobuk/folio/releases/download/v0.1.0/folio-v0.1.0-aarch64-apple-darwin.tar.gz"
      sha256 "626658625195b3f37d35f2d5f90b8dbc4212193234362162c8c8c75408d9acc9"
    end
    on_intel do
      url "https://github.com/bobuk/folio/releases/download/v0.1.0/folio-v0.1.0-x86_64-apple-darwin.tar.gz"
      sha256 "ff7f04534ebe9497c5c986c1e3fb66ea17683c0548cc6e41a26a0e66c4462b12"
    end
  end

  on_linux do
    depends_on "libxkbcommon"
    depends_on "wayland"

    on_arm do
      url "https://github.com/bobuk/folio/releases/download/v0.1.0/folio-v0.1.0-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "f7b65b4184c7692c854ab377df4eaf107d3bde73e078e4b65659abdc1fbd1b7b"
    end
    on_intel do
      url "https://github.com/bobuk/folio/releases/download/v0.1.0/folio-v0.1.0-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "9fb100e5b26aa782dfd220638c6905f9eb6442bafcaa4e716a8fc3a9687679cb"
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
