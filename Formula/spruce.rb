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
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.11.0/spruce-v0.11.0-aarch64-apple-darwin.tar.gz"
      sha256 "56c799e093ff95c90f23ebaeead4621a594fdedbbd148427349ac4099c844db9"
    end
    on_intel do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.11.0/spruce-v0.11.0-x86_64-apple-darwin.tar.gz"
      sha256 "e90df3519ac754aa9c927fdc368dc2129ae76d63cd826e87b1229c22acaeb2e0"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.11.0/spruce-v0.11.0-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "931dbcebab6feabe5ab77d42d703298abba4d25e6895cf4f957d05e4aec642cc"
    end
    on_intel do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.11.0/spruce-v0.11.0-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "299a614f1efe1cdb411c3b353eda0770ccfb5bdc109d4e76a62e9d38c8fb128f"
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
