// Declarations for the SDK-free arm64 build. Framework implementations come from iOS.
typedef _Bool BOOL;
#define YES ((BOOL)1)
#define NO ((BOOL)0)
#define nil ((id)0)
#define UIScrollViewContentInsetAdjustmentNever 2
typedef struct { double x,y; } CGPoint;
typedef struct { double width,height; } CGSize;
typedef struct { CGPoint origin; CGSize size; } CGRect;
#define CGRectZero ((CGRect){{0,0},{0,0}})
@class NSString, NSURL, NSDictionary, UIApplication;
@protocol UIApplicationDelegate @end
@protocol WKNavigationDelegate @end
__attribute__((objc_root_class))
@interface NSObject
+ (instancetype)new;
+ (instancetype)alloc;
@end
@interface NSURL : NSObject
- (NSURL *)URLByDeletingLastPathComponent;
@end
@interface NSBundle : NSObject
+ (instancetype)mainBundle;
- (NSURL *)URLForResource:(NSString *)name withExtension:(NSString *)ext;
@end
@interface UIResponder : NSObject @end
@interface UIView : UIResponder @end
@interface UIViewController : UIResponder
@property(nonatomic,strong) UIView *view;
@end
@interface UIScreen : NSObject
+ (instancetype)mainScreen;
@property(nonatomic,readonly) CGRect bounds;
@end
@interface UIWindow : UIView
- (instancetype)initWithFrame:(CGRect)frame;
@property(nonatomic,strong) UIViewController *rootViewController;
- (void)makeKeyAndVisible;
@end
@interface UIScrollView : UIView
@property(nonatomic) BOOL scrollEnabled,bounces;
@property(nonatomic) long contentInsetAdjustmentBehavior;
@end
@interface WKWebViewConfiguration : NSObject
@property(nonatomic) BOOL allowsInlineMediaPlayback;
@end
@interface WKWebView : UIView
- (instancetype)initWithFrame:(CGRect)frame configuration:(WKWebViewConfiguration *)config;
@property(nonatomic, weak) id<WKNavigationDelegate> navigationDelegate;
@property(nonatomic,readonly) UIScrollView *scrollView;
- (id)loadFileURL:(NSURL *)url allowingReadAccessToURL:(NSURL *)root;
- (id)reload;
@end
extern int UIApplicationMain(int, char **, NSString *, NSString *);
