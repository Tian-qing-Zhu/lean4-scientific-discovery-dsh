#import <Cocoa/Cocoa.h>

int main(int argc, const char *argv[]) {
    @autoreleasepool {
        if (argc < 2) return 1;
        NSString *outPath = [NSString stringWithUTF8String:argv[1]];
        CGFloat size = 1024.0;
        NSBitmapImageRep *rep = [[NSBitmapImageRep alloc]
            initWithBitmapDataPlanes:NULL
                          pixelsWide:(NSInteger)size
                          pixelsHigh:(NSInteger)size
                       bitsPerSample:8
                     samplesPerPixel:4
                            hasAlpha:YES
                            isPlanar:NO
                      colorSpaceName:NSCalibratedRGBColorSpace
                         bytesPerRow:0
                        bitsPerPixel:0];

        [NSGraphicsContext saveGraphicsState];
        NSGraphicsContext *ctx = [NSGraphicsContext graphicsContextWithBitmapImageRep:rep];
        [NSGraphicsContext setCurrentContext:ctx];

        // 1. Apple macOS Squircle Inset (standard 824x824 centered inside 1024x1024 canvas with drop shadow)
        NSRect cardRect = NSMakeRect(100, 100, 824, 824);
        NSBezierPath *squircle = [NSBezierPath bezierPathWithRoundedRect:cardRect xRadius:186 yRadius:186];

        NSShadow *drop = [[NSShadow alloc] init];
        drop.shadowColor = [NSColor colorWithCalibratedRed:0.04 green:0.14 blue:0.09 alpha:0.36];
        drop.shadowOffset = NSMakeSize(0, -18);
        drop.shadowBlurRadius = 36;
        [NSGraphicsContext saveGraphicsState];
        [drop set];
        [[NSColor colorWithCalibratedRed:0.08 green:0.29 blue:0.20 alpha:1.0] setFill];
        [squircle fill];
        [NSGraphicsContext restoreGraphicsState];

        // 2. Botanical Emerald-Pine Gradient Fill
        NSGradient *bgGrad = [[NSGradient alloc] initWithColorsAndLocations:
            [NSColor colorWithCalibratedRed:0.165 green:0.510 blue:0.376 alpha:1.0], 0.0,
            [NSColor colorWithCalibratedRed:0.114 green:0.412 blue:0.298 alpha:1.0], 0.52,
            [NSColor colorWithCalibratedRed:0.071 green:0.275 blue:0.196 alpha:1.0], 1.0,
            nil];
        [bgGrad drawInBezierPath:squircle angle:-65.0];

        // 3. Subtle Inner Botanical Lattice Ring & Rim Highlight
        [NSGraphicsContext saveGraphicsState];
        [squircle addClip];

        NSBezierPath *halo = [NSBezierPath bezierPathWithOvalInRect:NSMakeRect(222, 222, 580, 580)];
        halo.lineWidth = 3.5;
        [[NSColor colorWithCalibratedRed:0.86 green:0.95 blue:0.90 alpha:0.16] setStroke];
        [halo stroke];

        NSBezierPath *innerHalo = [NSBezierPath bezierPathWithOvalInRect:NSMakeRect(288, 288, 448, 448)];
        innerHalo.lineWidth = 2.0;
        [[NSColor colorWithCalibratedRed:0.86 green:0.95 blue:0.90 alpha:0.10] setStroke];
        [innerHalo stroke];

        // Warm Celadon Rim Border
        squircle.lineWidth = 6.0;
        [[NSColor colorWithCalibratedRed:0.82 green:0.94 blue:0.87 alpha:0.28] setStroke];
        [squircle stroke];

        // 4. Center Warm Alabaster Serif "∀" Universal Quantifier Emblem
        NSMutableParagraphStyle *pStyle = [[NSMutableParagraphStyle alloc] init];
        pStyle.alignment = NSTextAlignmentCenter;
        NSFont *font = [NSFont fontWithName:@"TimesNewRomanPS-BoldMT" size:430]
                       ?: [NSFont boldSystemFontOfSize:430];
        NSDictionary *attrs = @{
            NSFontAttributeName: font,
            NSForegroundColorAttributeName: [NSColor colorWithCalibratedRed:0.965 green:0.976 blue:0.957 alpha:1.0],
            NSParagraphStyleAttributeName: pStyle
        };
        NSString *glyph = @"∀";
        NSSize gSize = [glyph sizeWithAttributes:attrs];
        NSRect gRect = NSMakeRect(0, (size - gSize.height) / 2.0 - 12.0, size, gSize.height);
        [glyph drawInRect:gRect withAttributes:attrs];

        // Small Sage Accent Dot (representing empirical observation O anchored to formal proof ∀)
        NSBezierPath *dot = [NSBezierPath bezierPathWithOvalInRect:NSMakeRect(676, 668, 42, 42)];
        [[NSColor colorWithCalibratedRed:0.69 green:0.91 blue:0.79 alpha:0.95] setFill];
        [dot fill];

        [NSGraphicsContext restoreGraphicsState];
        [NSGraphicsContext restoreGraphicsState];

        NSData *png = [rep representationUsingType:NSBitmapImageFileTypePNG properties:@{}];
        [png writeToFile:outPath atomically:YES];
    }
    return 0;
}
