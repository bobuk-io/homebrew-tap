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
      url "https://github.com/bobuk/lorebook/releases/download/v0.2.0/lb-v0.2.0-aarch64-apple-darwin.tar.gz"
      sha256 "d72821dfa2b4e250c51a7ef2ffbad80a3373fa5d88d08d77169db144692c7d0c"
    end
    on_intel do
      url "https://github.com/bobuk/lorebook/releases/download/v0.2.0/lb-v0.2.0-x86_64-apple-darwin.tar.gz"
      sha256 "a75681f88a7e0da2920e870ad930d1fceec996e4e37d06bdfa5d7232e7eceff7"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/bobuk/lorebook/releases/download/v0.2.0/lb-v0.2.0-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "dc797d98183a1e162d2d1827dbce672c7c8202639510e836ab8cd45962fb9aac"
    end
    on_intel do
      url "https://github.com/bobuk/lorebook/releases/download/v0.2.0/lb-v0.2.0-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "c3d78ca7d8929d8afeebaf58d8fe63e999930f2b0945bbc89fba46d4fce3a7a2"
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
