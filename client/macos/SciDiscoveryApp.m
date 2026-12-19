#import <Cocoa/Cocoa.h>
#import <WebKit/WebKit.h>

@interface AppDelegate : NSObject <NSApplicationDelegate, NSWindowDelegate, WKUIDelegate, WKScriptMessageHandler>
@property (strong, nonatomic) NSWindow *window;
@property (strong, nonatomic) WKWebView *webView;
@property (strong, nonatomic) NSTask *backendTask;
@property (strong, nonatomic) NSStatusItem *statusItem;
@property (assign, nonatomic) NSInteger port;
@property (copy, nonatomic) NSString *pendingOpenFilePath;
@property (assign, nonatomic) BOOL pageLoaded;
@end

@implementation AppDelegate

- (void)applicationDidFinishLaunching:(NSNotification *)notification {
    self.port = 8788;
    self.pageLoaded = NO;
    [self setupMainMenu];
    [self setupStatusBarItem];
    [self startBackendIfNeeded];

    NSRect frame = NSMakeRect(0, 0, 1380, 880);
    NSWindowStyleMask style = NSWindowStyleMaskTitled |
                              NSWindowStyleMaskClosable |
                              NSWindowStyleMaskMiniaturizable |
                              NSWindowStyleMaskResizable |
                              NSWindowStyleMaskFullSizeContentView;

    self.window = [[NSWindow alloc] initWithContentRect:frame
                                              styleMask:style
                                                backing:NSBackingStoreBuffered
                                                  defer:NO];
    self.window.title = @"SciDiscovery · Lean 4 科学发现与自进化";
    self.window.titleVisibility = NSWindowTitleHidden;
    self.window.titlebarAppearsTransparent = YES;
    self.window.movableByWindowBackground = NO;
    self.window.minSize = NSMakeSize(960, 620);
    self.window.backgroundColor = [NSColor colorWithCalibratedRed:0.969 green:0.973 blue:0.961 alpha:1.0];

    // Attach modern spacious macOS toolbar for Claude-for-Mac traffic-light inset
    NSToolbar *tb = [[NSToolbar alloc] initWithIdentifier:@"SciDiscoveryUnifiedToolbar"];
    self.window.toolbar = tb;
    if ([self.window respondsToSelector:@selector(setToolbarStyle:)]) {
        self.window.toolbarStyle = NSWindowToolbarStyleUnifiedCompact;
    }

    [self.window center];
    self.window.delegate = self;

    // Configure WKWebView with native macBridge & `.is-mac-app` class injection
    WKWebViewConfiguration *cfg = [[WKWebViewConfiguration alloc] init];
    [cfg.preferences setValue:@YES forKey:@"developerExtrasEnabled"];

    WKUserContentController *ucc = [[WKUserContentController alloc] init];
    NSString *bootJS = @"document.documentElement.classList.add('is-mac-app');";
    WKUserScript *uScript = [[WKUserScript alloc] initWithSource:bootJS
                                                   injectionTime:WKUserScriptInjectionTimeAtDocumentStart
                                                forMainFrameOnly:YES];
    [ucc addUserScript:uScript];
    [ucc addScriptMessageHandler:self name:@"macBridge"];
    cfg.userContentController = ucc;

    self.webView = [[WKWebView alloc] initWithFrame:frame configuration:cfg];
    self.webView.autoresizingMask = NSViewWidthSizable | NSViewHeightSizable;
    self.webView.UIDelegate = self;
    if ([self.webView respondsToSelector:@selector(setValue:forKey:)]) {
        [self.webView setValue:@NO forKey:@"drawsBackground"];
    }
    self.window.contentView = self.webView;

    [self.window makeKeyAndOrderFront:nil];
    [NSApp activateIgnoringOtherApps:YES];

    [self waitForServerAndLoad:@40];

    // Self-healing background watchdog: automatically respawn `server.py` if an external server stops
    [NSTimer scheduledTimerWithTimeInterval:4.0 repeats:YES block:^(NSTimer * _Nonnull timer) {
        if (self.backendTask && self.backendTask.isRunning) return;
        dispatch_async(dispatch_get_global_queue(QOS_CLASS_UTILITY, 0), ^{
            if (![self isPortListening]) {
                dispatch_async(dispatch_get_main_queue(), ^{
                    [self startBackendIfNeeded];
                });
            }
        });
    }];
}

