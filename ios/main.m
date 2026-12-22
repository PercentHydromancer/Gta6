#if __has_include(<UIKit/UIKit.h>)
#import <UIKit/UIKit.h>
#import <WebKit/WebKit.h>
#else
#import "Fallback.h"
#endif

@interface CapeController : UIViewController <WKNavigationDelegate>
@end
@implementation CapeController
- (void)loadView {
    WKWebViewConfiguration *options = [WKWebViewConfiguration new];
    options.allowsInlineMediaPlayback = YES;
    WKWebView *game = [[WKWebView alloc] initWithFrame:CGRectZero configuration:options];
    game.navigationDelegate = self;
    game.scrollView.scrollEnabled = NO;
    game.scrollView.bounces = NO;
    game.scrollView.contentInsetAdjustmentBehavior = UIScrollViewContentInsetAdjustmentNever;
    self.view = game;
    NSURL *url = [[NSBundle mainBundle] URLForResource:@"index" withExtension:@"html"];
    [game loadFileURL:url allowingReadAccessToURL:[url URLByDeletingLastPathComponent]];
}
- (BOOL)prefersStatusBarHidden { return YES; }
- (BOOL)prefersHomeIndicatorAutoHidden { return YES; }
- (void)webViewWebContentProcessDidTerminate:(WKWebView *)webView { [webView reload]; }
@end
@interface CapeApp : UIResponder <UIApplicationDelegate>
@property(nonatomic,strong) UIWindow *window;
@end
@implementation CapeApp
- (BOOL)application:(UIApplication *)application didFinishLaunchingWithOptions:(NSDictionary *)options {
    self.window = [[UIWindow alloc] initWithFrame:[UIScreen mainScreen].bounds];
    self.window.rootViewController = [CapeController new];
    [self.window makeKeyAndVisible];
    return YES;
}
@end
int main(int argc, char **argv) {
    @autoreleasepool { return UIApplicationMain(argc, argv, nil, @"CapeApp"); }
}
