import Cocoa
import Darwin
import WebKit

private final class LogBuffer: @unchecked Sendable {
  private let lock = NSLock()
  private var chunks: [String] = []
  private let maxChunks = 64

  func append(_ text: String) {
    guard !text.isEmpty else { return }
    lock.lock()
    defer { lock.unlock() }
    chunks.append(text)
    if chunks.count > maxChunks {
      chunks.removeFirst(chunks.count - maxChunks)
    }
  }

  func snapshot() -> String {
    lock.lock()
    defer { lock.unlock() }
    return chunks.joined()
  }

  func clear() {
    lock.lock()
    defer { lock.unlock() }
    chunks.removeAll(keepingCapacity: false)
  }
}

@MainActor
final class AppDelegate: NSObject, NSApplicationDelegate, WKUIDelegate, WKNavigationDelegate, WKDownloadDelegate {
  private var window: NSWindow!
  private var webView: WKWebView!

  private var serverProcess: Process?
  private var stdoutPipe: Pipe?
  private var stderrPipe: Pipe?
  private let logBuffer = LogBuffer()

  private var activePort: UInt16 = 4175
  private var activeRepoRoot: String = ""
  private var activeManagedMirror: Bool = false
  private var startupTask: Task<Void, Never>?
  private let defaultSyncURL = "https://github.com/orbyn-dev/orbyn-designs.git"

  func applicationDidFinishLaunching(_ notification: Notification) {
    NSApp.setActivationPolicy(.regular)
    setupMainMenu()
    setupWindow()

    guard let nodeBin = resolveNodeBinary() else {
      showFatalAlert(
        title: "Node.js Not Found",
        message: "Orbyn Designs requires Node.js to run its local catalog server.\n\nChecked ORBYN_NODE_BIN, /opt/homebrew/bin/node, /usr/local/bin/node, ~/.nvm/versions/node/*/bin/node, and PATH."
      )
      NSApp.terminate(nil)
      return
    }

    guard let initial = resolveInitialDesignsRoot() else {
      NSApp.terminate(nil)
      return
    }

    NSApp.activate(ignoringOtherApps: true)
    startServerAndLoad(nodeBin: nodeBin, repoRoot: initial.path, managedMirror: initial.managedMirror)
  }

  func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool {
    true
  }

  func applicationWillTerminate(_ notification: Notification) {
    startupTask?.cancel()
    stopServer()
  }

  // MARK: - Menu & Window Setup