// -----------------------------------------------------------------------------
// Smart Engine Repository Locator (works inside repo, in /Applications, or .dmg)
// -----------------------------------------------------------------------------
- (NSString *)resolveRepoRoot {
    NSFileManager *fm = [NSFileManager defaultManager];

    // 1. Check relative ancestors (e.g. `<repo>/dist/SciDiscovery.app` or `<repo>/client/macos/...`)
    NSURL *cur = [[NSBundle mainBundle] bundleURL];
    for (int i = 0; i < 4; i++) {
        cur = [cur URLByDeletingLastPathComponent];
        NSString *cand = cur.path;
        if ([fm fileExistsAtPath:[cand stringByAppendingPathComponent:@"client/server.py"]] &&
            [fm fileExistsAtPath:[cand stringByAppendingPathComponent:@"engine/discovery_cli.py"]]) {
            [[NSUserDefaults standardUserDefaults] setObject:cand forKey:@"SciDiscoveryRepoRoot"];
            return cand;
        }
    }

    // 2. Check bundled `Contents/Resources/engine_root.txt`
    NSString *embeddedTxt = [[NSBundle mainBundle] pathForResource:@"engine_root" ofType:@"txt"];
    if (embeddedTxt) {
        NSString *cand = [[NSString stringWithContentsOfFile:embeddedTxt encoding:NSUTF8StringEncoding error:nil]
                          stringByTrimmingCharactersInSet:[NSCharacterSet whitespaceAndNewlineCharacterSet]];
        if (cand.length > 0 && [fm fileExistsAtPath:[cand stringByAppendingPathComponent:@"client/server.py"]]) {
            return cand;
        }
    }

    // 3. Check persisted NSUserDefaults
    NSString *saved = [[NSUserDefaults standardUserDefaults] stringForKey:@"SciDiscoveryRepoRoot"];
    if (saved.length > 0 && [fm fileExistsAtPath:[saved stringByAppendingPathComponent:@"client/server.py"]]) {
        return saved;
    }

    // 4. Ask user once via NSOpenPanel if moved to another machine/folder
    NSOpenPanel *panel = [NSOpenPanel openPanel];
    panel.title = @"选择 lean4-discovery-dsh 引擎工作区目录";
    panel.message = @"首次在独立目录运行，请选择包含 engine/ 与 lean_workspace/ 的引擎根目录：";
    panel.canChooseFiles = NO;
    panel.canChooseDirectories = YES;
    panel.allowsMultipleSelection = NO;
    if ([panel runModal] == NSModalResponseOK && panel.URL) {
        NSString *chosen = panel.URL.path;
        [[NSUserDefaults standardUserDefaults] setObject:chosen forKey:@"SciDiscoveryRepoRoot"];
        return chosen;
    }
    return @"";
}

- (BOOL)isPortListening {
    NSString *urlStr = [NSString stringWithFormat:@"http://127.0.0.1:%ld/api/bootstrap", (long)self.port];
    NSURL *url = [NSURL URLWithString:urlStr];
    NSMutableURLRequest *req = [NSMutableURLRequest requestWithURL:url
                                                       cachePolicy:NSURLRequestReloadIgnoringLocalCacheData
                                                   timeoutInterval:0.35];
    dispatch_semaphore_t sem = dispatch_semaphore_create(0);
    __block BOOL ok = NO;
    [[[NSURLSession sharedSession] dataTaskWithRequest:req
                                     completionHandler:^(NSData *data, NSURLResponse *resp, NSError *err) {
        if ([resp isKindOfClass:[NSHTTPURLResponse class]]) {
            if (((NSHTTPURLResponse *)resp).statusCode == 200) ok = YES;
        }
        dispatch_semaphore_signal(sem);
    }] resume];
    dispatch_semaphore_wait(sem, dispatch_time(DISPATCH_TIME_NOW, (int64_t)(0.45 * NSEC_PER_SEC)));
    return ok;
}

