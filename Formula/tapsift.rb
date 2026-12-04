class Tapsift < Formula
  desc "Inspect mobile logs and bounded debugging evidence in your terminal"
  homepage "https://github.com/adventures92/tapsift"
  version "0.1.0"
  license "Apache-2.0"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/adventures92/tapsift/releases/download/v0.1.0/tapsift_0.1.0_darwin_arm64.tar.gz"
      sha256 "2f936ad8d29e7be8694faa4a7b8c261c09930e01b428d4ecb4781ba8cb0c4884"
    else
      url "https://github.com/adventures92/tapsift/releases/download/v0.1.0/tapsift_0.1.0_darwin_amd64.tar.gz"
      sha256 "3cc3b3f2f6ff35e89c8453b996668619173a2bfa42a2ffd1d2bb31bc8039bd5c"
    end
  end

  on_linux do
    if Hardware::CPU.arm?
      url "https://github.com/adventures92/tapsift/releases/download/v0.1.0/tapsift_0.1.0_linux_arm64.tar.gz"
      sha256 "320b10b242567499f3386bfdc1f5b06c023947440ffb5993485f40b86f7b291f"
    else
      url "https://github.com/adventures92/tapsift/releases/download/v0.1.0/tapsift_0.1.0_linux_amd64.tar.gz"
      sha256 "92f5a76950f8408423efb009edb5516d4602c5c92739420b913ab8554059da89"
    end
  end

  def install
    bin.install "tapsift"
    pkgshare.install "README.md", "CHANGELOG.md", "LICENSE", "docs", "licenses"
  end

  test do
    require "json"
    metadata = JSON.parse(shell_output("#{bin}/tapsift version --json"))
    assert_equal "v#{version}", metadata.fetch("version")
    result = JSON.parse(shell_output("#{bin}/tapsift query --demo --summary=false"))
    assert_equal "synthetic", result.fetch("scope")
    refute_empty result.fetch("events")
  end
end
