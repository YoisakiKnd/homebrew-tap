cask "dmmgamebrowser" do
  version "1.0.0"
  sha256 "78e4cacd4d1c1393fbb111ab5ad7bd6bbe82d0b44c5eac50d22019e991d71795"

  url "https://github.com/YoisakiKnd/DMMGameBrowser/releases/download/v#{version}/DMMGameBrowser-v#{version}-macos-arm64.tar.gz",
      verified: "github.com/YoisakiKnd/DMMGameBrowser/"
  name "DMMGameBrowser"
  desc "Low-memory, multi-tab DMM & FANZA game browser powered by C++20 and CEF 158 (H.264/AAC)"
  homepage "https://github.com/YoisakiKnd/DMMGameBrowser"

  livecheck do
    url :url
    strategy :github_latest
  end

  depends_on arch: :arm64
  depends_on macos: ">= :ventura"

  app "DMMGameBrowser-v#{version}-macos-arm64/DMMGameBrowser.app"
  binary "#{appdir}/DMMGameBrowser.app/Contents/MacOS/dgb-launcher", target: "dmmgamebrowser"

  caveats <<~EOS
    The app is not signed or notarised, so Gatekeeper may block the first launch.
    Install with `--no-quarantine`, or run:
      xattr -dr com.apple.quarantine /Applications/DMMGameBrowser.app
  EOS

  zap trash: [
    "~/Library/Application Support/DMMGameBrowser",
  ]
end