- (void)startBackendIfNeeded {
    if ([self isPortListening]) return;
    NSString *repoRoot = [self resolveRepoRoot];
    if (repoRoot.length == 0) return;

    NSString *pyPath = [repoRoot stringByAppendingPathComponent:@".venv/bin/python"];
    if (![[NSFileManager defaultManager] isExecutableFileAtPath:pyPath]) {
        pyPath = @"/usr/bin/python3";
    }
    NSString *serverScript = [repoRoot stringByAppendingPathComponent:@"client/server.py"];
    if (![[NSFileManager defaultManager] fileExistsAtPath:serverScript]) return;

    NSTask *task = [[NSTask alloc] init];
    task.executableURL = [NSURL fileURLWithPath:pyPath];
    task.arguments = @[serverScript, @"--port", [NSString stringWithFormat:@"%ld", (long)self.port]];
    task.currentDirectoryURL = [NSURL fileURLWithPath:repoRoot];

    NSMutableDictionary *env = [[[NSProcessInfo processInfo] environment] mutableCopy];
    NSString *elanBin = [NSHomeDirectory() stringByAppendingPathComponent:@".elan/bin"];
    env[@"PATH"] = [NSString stringWithFormat:@"%@:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin", elanBin];
    task.environment = env;
    NSError *err = nil;
    [task launchAndReturnError:&err];
    if (!err) {
        self.backendTask = task;
    }
}

- (void)waitForServerAndLoad:(NSNumber *)retriesObj {
    NSInteger retries = [retriesObj integerValue];
    if ([self isPortListening]) {
        NSString *urlStr = [NSString stringWithFormat:@"http://127.0.0.1:%ld/", (long)self.port];
        NSURLRequest *req = [NSURLRequest requestWithURL:[NSURL URLWithString:urlStr]
                                             cachePolicy:NSURLRequestReloadIgnoringLocalCacheData
                                         timeoutInterval:15.0];
        [self.webView loadRequest:req];
        self.pageLoaded = YES;
        if (self.pendingOpenFilePath) {
            NSString *fp = self.pendingOpenFilePath;
            self.pendingOpenFilePath = nil;
            dispatch_after(dispatch_time(DISPATCH_TIME_NOW, (int64_t)(0.9 * NSEC_PER_SEC)), dispatch_get_main_queue(), ^{
                [self importLocalFileIntoWeb:fp];
            });
        }
        return;
    }
    if (retries <= 0) {
        [self.webView loadHTMLString:@"<div style='font-family:-apple-system,sans-serif;padding:56px;color:#1E6B4E;'><h2>SciDiscovery 本地引擎启动超时</h2><p>请确认引擎目录包含 <code>.venv/bin/python</code> 与 <code>client/server.py</code>。</p></div>" baseURL:nil];
        return;
    }
    [self performSelector:@selector(waitForServerAndLoad:) withObject:@(retries - 1) afterDelay:0.2];
}

// -----------------------------------------------------------------------------
// JavaScript <-> Native Cocoa Bridge (`window.webkit.messageHandlers.macBridge`)
// -----------------------------------------------------------------------------
- (void)userContentController:(WKUserContentController *)userContentController
      didReceiveScriptMessage:(WKScriptMessage *)message {
    if (![message.body isKindOfClass:[NSDictionary class]]) return;
    NSDictionary *body = (NSDictionary *)message.body;
    NSString *action = body[@"action"];

    if ([action isEqualToString:@"startWindowDrag"]) {
        NSEvent *ev = [NSApp currentEvent];
        if (ev) {
            [self.window performWindowDragWithEvent:ev];
        }
    } else if ([action isEqualToString:@"zoomWindow"]) {
        [self.window performZoom:nil];
    } else if ([action isEqualToString:@"saveFile"]) {
        NSString *fname = body[@"filename"] ?: @"Artifact.lean";
        NSString *content = body[@"content"] ?: @"";
        NSSavePanel *sp = [NSSavePanel savePanel];
        sp.nameFieldStringValue = fname;
        sp.canCreateDirectories = YES;
        [sp beginSheetModalForWindow:self.window completionHandler:^(NSModalResponse res) {
            if (res == NSModalResponseOK && sp.URL) {
                [content writeToURL:sp.URL atomically:YES encoding:NSUTF8StringEncoding error:nil];
            }
        }];
    } else if ([action isEqualToString:@"clearWebCache"]) {
        NSSet *cacheTypes = [NSSet setWithArray:@[WKWebsiteDataTypeDiskCache, WKWebsiteDataTypeMemoryCache]];
        [[WKWebsiteDataStore defaultDataStore] removeDataOfTypes:cacheTypes
                                                   modifiedSince:[NSDate dateWithTimeIntervalSince1970:0]
                                               completionHandler:^{}];
    } else if ([action isEqualToString:@"updateStatusBar"]) {
        NSNumber *toks = body[@"tokens"] ?: @0;
        NSNumber *gates = body[@"zeroTokenGates"] ?: @0;
        if (self.statusItem && self.statusItem.button) {
            if ([toks integerValue] > 0 || [gates integerValue] > 0) {
                self.statusItem.button.title = [NSString stringWithFormat:@"∀ %@t", toks];
            } else {
                self.statusItem.button.title = @"∀";
            }
        }
    }
}

