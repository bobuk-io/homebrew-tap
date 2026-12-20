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
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.7.0/spruce-v0.7.0-aarch64-apple-darwin.tar.gz"
      sha256 "2dd0d7f0dfdc34f70675e1b4bd5906a9fa7df3af07de16318c033fbe5856f99b"
    end
    on_intel do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.7.0/spruce-v0.7.0-x86_64-apple-darwin.tar.gz"
      sha256 "8d4ed1cc33c076beeddbba9b329558c16d2a752d6db9a705c6a29d8c478812c5"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.7.0/spruce-v0.7.0-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "d0ace0204467c7dfd0e2659f2edd21ef1b77109cf3f0c935edcc0ec04baf8d18"
    end
    on_intel do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.7.0/spruce-v0.7.0-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "cb2291ead610d1a4d977650cd4d4fc9dc53362b0389e1215d386e681c69fbf79"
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
