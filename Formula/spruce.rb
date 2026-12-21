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
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.8.2/spruce-v0.8.2-aarch64-apple-darwin.tar.gz"
      sha256 "f348a6f81c7a64957b35d6f8c3b96a8036946db60dcf33f1b71b3b893a546cb7"
    end
    on_intel do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.8.2/spruce-v0.8.2-x86_64-apple-darwin.tar.gz"
      sha256 "172bc410aa6d0cc61ddc067f1a70b7c9974e56b3b04ac08a28364b49426d8750"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.8.2/spruce-v0.8.2-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "5f5fb76906d78bfb48b39f90f34ab9231d7284e87510a4dd87bbac2f9e98c33d"
    end
    on_intel do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.8.2/spruce-v0.8.2-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "b4b9ed1f0ba26dc28906654f187c639d32af219022de8546426d520019f97ccc"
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