- (void)sendWebCommand:(NSString *)cmd payload:(NSDictionary *)payload {
    [self showMainWindow:nil];
    NSString *jsonPayload = @"null";
    if (payload) {
        NSData *d = [NSJSONSerialization dataWithJSONObject:payload options:0 error:nil];
        if (d) jsonPayload = [[NSString alloc] initWithData:d encoding:NSUTF8StringEncoding];
    }
    NSString *js = [NSString stringWithFormat:@"window.macAppCommand && window.macAppCommand('%@', %@);", cmd, jsonPayload];
    [self.webView evaluateJavaScript:js completionHandler:nil];
}

// -----------------------------------------------------------------------------
// Finder File Open (`⌘O` & Dock Drag-and-Drop) + `<input type="file">` Delegate
// -----------------------------------------------------------------------------
- (void)importLocalFileIntoWeb:(NSString *)path {
    NSError *err = nil;
    NSString *content = [NSString stringWithContentsOfFile:path encoding:NSUTF8StringEncoding error:&err];
    if (!content) return;
    [self sendWebCommand:@"imported_file" payload:@{
        @"filename": [path lastPathComponent],
        @"content": content
    }];
}

- (BOOL)application:(NSApplication *)sender openFile:(NSString *)filename {
    if (!self.pageLoaded) {
        self.pendingOpenFilePath = filename;
        return YES;
    }
    [self importLocalFileIntoWeb:filename];
    return YES;
}

- (void)webView:(WKWebView *)webView
runOpenPanelWithParameters:(WKOpenPanelParameters *)parameters
initiatedByFrame:(WKFrameInfo *)frame
completionHandler:(void (^)(NSArray<NSURL *> *URLs))completionHandler {
    NSOpenPanel *panel = [NSOpenPanel openPanel];
    panel.canChooseFiles = YES;
    panel.canChooseDirectories = NO;
    panel.allowsMultipleSelection = parameters.allowsMultipleSelection;
    [panel beginSheetModalForWindow:self.window completionHandler:^(NSModalResponse result) {
        completionHandler(result == NSModalResponseOK ? panel.URLs : nil);
    }];
}

// -----------------------------------------------------------------------------
// Native macOS Menu Bar Actions & System Status Bar Item (`NSStatusItem`)
// -----------------------------------------------------------------------------
- (void)showMainWindow:(id)sender {
    if (!self.window.isVisible) {
        [self.window makeKeyAndOrderFront:nil];
    }
    [NSApp activateIgnoringOtherApps:YES];
}

- (void)actionAbout:(id)sender {
    [NSApp orderFrontStandardAboutPanelWithOptions:@{
        NSAboutPanelOptionApplicationName: @"SciDiscovery for Mac",
        NSAboutPanelOptionApplicationVersion: @"v2.6.0-dual-gear (Claude-Green Edition)",
        @"Credits": [[NSAttributedString alloc] initWithString:@"Lean 4 + Mathlib4 科学发现、P0 实验数据有效窗口整编、多模型异构 Token 调动与 Harness² 自进化客户端"]
    }];
}

