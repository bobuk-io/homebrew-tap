class Spruce < Formula
  desc "Task-per-branch workflow on top of git, with a journal of every agent step"
  homepage "https://github.com/bobuk/spruce-vcs"
  license "MIT"

  livecheck do
    url :homepage
    strategy :github_latest
  end

  uses_from_macos "git"

  on_macos do
    on_arm do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.10.0/spruce-v0.10.0-aarch64-apple-darwin.tar.gz"
      sha256 "ef08648b754a4ed1d08c6f02e6262dc5283548912c27c1687b7e5de987c8076e"
    end
    on_intel do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.10.0/spruce-v0.10.0-x86_64-apple-darwin.tar.gz"
      sha256 "bbc1503d082c9047d0fab32f3613d270e8b65631a46f8edaf204ba8c79f13e1a"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.10.0/spruce-v0.10.0-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "5f97fa43b4e715a7c1f38dcdcdbda12ed360e403d4bc522627f39b101012a00b"
    end
    on_intel do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.10.0/spruce-v0.10.0-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "1bb63864f321bfe4650a66f83a43aac12927356f7048375c464491cb33bc784c"
    end
  end

  # spruce needs git 2.38 or later (`git merge-tree --write-tree`).

  def install
    bin.install "spruce"
    generate_completions_from_executable(bin/"spruce", "completions")
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/spruce --version")
  end
end
