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
      url "https://github.com/bobuk/lorebook/releases/download/v0.1.2/lb-v0.1.2-aarch64-apple-darwin.tar.gz"
      sha256 "c52529b271ea89e81f5b491937f0f1297fca055067b498a0803557f6a7f05a3c"
    end
    on_intel do
      url "https://github.com/bobuk/lorebook/releases/download/v0.1.2/lb-v0.1.2-x86_64-apple-darwin.tar.gz"
      sha256 "4316a5ad9ccd7bf66a1680f171e1da3328f72f4b570c16f0a3b79c710264ece2"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/bobuk/lorebook/releases/download/v0.1.2/lb-v0.1.2-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "e311a8e03cd886b23b8784d9f50ff9cda879795db54e1cef4aa936595c342252"
    end
    on_intel do
      url "https://github.com/bobuk/lorebook/releases/download/v0.1.2/lb-v0.1.2-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "4515986ac86dfd461d4af642d58cc0260cbb3bbfb14e164f0cf288f17682d4ff"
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