- (void)actionNewSession:(id)sender { [self sendWebCommand:@"new_session" payload:nil]; }
- (void)actionOpenSettings:(id)sender { [self sendWebCommand:@"open_settings" payload:nil]; }
- (void)actionOpenProviders:(id)sender { [self sendWebCommand:@"open_providers" payload:nil]; }
- (void)actionOpenLedger:(id)sender { [self sendWebCommand:@"open_ledger" payload:nil]; }
- (void)actionExportArtifact:(id)sender { [self sendWebCommand:@"export_artifact" payload:nil]; }
- (void)actionToggleSidebar:(id)sender { [self sendWebCommand:@"toggle_sidebar" payload:nil]; }
- (void)actionToggleDrawer:(id)sender { [self sendWebCommand:@"toggle_drawer" payload:nil]; }
- (void)actionToggleTheme:(id)sender { [self sendWebCommand:@"toggle_theme" payload:nil]; }
- (void)actionRunP0:(id)sender { [self sendWebCommand:@"run_p0" payload:nil]; }
- (void)actionRunCrucial:(id)sender { [self sendWebCommand:@"run_crucial" payload:nil]; }
- (void)actionRunLeanVerify:(id)sender { [self sendWebCommand:@"run_lean_verify" payload:nil]; }
- (void)actionRunLecture:(id)sender { [self sendWebCommand:@"run_lecture" payload:nil]; }
- (void)actionRunCompass:(id)sender { [self sendWebCommand:@"run_compass" payload:nil]; }
- (void)actionOpenRSI:(id)sender { [self sendWebCommand:@"open_rsi" payload:nil]; }

- (void)reloadWebWithBackendRestart:(BOOL)forceRestart {
    NSSet *cacheTypes = [NSSet setWithArray:@[WKWebsiteDataTypeDiskCache, WKWebsiteDataTypeMemoryCache]];
    [[WKWebsiteDataStore defaultDataStore] removeDataOfTypes:cacheTypes
                                               modifiedSince:[NSDate dateWithTimeIntervalSince1970:0]
                                           completionHandler:^{}];
    NSString *js = [NSString stringWithFormat:
        @"(function(){ if (window.macAppCommand && typeof triggerVersionRefresh === 'function') { window.macAppCommand('refresh_version', {force_restart: %@}); return 'BRIDGE'; } return 'RAW'; })();",
        forceRestart ? @"true" : @"false"];
    [self.webView evaluateJavaScript:js completionHandler:^(id res, NSError *err) {
        if (err || ![res isKindOfClass:[NSString class]] || ![(NSString *)res isEqualToString:@"BRIDGE"]) {
            [self.webView reloadFromOrigin];
        }
    }];
}

- (void)actionReloadWeb:(id)sender { [self reloadWebWithBackendRestart:NO]; }
- (void)actionForceReloadEngine:(id)sender { [self reloadWebWithBackendRestart:YES]; }

- (void)actionImportFileDialog:(id)sender {
    NSOpenPanel *panel = [NSOpenPanel openPanel];
    panel.title = @"导入实验数据 (.csv/.tsv/.dat/.txt) 或 Lean 4 源码 (.lean)";
    panel.canChooseFiles = YES;
    panel.canChooseDirectories = NO;
    panel.allowsMultipleSelection = NO;
    [panel beginSheetModalForWindow:self.window completionHandler:^(NSModalResponse res) {
        if (res == NSModalResponseOK && panel.URL) {
            [self importLocalFileIntoWeb:panel.URL.path];
        }
    }];
}

- (void)setupStatusBarItem {
    self.statusItem = [[NSStatusBar systemStatusBar] statusItemWithLength:NSVariableStatusItemLength];
    if (self.statusItem.button) {
        self.statusItem.button.title = @"∀";
        self.statusItem.button.toolTip = @"SciDiscovery · Lean 4 科学发现与自进化";
    }
    NSMenu *sMenu = [[NSMenu alloc] init];
    [sMenu addItemWithTitle:@"打开 SciDiscovery 主窗口" action:@selector(showMainWindow:) keyEquivalent:@""];
    [sMenu addItem:[NSMenuItem separatorItem]];
    [sMenu addItemWithTitle:@"新建科学发现课题" action:@selector(actionNewSession:) keyEquivalent:@""];
    [sMenu addItemWithTitle:@"🧭 课题探索与重要问题罗盘 (物理/生命科学)" action:@selector(actionRunCompass:) keyEquivalent:@""];
    [sMenu addItemWithTitle:@"中英双语零跳步演算讲义 (中/EN)" action:@selector(actionRunLecture:) keyEquivalent:@""];
    [sMenu addItemWithTitle:@"P0 · 整编混乱实验数据" action:@selector(actionRunP0:) keyEquivalent:@""];
    [sMenu addItemWithTitle:@"Token 调动与 API 平台设置…" action:@selector(actionOpenSettings:) keyEquivalent:@""];
    [sMenu addItemWithTitle:@"↻ 刷新至最新版本" action:@selector(actionReloadWeb:) keyEquivalent:@""];
    [sMenu addItem:[NSMenuItem separatorItem]];
    [sMenu addItemWithTitle:@"退出 SciDiscovery" action:@selector(terminate:) keyEquivalent:@""];
    self.statusItem.menu = sMenu;
}

