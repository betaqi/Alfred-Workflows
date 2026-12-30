ObjC.import('CoreImage')
ObjC.import('CoreGraphics')
ObjC.import('AppKit')

function run(args) {
    const qr = $.CIFilter.filterWithName('CIQRCodeGenerator')
    qr.setValueForKey($(args[0]).dataUsingEncoding($.NSUTF8StringEncoding), 'inputMessage')
    const code = qr.outputImage
    const white = $.CIImage.imageWithColor($.CIColor.whiteColor)
    const padded = code.imageByCompositingOverImage(white).imageByCroppingToRect($.CGRectInset(code.extent, -4, -4))
    const scaled = padded.imageBySamplingNearest.imageByApplyingTransform($.CGAffineTransformMakeScale(12, 12))
    const bitmap = $.NSBitmapImageRep.alloc.initWithCIImage(scaled)
    const png = bitmap.representationUsingTypeProperties($.NSBitmapImageFileTypePNG, {})
    if (!png.writeToFileAtomically(args[1], true)) throw new Error('Unable to save QR code')
}
