// Makes assets/preview.png (what messages and social apps show for a link, 1200 x 630) and assets/touch-icon.png.
// Run it again after an icon changed, then run build.py:
//   swift tools/pictures.swift
// It uses only what macOS has.
import AppKit

let root = URL(filePath: #filePath).deletingLastPathComponent().deletingLastPathComponent()

func picture(_ width: Int, _ height: Int, to file: String, draw: (NSSize) -> Void) throws {
    let bitmap = NSBitmapImageRep(
        bitmapDataPlanes: nil, pixelsWide: width, pixelsHigh: height, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true,
        isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
    NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: bitmap)
    NSGraphicsContext.current?.imageInterpolation = .high
    draw(NSSize(width: width, height: height))
    try bitmap.representation(using: .png, properties: [:])!.write(to: root.appending(path: file))
}

func write(_ text: String, size: CGFloat, weight: NSFont.Weight, gray: CGFloat, kern: CGFloat, center: CGFloat, y: CGFloat) {
    let line = NSAttributedString(string: text, attributes: [
        .font: NSFont.systemFont(ofSize: size, weight: weight), .foregroundColor: NSColor(white: gray, alpha: 1), .kern: kern])
    line.draw(at: NSPoint(x: center - line.size().width / 2, y: y))
}

try picture(1200, 630, to: "assets/preview.png") { size in
    NSGradient(starting: NSColor(white: 1, alpha: 1), ending: NSColor(red: 0.91, green: 0.92, blue: 0.94, alpha: 1))!
        .draw(in: NSRect(origin: .zero, size: size), angle: -90)
    write("Brian Coffey", size: 138, weight: .bold, gray: 0.08, kern: -5, center: 600, y: 268)
    write("Apps and maps.", size: 48, weight: .regular, gray: 0.35, kern: -0.5, center: 600, y: 190)
}

// iOS rounds the corners by itself.
try picture(180, 180, to: "assets/touch-icon.png") { size in
    NSColor(red: 0x2A / 255, green: 0x2E / 255, blue: 0x33 / 255, alpha: 1).setFill()
    NSRect(origin: .zero, size: size).fill()
    let icon = NSImage(contentsOf: root.appending(path: "assets/icon.svg"))!
    icon.draw(in: NSRect(origin: .zero, size: size))
}
