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
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.9.2/spruce-v0.9.2-aarch64-apple-darwin.tar.gz"
      sha256 "46b73cc70119963cec9e8f59721ecf59f5b6dc2b28352967a4b2fdf63a7ff48e"
    end
    on_intel do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.9.2/spruce-v0.9.2-x86_64-apple-darwin.tar.gz"
      sha256 "d3a2bd9f3604253a6039002ebc6614ddcd140ae20ba6fb4c7b326aab737ba811"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.9.2/spruce-v0.9.2-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "b2022b77f2094210e5b4346c922eadbe7294f1c91b0b83c5995e14d34ed1e8f2"
    end
    on_intel do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.9.2/spruce-v0.9.2-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "1071ce818ea7e4bbd22a24609033de11ee26d95cad7ce0bbdad228d8134d3d59"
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
