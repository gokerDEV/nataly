class Nataly < Formula
  desc "Astronomical chart calculation toolkit and command line interface"
  homepage "https://github.com/gokerDEV/nataly"
  version "0.4.0"
  license "AGPL-3.0-or-later"

  on_macos do
    on_arm do
      url "https://github.com/gokerDEV/nataly/releases/download/v0.4.0/nataly-0.4.0-darwin-arm64.tar.gz"
      sha256 "ef339d31df2497d3ca85e89b8f8c4f57fefc9d45e75ee3ae329f5e905537768b"
    end
    on_intel do
      url "https://github.com/gokerDEV/nataly/releases/download/v0.4.0/nataly-0.4.0-darwin-x86_64.tar.gz"
      sha256 "88ea0aefa224887247c0c9b763d9a62bacaadba829f64a142119d9f163393fd3"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/gokerDEV/nataly/releases/download/v0.4.0/nataly-0.4.0-linux-aarch64.tar.gz"
      sha256 "63c0a20a3f98c814f9b2686855d75d7e2448636fadc423e68efac79b7213167a"
    end
    on_intel do
      url "https://github.com/gokerDEV/nataly/releases/download/v0.4.0/nataly-0.4.0-linux-x86_64.tar.gz"
      sha256 "d1f9777e5caa5b092cb7f0fe37ecb2c098e370bf28d595a71b94854595af1fc0"
    end
  end

  def install
    libexec.install Dir["*"]
    bin.write_exec_script libexec/"nataly"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/nataly --version")
  end
end
