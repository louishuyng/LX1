#pragma once
#import <AppKit/AppKit.h>
#import <CommonCrypto/CommonDigest.h>
#include <dirent.h>
#include <fcntl.h>
#include <sys/mount.h>
#include <sys/stat.h>
#include <unistd.h>


// Only the main loop owns the current job. Its worker never calls back into Blood.
@interface LX1Paste : NSObject
@property(atomic) BOOL cancelled;
@property(atomic, copy) NSArray *reply;
@property(nonatomic) uint64_t ticket;
@end

static LX1Paste *LX1PendingPaste;
static NSString *const LX1WriteFailure = @"could not write to the notes folder";
static NSString *const LX1ReadFailure = @"could not read that picture or video";
static NSString *const LX1NoSpace = @"not enough space in the notes folder";
static NSDictionary *LX1PasteTypes(void) {
    return @{@"public.png":@"png", @"public.jpeg":@"jpg", @"public.tiff":@"tiff",
             @"public.heic":@"heic", @"com.compuserve.gif":@"gif", @"org.webmproject.webp":@"webp",
             @"com.microsoft.bmp":@"bmp", @"com.apple.quicktime-movie":@"mov",
             @"public.mpeg-4":@"mp4", @"com.apple.m4v-video":@"m4v"};
}


static int LX1MediaFolder(NSString *notes) {
    notes = LX1Local(notes);
    if (!notes) return -1;
    int dir = open("/", O_RDONLY | O_DIRECTORY | O_CLOEXEC);
    for (NSString *part in [notes.pathComponents arrayByAddingObject:@"media"]) {
        if ([part isEqual:@"/"]) continue;
        if (dir < 0) return -1;
        const char *name = part.fileSystemRepresentation;
        int flags = O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC;
        int next = openat(dir, name, flags);
        if (next < 0 && errno == ENOENT && (mkdirat(dir, name, 0700) == 0 || errno == EEXIST))
            next = openat(dir, name, flags);
        close(dir);
        dir = next;
    }
    return dir;
}

static NSString *LX1MediaSlug(NSString *title) {
    NSString *ascii = [title.lowercaseString stringByFoldingWithOptions:NSDiacriticInsensitiveSearch locale:nil];
    ascii = [ascii stringByReplacingOccurrencesOfString:@"đ" withString:@"d"];
    NSString *slug = [ascii stringByReplacingOccurrencesOfString:@"[^a-z0-9]+" withString:@"-"
        options:NSRegularExpressionSearch range:NSMakeRange(0, ascii.length)];
    slug = [slug stringByTrimmingCharactersInSet:[NSCharacterSet characterSetWithCharactersInString:@"-"]];
    return slug.length ? [slug substringToIndex:MIN(slug.length, 48)] : @"note";
}

// A matching suffix alone is not proof: a user may have edited the file in place.
static BOOL LX1SameBytes(int dir, const char *name, int staged, off_t size, LX1Paste *job) {
    int fd = openat(dir, name, O_RDONLY | O_NOFOLLOW | O_NONBLOCK | O_CLOEXEC);
    if (fd < 0) return NO;
    struct stat st;
    BOOL same = fstat(fd, &st) == 0 && S_ISREG(st.st_mode) && st.st_size == size;
    unsigned char a[32768], b[32768];
    for (off_t at = 0; same && at < size; ) {
        size_t n = MIN(sizeof a, (size_t)(size - at));
        same = !job.cancelled && pread(fd, a, n, at) == n && pread(staged, b, n, at) == n && !memcmp(a, b, n);
        at += n;
    }
    close(fd);
    return same;
}

