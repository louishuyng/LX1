ObjC.import("AppKit")
ObjC.import("Quartz")

function run() {
  const message = $.NSFileHandle.fileHandleWithStandardInput.readDataToEndOfFile
  const filter = $.CIFilter.filterWithName("CIQRCodeGenerator")
  filter.setDefaults
  filter.setValueForKey(message, "inputMessage")
  filter.setValueForKey($("M"), "inputCorrectionLevel")
  const bitmap = $.NSBitmapImageRep.alloc.initWithCIImage(filter.outputImage)
  const png = bitmap.representationUsingTypeProperties($.NSBitmapImageFileTypePNG, $.NSDictionary.dictionary)
  return ObjC.unwrap(png.base64EncodedStringWithOptions(0))
}
