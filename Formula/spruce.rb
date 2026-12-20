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
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.8.1/spruce-v0.8.1-aarch64-apple-darwin.tar.gz"
      sha256 "3506f83bce1551aad7926871f74d08a61d654744b81545c3840bfed3371f33f3"
    end
    on_intel do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.8.1/spruce-v0.8.1-x86_64-apple-darwin.tar.gz"
      sha256 "fa1fa3b85a9db8b17ef2c2faaef4acfa6e41338a7020f59ac941190836ff9515"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.8.1/spruce-v0.8.1-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "8af4a386759f2fe461d337a8ada14091e507baca7a3da837d8a5c1d55193e219"
    end
    on_intel do
      url "https://github.com/bobuk/spruce-vcs/releases/download/v0.8.1/spruce-v0.8.1-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "8e4af52c7d6654848e3b0bb77c87742812d8239ef9f980d627abfbf0f474c432"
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
