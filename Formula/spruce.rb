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
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.8.0/spruce-v0.8.0-aarch64-apple-darwin.tar.gz"
      sha256 "e9901fbb83d269eb8c50444e298a4a42836f2a6e31e260494c1100c50cdb0cdb"
    end
    on_intel do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.8.0/spruce-v0.8.0-x86_64-apple-darwin.tar.gz"
      sha256 "9bcce1da14fc3fa18da5412065023c85a11fd613a7213f8d307e60115c50aaef"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.8.0/spruce-v0.8.0-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "484f367eaa0d746355f0a5d28cad617668a699244514064c35f3f49df48143f4"
    end
    on_intel do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.8.0/spruce-v0.8.0-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "5d3c86fd3abda4e90c5d6bfd7363b984aa85922dc069b2f783067a1ebda96255"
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
