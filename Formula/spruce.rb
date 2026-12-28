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
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.12.0/spruce-v0.12.0-aarch64-apple-darwin.tar.gz"
      sha256 "b1bdec90805c46cc50064e9796af5b60d92a202f96c4567dd9571c4cf171d046"
    end
    on_intel do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.12.0/spruce-v0.12.0-x86_64-apple-darwin.tar.gz"
      sha256 "4c8bd5054107381487d70d977fed162f9c962b8c4f3a56b404082c8ad3a3acec"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.12.0/spruce-v0.12.0-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "19db5a264a1a2bc8f4d73cba4e9cfe29f2457bda7fe89136c9b4d75ef11e24e8"
    end
    on_intel do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.12.0/spruce-v0.12.0-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "bdde4e14b08ed9e8fdc7f516da932835258474d2fae00ea59d07269df79cfa41"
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
