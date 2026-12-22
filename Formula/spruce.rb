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
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.9.1/spruce-v0.9.1-aarch64-apple-darwin.tar.gz"
      sha256 "00f85d9d3ba5325c0502135067f59f594faa76deb728c9300214fa5e5c766f38"
    end
    on_intel do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.9.1/spruce-v0.9.1-x86_64-apple-darwin.tar.gz"
      sha256 "4e894bcb4dbb6fbf54ac9cf7521996e6999f6c98aaecca88c93f07605634e9fb"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.9.1/spruce-v0.9.1-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "a8d3ff6d47694e171a8870eb99d90a307d3e043d8d0e2d7b3556692b6b6a1ccb"
    end
    on_intel do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.9.1/spruce-v0.9.1-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "1d993735e2bf5f836618604c274ffcd06dce8e033198a9c400cdd69f891d6f84"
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