- (void)setupMainMenu {
    NSMenu *menubar = [[NSMenu alloc] init];

    // 1. App Menu
    NSMenuItem *appItem = [[NSMenuItem alloc] init];
    [menubar addItem:appItem];
    NSMenu *appMenu = [[NSMenu alloc] init];
    [appMenu addItemWithTitle:@"关于 SciDiscovery" action:@selector(actionAbout:) keyEquivalent:@""];
    [appMenu addItem:[NSMenuItem separatorItem]];
    [appMenu addItemWithTitle:@"Token 调动与模型路由设置…" action:@selector(actionOpenSettings:) keyEquivalent:@","];
    NSMenuItem *keyItem = [appMenu addItemWithTitle:@"管理 API Keys (macOS 钥匙串)…" action:@selector(actionOpenProviders:) keyEquivalent:@"k"];
    keyItem.keyEquivalentModifierMask = NSEventModifierFlagCommand | NSEventModifierFlagShift;
    [appMenu addItemWithTitle:@"查看 Token 账本与零 Token 省流统计…" action:@selector(actionOpenLedger:) keyEquivalent:@""];
    [appMenu addItem:[NSMenuItem separatorItem]];
    [appMenu addItemWithTitle:@"隐藏 SciDiscovery" action:@selector(hide:) keyEquivalent:@"h"];
    [appMenu addItemWithTitle:@"退出 SciDiscovery" action:@selector(terminate:) keyEquivalent:@"q"];
    appItem.submenu = appMenu;

    // 2. Research Menu
    NSMenuItem *resItem = [[NSMenuItem alloc] init];
    [menubar addItem:resItem];
    NSMenu *resMenu = [[NSMenu alloc] initWithTitle:@"课题"];
    [resMenu addItemWithTitle:@"新建科学发现课题" action:@selector(actionNewSession:) keyEquivalent:@"n"];
    [resMenu addItemWithTitle:@"导入原始实验数据或 Lean 文件…" action:@selector(actionImportFileDialog:) keyEquivalent:@"o"];
    [resMenu addItemWithTitle:@"导出当前产物 (.lean / .md)…" action:@selector(actionExportArtifact:) keyEquivalent:@"s"];
    [resMenu addItem:[NSMenuItem separatorItem]];
    [resMenu addItemWithTitle:@"运行 P0 混乱实验数据预整编 (0-Token)" action:@selector(actionRunP0:) keyEquivalent:@"1"];
    [resMenu addItemWithTitle:@"编译判决性实验 Lean 4 分离定理 (0-Token)" action:@selector(actionRunCrucial:) keyEquivalent:@"2"];
    [resMenu addItemWithTitle:@"运行 Lean 4 + Mathlib4 即时核验 (0-Token)" action:@selector(actionRunLeanVerify:) keyEquivalent:@"3"];
    [resMenu addItemWithTitle:@"巡检 Harness² 自进化记忆与 12-TCB 指纹" action:@selector(actionOpenRSI:) keyEquivalent:@"4"];
    [resMenu addItemWithTitle:@"生成中英双语零跳步可展开演算讲义 (中/EN)" action:@selector(actionRunLecture:) keyEquivalent:@"5"];
    [resMenu addItemWithTitle:@"🧭 课题探索与重要问题寻题罗盘 (物理/生命科学)" action:@selector(actionRunCompass:) keyEquivalent:@"6"];
    resItem.submenu = resMenu;

    // 3. Edit Menu
    NSMenuItem *editItem = [[NSMenuItem alloc] init];
    [menubar addItem:editItem];
    NSMenu *editMenu = [[NSMenu alloc] initWithTitle:@"编辑"];
    [editMenu addItemWithTitle:@"撤销" action:@selector(undo:) keyEquivalent:@"z"];
    NSMenuItem *redoItem = [editMenu addItemWithTitle:@"重做" action:@selector(redo:) keyEquivalent:@"Z"];
    redoItem.keyEquivalentModifierMask = NSEventModifierFlagCommand | NSEventModifierFlagShift;
    [editMenu addItem:[NSMenuItem separatorItem]];
    [editMenu addItemWithTitle:@"剪切" action:@selector(cut:) keyEquivalent:@"x"];
    [editMenu addItemWithTitle:@"拷贝" action:@selector(copy:) keyEquivalent:@"c"];
    [editMenu addItemWithTitle:@"粘贴" action:@selector(paste:) keyEquivalent:@"v"];
    [editMenu addItemWithTitle:@"全选" action:@selector(selectAll:) keyEquivalent:@"a"];
    editItem.submenu = editMenu;

    // 4. View Menu
    NSMenuItem *viewItem = [[NSMenuItem alloc] init];
    [menubar addItem:viewItem];
    NSMenu *viewMenu = [[NSMenu alloc] initWithTitle:@"视图"];
    [viewMenu addItemWithTitle:@"显示 / 隐藏左侧导航栏" action:@selector(actionToggleSidebar:) keyEquivalent:@"\\"];
    NSMenuItem *drwItem = [viewMenu addItemWithTitle:@"显示 / 隐藏右侧产物面板" action:@selector(actionToggleDrawer:) keyEquivalent:@"a"];
    drwItem.keyEquivalentModifierMask = NSEventModifierFlagCommand | NSEventModifierFlagShift;
    NSMenuItem *thmItem = [viewMenu addItemWithTitle:@"切换浅色羊皮纸 / 深色森林主题" action:@selector(actionToggleTheme:) keyEquivalent:@"l"];
    thmItem.keyEquivalentModifierMask = NSEventModifierFlagCommand | NSEventModifierFlagShift;
    [viewMenu addItem:[NSMenuItem separatorItem]];
    [viewMenu addItemWithTitle:@"刷新至最新版本" action:@selector(actionReloadWeb:) keyEquivalent:@"r"];
    NSMenuItem *hardReloadItem = [viewMenu addItemWithTitle:@"强制热重启引擎并刷新版本" action:@selector(actionForceReloadEngine:) keyEquivalent:@"r"];
    hardReloadItem.keyEquivalentModifierMask = NSEventModifierFlagCommand | NSEventModifierFlagShift;
    viewItem.submenu = viewMenu;

    // 5. Window Menu
    NSMenuItem *winItem = [[NSMenuItem alloc] init];
    [menubar addItem:winItem];
    NSMenu *winMenu = [[NSMenu alloc] initWithTitle:@"窗口"];
    [winMenu addItemWithTitle:@"最小化" action:@selector(performMiniaturize:) keyEquivalent:@"m"];
    [winMenu addItemWithTitle:@"缩放" action:@selector(performZoom:) keyEquivalent:@""];
    [winMenu addItem:[NSMenuItem separatorItem]];
    [winMenu addItemWithTitle:@"前置全部窗口" action:@selector(arrangeInFront:) keyEquivalent:@""];
    winItem.submenu = winMenu;
    [NSApp setWindowsMenu:winMenu];

    [NSApp setMainMenu:menubar];
}

- (BOOL)applicationShouldHandleReopen:(NSApplication *)theApplication hasVisibleWindows:(BOOL)flag {
    if (!flag) {
        [self.window makeKeyAndOrderFront:nil];
    }
    return YES;
}

- (BOOL)applicationShouldTerminateAfterLastWindowClosed:(NSApplication *)sender {
    return NO; // Standard macOS behavior: stays alive in Dock & Status Bar until Cmd+Q!
}

- (void)applicationWillTerminate:(NSNotification *)notification {
    if (self.backendTask && self.backendTask.isRunning) {
        [self.backendTask terminate];
    }
}

@end

int main(int argc, const char *argv[]) {
    @autoreleasepool {
        NSApplication *app = [NSApplication sharedApplication];
        [app setActivationPolicy:NSApplicationActivationPolicyRegular];
        AppDelegate *delegate = [[AppDelegate alloc] init];
        app.delegate = delegate;
        [app run];
    }
    return 0;
}
