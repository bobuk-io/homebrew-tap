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
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.9.0/spruce-v0.9.0-aarch64-apple-darwin.tar.gz"
      sha256 "900071778168238c1452f67ed666af2cc1df37be6ca855512000e4e1f083bf32"
    end
    on_intel do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.9.0/spruce-v0.9.0-x86_64-apple-darwin.tar.gz"
      sha256 "b015fd18cdf25ab740c06e6c2b32fa96dba90686a751113adb64fc3301b0767d"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.9.0/spruce-v0.9.0-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "17e1b51fd13b6a7e28fa9519710cc421cd3d07a53e411de6c7989a5c25da736f"
    end
    on_intel do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.9.0/spruce-v0.9.0-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "71f6298b13d68b11bb696e6c76a4db20e1cf0be0d4522999acb32954b7d7c5eb"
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
