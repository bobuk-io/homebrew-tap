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
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.13.0/spruce-v0.13.0-aarch64-apple-darwin.tar.gz"
      sha256 "69ed9c3563b1c9742ad7f82d0ca8c771f77264579c2023e2f26525bc633b9529"
    end
    on_intel do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.13.0/spruce-v0.13.0-x86_64-apple-darwin.tar.gz"
      sha256 "d9a765875d995d0b841332546670f205e6de7f3f605618a084d126b6c7b84fdc"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.13.0/spruce-v0.13.0-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "5b03ab49af7655305381d6e8b5913a88573be556c51c87c76b4dd79192dbf59d"
    end
    on_intel do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.13.0/spruce-v0.13.0-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "0f9c6d99393bcdf95a49f94a10949cb0caf9c097295d5fe965d4e09707313759"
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