  private func setupMainMenu() {
    let mainMenu = NSMenu()

    // Orbyn Designs menu
    let appMenuItem = NSMenuItem()
    mainMenu.addItem(appMenuItem)
    let appMenu = NSMenu()
    appMenuItem.submenu = appMenu

    appMenu.addItem(withTitle: "About Orbyn Designs", action: #selector(NSApplication.orderFrontStandardAboutPanel(_:)), keyEquivalent: "")
    appMenu.addItem(.separator())
    appMenu.addItem(withTitle: "Hide Orbyn Designs", action: #selector(NSApplication.hide(_:)), keyEquivalent: "h")

    let hideOthers = NSMenuItem(title: "Hide Others", action: #selector(NSApplication.hideOtherApplications(_:)), keyEquivalent: "h")
    hideOthers.keyEquivalentModifierMask = [.command, .option]
    appMenu.addItem(hideOthers)

    appMenu.addItem(withTitle: "Show All", action: #selector(NSApplication.unhideAllApplications(_:)), keyEquivalent: "")
    appMenu.addItem(.separator())
    appMenu.addItem(withTitle: "Quit Orbyn Designs", action: #selector(NSApplication.terminate(_:)), keyEquivalent: "q")

    // File menu
    let fileMenuItem = NSMenuItem()
    mainMenu.addItem(fileMenuItem)
    let fileMenu = NSMenu(title: "File")
    fileMenuItem.submenu = fileMenu

    let openItem = NSMenuItem(title: "Open Designs Folder…", action: #selector(openDesignsFolder(_:)), keyEquivalent: "o")
    openItem.target = self
    fileMenu.addItem(openItem)

    let liveMirrorItem = NSMenuItem(title: "Use Live GitHub Mirror", action: #selector(useLiveMirror(_:)), keyEquivalent: "")
    liveMirrorItem.target = self
    fileMenu.addItem(liveMirrorItem)

    fileMenu.addItem(.separator())
    fileMenu.addItem(withTitle: "Close Window", action: #selector(NSWindow.performClose(_:)), keyEquivalent: "w")

    // Edit menu
    let editMenuItem = NSMenuItem()
    mainMenu.addItem(editMenuItem)
    let editMenu = NSMenu(title: "Edit")
    editMenuItem.submenu = editMenu

    editMenu.addItem(withTitle: "Undo", action: Selector(("undo:")), keyEquivalent: "z")
    let redoItem = NSMenuItem(title: "Redo", action: Selector(("redo:")), keyEquivalent: "z")
    redoItem.keyEquivalentModifierMask = [.command, .shift]
    editMenu.addItem(redoItem)
    editMenu.addItem(.separator())
    editMenu.addItem(withTitle: "Cut", action: #selector(NSText.cut(_:)), keyEquivalent: "x")
    editMenu.addItem(withTitle: "Copy", action: #selector(NSText.copy(_:)), keyEquivalent: "c")
    editMenu.addItem(withTitle: "Paste", action: #selector(NSText.paste(_:)), keyEquivalent: "v")
    editMenu.addItem(withTitle: "Select All", action: #selector(NSText.selectAll(_:)), keyEquivalent: "a")

    // View menu
    let viewMenuItem = NSMenuItem()
    mainMenu.addItem(viewMenuItem)
    let viewMenu = NSMenu(title: "View")
    viewMenuItem.submenu = viewMenu

    let reloadItem = NSMenuItem(title: "Reload", action: #selector(reloadWebView(_:)), keyEquivalent: "r")
    reloadItem.target = self
    viewMenu.addItem(reloadItem)
    viewMenu.addItem(.separator())

    let actualSizeItem = NSMenuItem(title: "Actual Size", action: #selector(resetZoom(_:)), keyEquivalent: "0")
    actualSizeItem.target = self
    viewMenu.addItem(actualSizeItem)

    let zoomInItem = NSMenuItem(title: "Zoom In", action: #selector(zoomIn(_:)), keyEquivalent: "+")
    zoomInItem.keyEquivalentModifierMask = [.command]
    zoomInItem.target = self
    viewMenu.addItem(zoomInItem)

    let zoomOutItem = NSMenuItem(title: "Zoom Out", action: #selector(zoomOut(_:)), keyEquivalent: "-")
    zoomOutItem.target = self
    viewMenu.addItem(zoomOutItem)

    viewMenu.addItem(.separator())
    let fullScreenItem = NSMenuItem(title: "Enter Full Screen", action: #selector(NSWindow.toggleFullScreen(_:)), keyEquivalent: "f")
    fullScreenItem.keyEquivalentModifierMask = [.command, .control]
    viewMenu.addItem(fullScreenItem)

    // Window menu
    let windowMenuItem = NSMenuItem()
    mainMenu.addItem(windowMenuItem)
    let windowMenu = NSMenu(title: "Window")
    windowMenuItem.submenu = windowMenu

    windowMenu.addItem(withTitle: "Minimize", action: #selector(NSWindow.performMiniaturize(_:)), keyEquivalent: "m")
    windowMenu.addItem(withTitle: "Zoom", action: #selector(NSWindow.performZoom(_:)), keyEquivalent: "")

    NSApp.mainMenu = mainMenu
    NSApp.windowsMenu = windowMenu
  }

  private func setupWindow() {
    let contentRect = NSRect(x: 0, y: 0, width: 1440, height: 920)
    window = NSWindow(
      contentRect: contentRect,
      styleMask: [.titled, .closable, .miniaturizable, .resizable, .fullSizeContentView],
      backing: .buffered,
      defer: false
    )
    window.title = "Orbyn Designs"
    window.titlebarAppearsTransparent = true
    window.titleVisibility = .hidden
    let toolbar = NSToolbar(identifier: "OrbynDesignsUnifiedToolbar")
    toolbar.showsBaselineSeparator = false
    window.toolbar = toolbar
    window.toolbarStyle = .unifiedCompact
    window.isMovableByWindowBackground = true
    window.minSize = NSSize(width: 900, height: 600)
    window.center()
    window.setFrameAutosaveName("OrbynDesignsMainWindow")

    let config = WKWebViewConfiguration()
    config.preferences.setValue(true, forKey: "developerExtrasEnabled")
    config.preferences.javaScriptCanOpenWindowsAutomatically = true

    let platformScript = WKUserScript(
      source: "document.documentElement.dataset.platform = 'macos';",
      injectionTime: .atDocumentStart,
      forMainFrameOnly: true
    )
    config.userContentController.addUserScript(platformScript)

    webView = WKWebView(frame: contentRect, configuration: config)
    webView.allowsBackForwardNavigationGestures = true
    webView.uiDelegate = self
    webView.navigationDelegate = self
    webView.autoresizingMask = [.width, .height]

    window.contentView = webView
    loadStartupPlaceholder(message: "Starting Orbyn Designs…")
    window.makeKeyAndOrderFront(nil)
  }

  private func loadStartupPlaceholder(message: String) {
    let escaped = message
      .replacingOccurrences(of: "&", with: "&amp;")
      .replacingOccurrences(of: "<", with: "&lt;")
      .replacingOccurrences(of: ">", with: "&gt;")
    let html = """
    <!doctype html>
    <html>
    <head>
      <meta charset="utf-8">
      <style>
        :root { color-scheme: light dark; }
        html, body {
          margin: 0; height: 100%;
          background: #ffffff; color: #111111;
          font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", sans-serif;
          display: flex; align-items: center; justify-content: center;
        }
        @media (prefers-color-scheme: light) {
          html, body { background: #ffffff; color: #111111; }
        }
        @media (prefers-color-scheme: dark) {
          html, body { background: #0a0a0a; color: #f4f3ee; }
        }
        .status { font-size: 13px; letter-spacing: 0.01em; opacity: 0.72; }
      </style>
    </head>
    <body><div class="status">\(escaped)</div></body>
    </html>
    """
    webView.loadHTMLString(html, baseURL: nil)
  }

  // MARK: - Menu Actions

  @objc private func openDesignsFolder(_ sender: Any?) {
    guard let selected = promptForDesignsFolder(initialPath: activeRepoRoot.isEmpty ? nil : activeRepoRoot) else {
      return
    }
    guard let nodeBin = resolveNodeBinary() else {
      showFatalAlert(title: "Node.js Not Found", message: "Unable to locate a Node.js executable.")
      return
    }
    UserDefaults.standard.set(selected, forKey: "orbynDesignsRoot")
    startServerAndLoad(nodeBin: nodeBin, repoRoot: selected, managedMirror: false)
  }

  @objc private func useLiveMirror(_ sender: Any?) {
    guard let nodeBin = resolveNodeBinary() else {
      showFatalAlert(title: "Node.js Not Found", message: "Unable to locate a Node.js executable.")
      return
    }
    UserDefaults.standard.removeObject(forKey: "orbynDesignsRoot")
    startServerAndLoad(nodeBin: nodeBin, repoRoot: defaultManagedMirrorPath(), managedMirror: true)
  }

  @objc private func reloadWebView(_ sender: Any?) {
    if webView.url?.host == "127.0.0.1" {
      webView.reload()
    } else if activePort > 0 {
      if let url = URL(string: "http://127.0.0.1:\(activePort)/") {
        webView.load(URLRequest(url: url))
      }
    }
  }

  @objc private func resetZoom(_ sender: Any?) {
    webView.pageZoom = 1.0
  }

  @objc private func zoomIn(_ sender: Any?) {
    webView.pageZoom = min(webView.pageZoom + 0.1, 3.0)
  }

  @objc private func zoomOut(_ sender: Any?) {
    webView.pageZoom = max(webView.pageZoom - 0.1, 0.5)
  }

  // MARK: - Resolution Helpers

  private func isExecutableFile(_ path: String) -> Bool {
    var isDir: ObjCBool = false
    guard FileManager.default.fileExists(atPath: path, isDirectory: &isDir), !isDir.boolValue else {
      return false
    }
    return FileManager.default.isExecutableFile(atPath: path)
  }

  private func resolveNodeBinary() -> String? {
    let env = ProcessInfo.processInfo.environment

    if let envBin = env["ORBYN_NODE_BIN"], !envBin.isEmpty, isExecutableFile(envBin) {
      return envBin
    }

    for fixed in ["/opt/homebrew/bin/node", "/usr/local/bin/node"] {
      if isExecutableFile(fixed) {
        return fixed
      }
    }

    // ~/.nvm/versions/node/*/bin/node sorted newest first
    let nvmBase = (NSHomeDirectory() as NSString).appendingPathComponent(".nvm/versions/node")
    if let entries = try? FileManager.default.contentsOfDirectory(atPath: nvmBase) {
      let sorted = entries.sorted { lhs, rhs in
        compareSemverDescending(lhs, rhs)
      }
      for versionDir in sorted {
        let candidate = ((nvmBase as NSString).appendingPathComponent(versionDir) as NSString)
          .appendingPathComponent("bin/node")
        if isExecutableFile(candidate) {
          return candidate
        }
      }
    }

    if let pathEnv = env["PATH"], !pathEnv.isEmpty {
      for dir in pathEnv.split(separator: ":") {
        let candidate = (String(dir) as NSString).appendingPathComponent("node")
        if isExecutableFile(candidate) {
          return candidate
        }
      }
    }

    return nil
  }

  private func compareSemverDescending(_ a: String, _ b: String) -> Bool {
    let partsA = parseVersionParts(a)
    let partsB = parseVersionParts(b)
    for i in 0..<max(partsA.count, partsB.count) {
      let va = i < partsA.count ? partsA[i] : 0
      let vb = i < partsB.count ? partsB[i] : 0
      if va != vb {
        return va > vb
      }
    }
    return a > b
  }

  private func parseVersionParts(_ raw: String) -> [Int] {
    let trimmed = raw.hasPrefix("v") ? String(raw.dropFirst()) : raw
    return trimmed.split(separator: ".").map { Int($0) ?? 0 }
  }

  private func defaultManagedMirrorPath() -> String {
    let appSupport = FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask).first
      ?? URL(fileURLWithPath: (NSHomeDirectory() as NSString).appendingPathComponent("Library/Application Support"))
    return appSupport
      .appendingPathComponent("Orbyn Designs", isDirectory: true)
      .appendingPathComponent("orbyn-designs-mirror", isDirectory: true)
      .path
  }

  private func isValidDesignsRoot(_ path: String) -> Bool {
    guard !path.isEmpty else { return false }
    let productsPath = (path as NSString).appendingPathComponent("catalog/products.json")
    return FileManager.default.fileExists(atPath: productsPath)
  }

  private func resolveInitialDesignsRoot() -> (path: String, managedMirror: Bool)? {
    let env = ProcessInfo.processInfo.environment

    if let envRoot = env["ORBYN_DESIGNS_ROOT"], !envRoot.isEmpty {
      let managed = env["ORBYN_DESIGN_MANAGED_MIRROR"] == "1"
      return (envRoot, managed)
    }

    if let saved = UserDefaults.standard.string(forKey: "orbynDesignsRoot"), !saved.isEmpty {
      if isValidDesignsRoot(saved) {
        return (saved, false)
      }
      UserDefaults.standard.removeObject(forKey: "orbynDesignsRoot")
    }

    return (defaultManagedMirrorPath(), true)
  }

  private func promptForDesignsFolder(initialPath: String?) -> String? {
    let panel = NSOpenPanel()
    panel.title = "Open Orbyn Designs Folder"
    panel.message = "Select the orbyn-designs repository folder containing catalog/products.json."
    panel.prompt = "Select Folder"
    panel.canChooseFiles = false
    panel.canChooseDirectories = true
    panel.allowsMultipleSelection = false
    if let initialPath, !initialPath.isEmpty {
      panel.directoryURL = URL(fileURLWithPath: initialPath)
    }

    guard panel.runModal() == .OK, let url = panel.url else {
      return nil
    }
    let chosen = url.path
    if !isValidDesignsRoot(chosen) {
      let alert = NSAlert()
      alert.messageText = "Invalid Orbyn Designs Folder"
      alert.informativeText = "Expected catalog/products.json inside:\n\(chosen)"
      alert.alertStyle = .warning
      alert.runModal()
      return nil
    }
    return chosen
  }

  // MARK: - Port & Process Management

  private func findAvailablePort(preferred: UInt16 = 4175) -> UInt16? {
    if canBindLocalhostPort(preferred) {
      return preferred
    }
    return bindEphemeralLocalhostPort()
  }

  private func canBindLocalhostPort(_ port: UInt16) -> Bool {
    let fd = socket(AF_INET, SOCK_STREAM, 0)
    guard fd >= 0 else { return false }
    defer { Darwin.close(fd) }

    var reuse: Int32 = 1
    setsockopt(fd, SOL_SOCKET, SO_REUSEADDR, &reuse, socklen_t(MemoryLayout<Int32>.size))

    var addr = sockaddr_in()
    addr.sin_len = UInt8(MemoryLayout<sockaddr_in>.size)
    addr.sin_family = sa_family_t(AF_INET)
    addr.sin_port = port.bigEndian
    addr.sin_addr = in_addr(s_addr: inet_addr("127.0.0.1"))

    let res = withUnsafePointer(to: &addr) {
      $0.withMemoryRebound(to: sockaddr.self, capacity: 1) {
        Darwin.bind(fd, $0, socklen_t(MemoryLayout<sockaddr_in>.size))
      }
    }
    return res == 0
  }

  private func bindEphemeralLocalhostPort() -> UInt16? {
    let fd = socket(AF_INET, SOCK_STREAM, 0)
    guard fd >= 0 else { return nil }
    defer { Darwin.close(fd) }

    var addr = sockaddr_in()
    addr.sin_len = UInt8(MemoryLayout<sockaddr_in>.size)
    addr.sin_family = sa_family_t(AF_INET)
    addr.sin_port = 0
    addr.sin_addr = in_addr(s_addr: inet_addr("127.0.0.1"))

    let bindRes = withUnsafePointer(to: &addr) {
      $0.withMemoryRebound(to: sockaddr.self, capacity: 1) {
        Darwin.bind(fd, $0, socklen_t(MemoryLayout<sockaddr_in>.size))
      }
    }
    guard bindRes == 0 else { return nil }

    var boundAddr = sockaddr_in()
    var len = socklen_t(MemoryLayout<sockaddr_in>.size)
    let nameRes = withUnsafeMutablePointer(to: &boundAddr) {
      $0.withMemoryRebound(to: sockaddr.self, capacity: 1) {
        Darwin.getsockname(fd, $0, &len)
      }
    }
    guard nameRes == 0 else { return nil }
    return UInt16(bigEndian: boundAddr.sin_port)
  }

  private func stopServer() {
    stdoutPipe?.fileHandleForReading.readabilityHandler = nil
    stderrPipe?.fileHandleForReading.readabilityHandler = nil
    stdoutPipe = nil
    stderrPipe = nil

    guard let proc = serverProcess else { return }
    serverProcess = nil

    if proc.isRunning {
      let pid = proc.processIdentifier
      proc.terminate()
      let deadline = Date().addingTimeInterval(0.5)
      while proc.isRunning && Date() < deadline {
        Thread.sleep(forTimeInterval: 0.02)
      }
      if proc.isRunning && pid > 0 {
        kill(pid, SIGKILL)
      }
    }
  }

  private func startServerAndLoad(nodeBin: String, repoRoot: String, managedMirror: Bool) {
    startupTask?.cancel()
    stopServer()
    logBuffer.clear()

    guard let resourcePath = Bundle.main.resourcePath else {
      showFatalAlert(title: "Bundle Error", message: "Application Resources directory could not be located.")
      return
    }

    let serverScript = (resourcePath as NSString).appendingPathComponent("server/index.mjs")
    let distDir = (resourcePath as NSString).appendingPathComponent("dist")

    guard FileManager.default.fileExists(atPath: serverScript) else {
      showFatalAlert(title: "Bundle Error", message: "Bundled server script missing at \(serverScript).")
      return
    }

    if managedMirror {
      let parentDir = (repoRoot as NSString).deletingLastPathComponent
      try? FileManager.default.createDirectory(atPath: parentDir, withIntermediateDirectories: true)
    }

    guard let port = findAvailablePort(preferred: 4175) else {
      showFatalAlert(title: "Port Error", message: "Unable to allocate a localhost port for the Orbyn Designs server.")
      return
    }

    activePort = port
    activeRepoRoot = repoRoot
    activeManagedMirror = managedMirror
    window.title = managedMirror ? "Orbyn Designs" : "Orbyn Designs — \((repoRoot as NSString).lastPathComponent)"
    loadStartupPlaceholder(message: "Starting Orbyn Designs on 127.0.0.1:\(port)…")

    let proc = Process()
    proc.executableURL = URL(fileURLWithPath: nodeBin)
    proc.arguments = [serverScript]
    if FileManager.default.fileExists(atPath: repoRoot) {
      proc.currentDirectoryURL = URL(fileURLWithPath: repoRoot)
    } else {
      let parentDir = (repoRoot as NSString).deletingLastPathComponent
      proc.currentDirectoryURL = URL(fileURLWithPath: parentDir)
    }

    var env = ProcessInfo.processInfo.environment
    env["ORBYN_DESIGN_PORT"] = "\(port)"
    env["ORBYN_DESIGNS_ROOT"] = repoRoot
    env["ORBYN_DESIGN_DIST"] = distDir
    if (env["ORBYN_DESIGN_SYNC_URL"] ?? "").isEmpty {
      env["ORBYN_DESIGN_SYNC_URL"] = defaultSyncURL
    }
    env["ORBYN_DESIGN_MANAGED_MIRROR"] = managedMirror ? "1" : "0"
    proc.environment = env

    let outPipe = Pipe()
    let errPipe = Pipe()
    proc.standardOutput = outPipe
    proc.standardError = errPipe

    let buffer = logBuffer
    outPipe.fileHandleForReading.readabilityHandler = { handle in
      let data = handle.availableData
      if data.isEmpty {
        handle.readabilityHandler = nil
      } else if let text = String(data: data, encoding: .utf8) {
        buffer.append(text)
      }
    }
    errPipe.fileHandleForReading.readabilityHandler = { handle in
      let data = handle.availableData
      if data.isEmpty {
        handle.readabilityHandler = nil
      } else if let text = String(data: data, encoding: .utf8) {
        buffer.append(text)
      }
    }

    do {
      try proc.run()
    } catch {
      showFatalAlert(title: "Server Launch Failed", message: "Could not start Node server: \(error.localizedDescription)")
      return
    }

    serverProcess = proc
    stdoutPipe = outPipe
    stderrPipe = errPipe

    startupTask = Task { @MainActor [weak self] in
      guard let self else { return }
      let healthURL = URL(string: "http://127.0.0.1:\(port)/api/sync-status")!
      let appURL = URL(string: "http://127.0.0.1:\(port)/")!

      let config = URLSessionConfiguration.ephemeral
      config.timeoutIntervalForRequest = 0.75
      let session = URLSession(configuration: config)

      let deadline = Date().addingTimeInterval(10.0)
      while !Task.isCancelled && Date() < deadline {
        if let activeProc = self.serverProcess, !activeProc.isRunning {
          let logs = self.logBuffer.snapshot().trimmingCharacters(in: .whitespacesAndNewlines)
          self.showFatalAlert(
            title: "Server Exited Unexpectedly",
            message: logs.isEmpty ? "The local server exited with status \(activeProc.terminationStatus)." : logs
          )
          return
        }

        do {
          var req = URLRequest(url: healthURL)
          req.cachePolicy = .reloadIgnoringLocalCacheData
          let (_, response) = try await session.data(for: req)
          if let http = response as? HTTPURLResponse, http.statusCode == 200 {
            if !Task.isCancelled {
              self.webView.load(URLRequest(url: appURL))
            }
            return
          }
        } catch {
          // Server not ready yet; keep polling until deadline.
        }

        try? await Task.sleep(for: .milliseconds(100))
      }

      if !Task.isCancelled {
        let logs = self.logBuffer.snapshot().trimmingCharacters(in: .whitespacesAndNewlines)
        self.showFatalAlert(
          title: "Server Timed Out",
          message: logs.isEmpty ? "Timed out waiting for http://127.0.0.1:\(port)/api/sync-status." : logs
        )
      }
    }
  }

  private func showFatalAlert(title: String, message: String) {
    let alert = NSAlert()
    alert.messageText = title
    alert.informativeText = message
    alert.alertStyle = .critical
    alert.runModal()
  }

  // MARK: - WKNavigationDelegate & WKUIDelegate & WKDownloadDelegate

  func webView(
    _ webView: WKWebView,
    decidePolicyFor navigationAction: WKNavigationAction,
    decisionHandler: @escaping @MainActor (WKNavigationActionPolicy) -> Void
  ) {
    if navigationAction.shouldPerformDownload {
      decisionHandler(.download)
      return
    }
    if navigationAction.navigationType == .linkActivated,
       let url = navigationAction.request.url,
       let host = url.host,
       host != "127.0.0.1",
       host != "localhost" {
      NSWorkspace.shared.open(url)
      decisionHandler(.cancel)
      return
    }
    decisionHandler(.allow)
  }

  func webView(
    _ webView: WKWebView,
    decidePolicyFor navigationResponse: WKNavigationResponse,
    decisionHandler: @escaping @MainActor (WKNavigationResponsePolicy) -> Void
  ) {
    if !navigationResponse.canShowMIMEType {
      decisionHandler(.download)
      return
    }
    decisionHandler(.allow)
  }

  func webView(_ webView: WKWebView, navigationAction: WKNavigationAction, didBecome download: WKDownload) {
    download.delegate = self
  }

  func webView(_ webView: WKWebView, navigationResponse: WKNavigationResponse, didBecome download: WKDownload) {
    download.delegate = self
  }

  func download(
    _ download: WKDownload,
    decideDestinationUsing response: URLResponse,
    suggestedFilename: String,
    completionHandler: @escaping @MainActor (URL?) -> Void
  ) {
    let panel = NSSavePanel()
    panel.nameFieldStringValue = suggestedFilename
    panel.beginSheetModal(for: window) { result in
      if result == .OK {
        completionHandler(panel.url)
      } else {
        completionHandler(nil)
      }
    }
  }

  func webView(
    _ webView: WKWebView,
    createWebViewWith configuration: WKWebViewConfiguration,
    for navigationAction: WKNavigationAction,
    windowFeatures: WKWindowFeatures
  ) -> WKWebView? {
    if let url = navigationAction.request.url {
      if url.host == "127.0.0.1" || url.host == "localhost" {
        webView.load(navigationAction.request)
      } else {
        NSWorkspace.shared.open(url)
      }
    }
    return nil
  }

  func webView(
    _ webView: WKWebView,
    runJavaScriptAlertPanelWithMessage message: String,
    initiatedByFrame frame: WKFrameInfo,
    completionHandler: @escaping @MainActor () -> Void
  ) {
    let alert = NSAlert()
    alert.messageText = "Orbyn Designs"
    alert.informativeText = message
    alert.addButton(withTitle: "OK")
    alert.beginSheetModal(for: window) { _ in
      completionHandler()
    }
  }

  func webView(
    _ webView: WKWebView,
    runJavaScriptConfirmPanelWithMessage message: String,
    initiatedByFrame frame: WKFrameInfo,
    completionHandler: @escaping @MainActor (Bool) -> Void
  ) {
    let alert = NSAlert()
    alert.messageText = "Orbyn Designs"
    alert.informativeText = message
    alert.addButton(withTitle: "OK")
    alert.addButton(withTitle: "Cancel")
    alert.beginSheetModal(for: window) { response in
      completionHandler(response == .alertFirstButtonReturn)
    }
  }

  func webView(
    _ webView: WKWebView,
    runJavaScriptTextInputPanelWithPrompt prompt: String,
    defaultText: String?,
    initiatedByFrame frame: WKFrameInfo,
    completionHandler: @escaping @MainActor (String?) -> Void
  ) {
    let alert = NSAlert()
    alert.messageText = prompt
    alert.addButton(withTitle: "OK")
    alert.addButton(withTitle: "Cancel")
    let input = NSTextField(frame: NSRect(x: 0, y: 0, width: 280, height: 24))
    input.stringValue = defaultText ?? ""
    alert.accessoryView = input
    alert.beginSheetModal(for: window) { response in
      completionHandler(response == .alertFirstButtonReturn ? input.stringValue : nil)
    }
  }
}

let app = NSApplication.shared
let delegate = AppDelegate()
app.delegate = delegate
app.run()