// Each row holds the bare filename, the link label and, only for a new file, a third field.
static NSArray *LX1PublishPaste(int dir, int staged, NSString *temp, NSString *label,
                                 NSString *suffix, off_t size, LX1Paste *job) {
    NSString *file = [LX1MediaSlug(label) stringByAppendingString:suffix];
    if (flock(dir, LOCK_EX | LOCK_NB)) return nil;
    DIR *entries = fdopendir(dup(dir));
    NSArray *row = nil;
    if (entries) {
        struct dirent *e;
        while (!job.cancelled && (e = readdir(entries))) {
            NSString *found = [NSString stringWithUTF8String:e->d_name];
            if (![found hasSuffix:suffix] || [found rangeOfString:@"^[a-z0-9-]+\\.[a-z0-9]+$" options:NSRegularExpressionSearch].location == NSNotFound) continue;
            if (LX1SameBytes(dir, e->d_name, staged, size, job)) {
                row = @[found, label];
                break;
            }
        }
        closedir(entries);
        if (!job.cancelled && !row && !renameatx_np(dir, temp.fileSystemRepresentation, dir, file.fileSystemRepresentation, RENAME_EXCL))
            row = @[file, label, @"new"];
    }
    flock(dir, LOCK_UN);
    return row;
}

@implementation LX1Paste

- (NSArray *)store:(NSString *)notes source:(NSString *)path bytes:(NSData *)body extension:(NSString *)ext {
    BOOL video = [@[@"mov", @"mp4", @"m4v"] containsObject:ext];
    if (![LX1PasteTypes().allValues containsObject:ext] && ![ext isEqual:@"jpeg"] && ![ext isEqual:@"tif"])
        return @[@"only pictures and videos go in a note"];
    NSString *label = path ? path.lastPathComponent.stringByDeletingPathExtension : (video ? @"video" : @"picture");
    int source = -1;
    off_t size = body.length;
    if (path) {
        path = LX1Local(path);
        if (!path) return @[LX1ReadFailure];
        source = open(path.fileSystemRepresentation, O_RDONLY | O_NOFOLLOW_ANY | O_NONBLOCK | O_CLOEXEC);
        if (source < 0) return @[LX1ReadFailure];
        struct stat st;
        size = !fstat(source, &st) && S_ISREG(st.st_mode) && !(st.st_flags & SF_DATALESS) ? st.st_size : 0;
    }
    int dir = -1, staged = -1;
    NSString *temp = [@".coming-" stringByAppendingString:NSUUID.UUID.UUIDString];
    @try {
        if (size <= 0 || self.cancelled) return @[LX1ReadFailure];
        if (size > (video ? 500 : 30) * 1024 * 1024)
            return @[video ? @"that video is over 500 MB" : @"that picture is over 30 MB"];
        dir = LX1MediaFolder(notes);
        struct statfs fs;
        if (dir < 0 || fstatfs(dir, &fs) || !fs.f_bsize) return @[LX1WriteFailure];
        if (fs.f_bavail <= (uint64_t)size / fs.f_bsize) return @[LX1NoSpace];
        staged = openat(dir, temp.fileSystemRepresentation, O_CREAT | O_EXCL | O_RDWR | O_CLOEXEC, 0600);
        if (staged < 0) return @[errno == ENOSPC ? LX1NoSpace : LX1WriteFailure];
        CC_SHA256_CTX sum;
        CC_SHA256_Init(&sum);
        unsigned char part[65536], hash[CC_SHA256_DIGEST_LENGTH];
        for (off_t at = 0; at < size;) {
            if (self.cancelled) return @[LX1ReadFailure];
            size_t n = MIN(sizeof part, (size_t)(size - at));
            if (source >= 0) {
                if (read(source, part, n) != n) return @[LX1ReadFailure];
            } else [body getBytes:part range:NSMakeRange(at, n)];
            CC_SHA256_Update(&sum, part, (CC_LONG)n);
            if (write(staged, part, n) != n) return @[errno == ENOSPC ? LX1NoSpace : LX1WriteFailure];
            at += n;
        }
        if (source >= 0 && read(source, part, 1) != 0) return @[LX1ReadFailure];
        if (fsync(staged)) return @[errno == ENOSPC ? LX1NoSpace : LX1WriteFailure];
        CC_SHA256_Final(hash, &sum);
        NSMutableString *suffix = [NSMutableString stringWithString:@"-"];
        for (int i = 0; i < 8; i++) [suffix appendFormat:@"%02x", hash[i]];
        [suffix appendFormat:@".%@", ext];
        NSArray *row = LX1PublishPaste(dir, staged, temp, label, suffix, size, self);
        return row ? @[@"", row] : @[LX1WriteFailure];
    } @finally {
        if (source >= 0) close(source);
        if (staged >= 0) {
            unlinkat(dir, temp.fileSystemRepresentation, 0);
            close(staged);
        }
        if (dir >= 0) close(dir);
    }
}

