class Lorebook < Formula
  desc "Project memory for coding agents: decisions, area specs and lessons in the repo"
  homepage "https://github.com/bobuk/lorebook"
  license "MIT"

  livecheck do
    url :homepage
    strategy :github_latest
  end

  on_macos do
    on_arm do
      url "https://github.com/bobuk/lorebook/releases/download/v0.2.1/lb-v0.2.1-aarch64-apple-darwin.tar.gz"
      sha256 "f9133d8ccf8bec1fca8b82034e590bf97a4527427402a2985979ed0d28b847d0"
    end
    on_intel do
      url "https://github.com/bobuk/lorebook/releases/download/v0.2.1/lb-v0.2.1-x86_64-apple-darwin.tar.gz"
      sha256 "760caac429329b0dd46b77f679acb636d6970c3a619d5544ace880ededb026c2"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/bobuk/lorebook/releases/download/v0.2.1/lb-v0.2.1-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "9ca0df9a905e75be1e89cc61a63b1b33edb4750fc6e3e8671d4d56ab2cc371ec"
    end
    on_intel do
      url "https://github.com/bobuk/lorebook/releases/download/v0.2.1/lb-v0.2.1-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "84b9d745b4ec090a8c20546e1b8d7c4f80bc957aad0d5decba4490d1011bc3c2"
    end
  end

  def install
    bin.install "lb"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/lb --version")
    system bin/"lb", "init"
    assert_path_exists testpath/"lorebook.toml"
  end
end