+ (NSArray *)keep:(NSString *)notes source:(NSString *)path bytes:(NSData *)body {
    return [[self new] store:notes source:path bytes:body extension:path ? path.pathExtension.lowercaseString : @"png"];
}

- (void)read:(NSPasteboard *)board change:(NSInteger)change into:(NSString *)notes rows:(NSMutableArray *)rows {
    NSDictionary *formats = LX1PasteTypes();
    NSArray *items = board.pasteboardItems;
    if (!items.count || items.count > 64) { rows[0] = @"paste between 1 and 64 files at a time"; return; }
    for (NSPasteboardItem *item in items) @autoreleasepool {
        if (self.cancelled || change != board.changeCount) { rows[0] = @"the clipboard changed"; return; }
        NSString *path = nil, *ext = nil;
        NSData *body = nil;
        if ([item.types containsObject:NSPasteboardTypeFileURL]) {
            NSString *address = [item stringForType:NSPasteboardTypeFileURL];
            NSURL *url = address ? [NSURL URLWithString:address] : nil;
            if (!url.isFileURL || (url.host.length && ![url.host isEqual:@"localhost"]) ||
                !LX1Local(url.path) || [address.lowercaseString containsString:@"%00"]) {
                rows[0] = LX1ReadFailure;
                return;
            }
            path = url.path;
            ext = path.pathExtension.lowercaseString;
        } else {
            NSString *type = [item.types containsObject:NSPasteboardTypePNG] ? NSPasteboardTypePNG :
                [item availableTypeFromArray:formats.allKeys];
            if (!type) { rows[0] = @"only pictures and videos go in a note"; return; }
            body = [item dataForType:type];
            ext = formats[type];
        }
        if (change != board.changeCount) { rows[0] = @"the clipboard changed"; return; }
        NSArray *result = [self store:notes source:path bytes:body extension:ext];
        if (result.count < 2) { rows[0] = result.firstObject; return; }
        NSArray *row = result[1];
        [rows addObject:row];
        if (self.cancelled) return;
        NSString *final = [[notes stringByAppendingPathComponent:@"media"] stringByAppendingPathComponent:row[0]];
        uint64_t kind = 0;
        CGImageRef preview = LX1Decode(final, 800, &kind, NULL);
        if (!preview) { rows[0] = LX1ReadFailure; return; }
        CGImageRelease(preview);
    }
}

+ (uint64_t)paste:(NSPasteboard *)board into:(NSString *)notes {
    NSInteger change = board.changeCount;
    NSArray *types = board.types;
    if (![types containsObject:NSPasteboardTypeFileURL] && ![types firstObjectCommonWithArray:LX1PasteTypes().allKeys]) return 0;
    if (LX1PendingPaste) return LX1PendingPaste.ticket;
    static uint64_t serial;
    LX1Paste *job = [self new];
    job.ticket = ++serial;
    LX1PendingPaste = job;
    dispatch_async(dispatch_get_global_queue(QOS_CLASS_USER_INITIATED, 0), ^{
        @autoreleasepool {
            NSMutableArray *rows = [NSMutableArray arrayWithObject:@""];
            @try { [job read:board change:change into:notes rows:rows]; }
            @catch (NSException *exception) { rows[0] = LX1ReadFailure; }
            job.reply = rows;
        }
    });
    return job.ticket;
}

+ (NSArray *)poll:(uint64_t)ticket cancel:(BOOL)cancel {
    if (ticket != LX1PendingPaste.ticket) return @[LX1ReadFailure];
    if (cancel) LX1PendingPaste.cancelled = YES;
    NSArray *reply = LX1PendingPaste.reply;
    if (reply) LX1PendingPaste = nil;
    return reply;
}
@end
